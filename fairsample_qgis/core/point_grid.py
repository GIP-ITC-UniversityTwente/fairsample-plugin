# SPDX-License-Identifier: GPL-2.0-or-later
"""Land cover (``semantic``) labelling by a point grid, place by place.
No Qt.

What the library reads for Land cover:
per-place class SHARES, one column per class, rows
summing to 1 (``multiclass.estimate_multiclass(map_cols=, ref_cols=)``).
The library's ``config.run`` reads them from the table in
``audit.labels`` (``ref_<class>`` and ``map_<class>`` columns by default);
:func:`use_labels` points the study at the exported file.

The labelling built here:

* A fixed grid of N x N points per sampled place (default 5 x 5 = 25) at the
  centres of the grid cells of the tile, numbered 1..N*N row by row from the
  north-west corner. Tile = design CSV ``x``/``y`` (tile CENTRES) +- half the
  ``context.tile_size_m`` of the sidecar, in the design CRS (``context.crs``).
* Points are written to ``inputs/land_cover_points.gpkg`` (layer ``points``;
  fields ``unit_id``, ``point_id``, ``class``; ``class`` empty until set).
* ONE class per point, from ``audit.classes``. There is no 'unknown' class: a
  point that cannot be told makes the whole place "Can't tell" (skipped, as
  for Damage). It is exported with ``status`` ``cant_tell`` and no shares;
  the library leaves it out as nonresponse within its stratum.
* The share of class c in a place = points of class c / points in the place.
  Plain counting, no estimation; rows sum to exactly 1 (:func:`shares`).
* A place is COMPLETE only when every one of its points has a class.
  :func:`check_ready` refuses the check until every place is complete, in the
  words of ``digitise.check_ready``. Places cannot be added.
* The grid gives the REFERENCE share. The map's share of each place comes
  from the library (``map_labels.map_shares``) through
  :mod:`map_values` at export time and is written as ``map_<class>``.
* The map's own classes are never shown while labelling (blind labelling).

Per-place progress is ``inputs/labelling.json`` through
:class:`field_labels.FieldLabels` (same fixed order by unit_id, counter,
revisits allowed). Geometry I/O is behind :func:`create_points`,
:func:`read_points` and :func:`write_classes`, so a PyQGIS/OGR backend can
replace geopandas later.
"""
from __future__ import annotations

import csv
import os
from decimal import ROUND_HALF_EVEN, Decimal

from . import digitise, field_labels
from .field_labels import FieldLabelError, FieldLabels, tr

TASK = "semantic"
POINTS_REL = "inputs/land_cover_points.gpkg"
LAYER = "points"
GRID_N = 5
DONE = "points"            # the stored value of a complete place
DECIMALS = 6
#: True since the pinned library runs Land cover (config.run passes the
#: semantic columns); False would refuse the check with NEEDS_LIBRARY.
LIBRARY_RUNS_SEMANTIC = True

NEEDS_LIBRARY = ("Checking land cover datasets needs a library update; your "
                 "point labels are saved and will be used once it lands.")


def points_path(study_path) -> str:
    return os.path.join(os.path.dirname(os.path.abspath(study_path)),
                        *POINTS_REL.split("/"))


# ---- the grid ---------------------------------------------------------------
def point_positions(tile, n=GRID_N) -> list:
    """[(point_id, x, y)] for one tile (xmin, ymin, xmax, ymax): the centres
    of an n x n grid of cells, point 1 at the north-west, row by row."""
    x0, y0, x1, y1 = tile
    dx, dy = (x1 - x0) / n, (y1 - y0) / n
    out = []
    for r in range(n):
        for c in range(n):
            out.append((r * n + c + 1, x0 + (c + 0.5) * dx,
                        y1 - (r + 0.5) * dy))
    return out


def _uid_value(uid):
    try:
        return int(uid)
    except ValueError:
        return str(uid)


# ---- the share rule ---------------------------------------------------------
def fixed_row(values, classes) -> dict:
    """{class: share text} with ``DECIMALS`` decimals for a row of shares
    that sums to 1. Rounding can leave the row off 1 by a few units of the
    last decimal; the difference goes to the largest share (first on a tie),
    never to a class with no share, so the row sums to exactly 1."""
    q = Decimal(1).scaleb(-DECIMALS)
    raw = {c: Decimal(str(values[c])) for c in classes}
    out = {c: v.quantize(q, rounding=ROUND_HALF_EVEN) for c, v in raw.items()}
    gap = Decimal(1) - sum(out.values())
    if gap:
        big = max(classes, key=lambda c: (raw[c], -classes.index(c)))
        out[big] += gap
    return {c: format(v, "f") for c, v in out.items()}


def shares(point_classes, classes) -> dict:
    """{class: share as a decimal text} for one place. ``point_classes`` is
    the class of every point of the place (all set, all in ``classes``).

    share = points of the class / points in the place, written with
    ``DECIMALS`` decimals. Rounding can leave the row off 1 by a few units
    of the last decimal; the difference goes to the class with the largest
    share (first on a tie), never to a class with no points, so the row sums
    to exactly 1 and no class gets a share it was not counted for."""
    pts = list(point_classes)
    if not pts:
        raise FieldLabelError(tr("This place has no points."))
    if any(c not in classes for c in pts):
        raise FieldLabelError(tr("Every point needs one of the study's "
                                 "classes first."))
    total = Decimal(len(pts))
    return fixed_row({c: Decimal(pts.count(c)) / total for c in classes},
                     classes)


# ---- geometry I/O adapter -----------------------------------------------------
def create_points(path, crs, tiles, n=GRID_N) -> int:
    """Write the grid: one point per grid cell of every tile, class empty.
    ``tiles`` is {unit_id text: (xmin, ymin, xmax, ymax)}. Returns the
    number of points."""
    import geopandas as gpd
    import pyogrio
    from shapely.geometry import Point
    rows = []
    for u, tile in tiles.items():
        for pid, x, y in point_positions(tile, n):
            rows.append({"unit_id": _uid_value(u), "point_id": pid,
                         "class": "", "geometry": Point(x, y)})
    gdf = gpd.GeoDataFrame(rows, geometry="geometry", crs=crs)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    try:
        pyogrio.write_dataframe(gdf, path, layer=LAYER, driver="GPKG")
    except PermissionError:
        raise FieldLabelError(tr("The points file is open in another "
                                 "program. Close it and try again.")) \
            from None
    return len(rows)


def read_points(path) -> dict:
    """{unit_id text: {point_id: class text ('' = not set)}} from the file."""
    import geopandas as gpd
    try:
        gdf = gpd.read_file(path, layer=LAYER)
    except Exception:  # noqa: BLE001 - OGR/pyogrio raise many types
        raise FieldLabelError(tr("The points file could not be read.")) \
            from None
    out: dict = {}
    for u, p, c in zip(gdf["unit_id"], gdf["point_id"], gdf["class"]):
        c = "" if c is None or c != c else str(c)
        out.setdefault(str(u).strip(), {})[int(p)] = c
    return out


def write_classes(path, changes) -> None:
    """Set classes in the file: ``changes`` = {(unit_id, point_id): class}.
    (The GUI edits through the QGIS layer; this is the plain-file route.)"""
    import geopandas as gpd
    import pyogrio
    gdf = gpd.read_file(path, layer=LAYER)
    key = {(str(u).strip(), int(p)): i for i, (u, p) in enumerate(
        zip(gdf["unit_id"], gdf["point_id"]))}
    for (u, p), cls in changes.items():
        gdf.loc[gdf.index[key[(str(u).strip(), int(p))]], "class"] = cls
    try:
        pyogrio.write_dataframe(gdf, path, layer=LAYER, driver="GPKG")
    except PermissionError:
        raise FieldLabelError(tr("The points file is open in another "
                                 "program. Close it and try again.")) \
            from None


# ---- the session --------------------------------------------------------------
class PointLabels(FieldLabels):
    """Per-place progress for the point grid. Re-uses the order, counter,
    save and load of :class:`field_labels.FieldLabels`: the stored value of
    a complete place is DONE, "can't tell" is the skipped list. The class of
    each point lives in the points file; ``point_classes`` is the study's
    list."""

    def __init__(self, order, point_classes, path, points_file, crs, tiles,
                 n=GRID_N, reader=None):
        super().__init__(order, [DONE], path)
        self.point_classes = list(point_classes)
        self.points_file, self.crs, self.tiles, self.n = (
            points_file, crs, tiles, n)
        self._reader = reader or read_points

    @property
    def n_points(self) -> int:
        return self.n * self.n

    def read(self) -> dict:
        if not os.path.exists(self.points_file):
            return {}
        return self._reader(self.points_file)

    def place_points(self, uid, table=None) -> dict:
        """{point_id: class or ''} of one place (all empty if the file has
        none yet)."""
        uid = self._check_known(uid)
        table = self.read() if table is None else table
        got = table.get(uid, {})
        return {p: got.get(p, "") for p in range(1, self.n_points + 1)}

    def kind(self, uid, table=None) -> str:
        """'complete', 'cant_tell', 'inaccessible', 'partial' (some points
        set) or 'unvisited'."""
        uid = self._check_known(uid)
        if uid in self.skipped:
            return "inaccessible" if self.is_inaccessible(uid) \
                else "cant_tell"
        pts = self.place_points(uid, table)
        set_ = [c for c in pts.values() if c]
        if len(set_) == len(pts) and all(c in self.point_classes
                                         for c in set_):
            return "complete"
        return "partial" if set_ else "unvisited"

    def sync(self, uid, table=None) -> str:
        """Bring the place's stored status in line with its points: complete
        when every point has a class, else not done. A place marked "Can't
        tell" stays so until it is completed. Returns the kind."""
        uid = self._check_known(uid)
        was_skipped = uid in self.skipped
        pts = self.place_points(uid, table)
        full = all(c in self.point_classes for c in pts.values())
        if full:
            self.label(uid, DONE)
            return "complete"
        if not was_skipped:
            self.clear(uid)
        return self.kind(uid, table)

    def cant_tell(self, uid):
        self.skip(uid)

    def next_unfinished(self, start=0, table=None):
        """Index of the next place after ``start`` that is not complete (no
        or some points classed, or marked "Can't tell"), wrapping; None when
        every place is complete. Read from the points, not the stored
        status, so a place classed point by point counts at once."""
        table = self.read() if table is None else table
        n = len(self.order)
        for k in range(1, n + 1):
            i = (start + k) % n
            if self.kind(self.order[i], table) not in ("complete",
                                                       "inaccessible"):
                return i
        return None

    def unfinished_places(self, table=None) -> str:
        """Place numbers (as in 'Place n of N') not complete, e.g. '3, 19'."""
        table = self.read() if table is None else table
        return ", ".join(str(i + 1) for i, u in enumerate(self.order)
                         if self.kind(u, table) not in ("complete",
                                                        "inaccessible"))

    def summary_counts(self, table=None) -> dict:
        table = self.read() if table is None else table
        k = {"complete": 0, "cant_tell": 0, "inaccessible": 0, "partial": 0,
             "unvisited": 0}
        for u in self.order:
            k[self.kind(u, table)] += 1
        return k

    def shares_of(self, uid, table=None) -> dict:
        pts = self.place_points(uid, table)
        return shares([pts[p] for p in sorted(pts)], self.point_classes)


def open_session(study_path, reader=None) -> PointLabels:
    """The session for a Land cover study. Raises FieldLabelError in plain
    words. Does not create the points file (see :func:`ensure_points`)."""
    if digitise._task(study_path) != TASK:
        raise FieldLabelError(tr("The point grid is for the Land cover "
                                 "audit only."))
    csv_path, side = digitise.design_paths(study_path)
    if not csv_path or not os.path.exists(csv_path):
        raise FieldLabelError(tr("Run the design first to get the places "
                                 "to label."))
    classes = field_labels.study_classes(study_path)
    if len(classes) < 2:
        raise FieldLabelError(tr(
            "Give the list of classes first (at least two) under "
            "'Dataset and reference', then come back to label."))
    crs, size = digitise.read_context(side)
    tiles = digitise.read_tiles(csv_path, size)
    order = field_labels.visiting_order(csv_path)
    s = PointLabels(order, classes, field_labels.labelling_path(study_path),
                    points_path(study_path), crs, tiles, reader=reader)
    digitise.with_reserves(s, csv_path, size)
    s.load()
    if any(v != DONE for v in s.labels.values()):
        raise FieldLabelError(tr(
            "The saved labelling is for another kind of audit. Move "
            "inputs/labelling.json out of the study folder to start "
            "again."))
    return s


def ensure_points(session) -> str:
    """Create the points file if it is missing; return its path."""
    if not os.path.exists(session.points_file):
        create_points(session.points_file, session.crs, session.tiles,
                      session.n)
    return session.points_file


# ---- export ---------------------------------------------------------------------
def export_csv(session, out_path, map_shares=None) -> int:
    """Write ``labels.csv``: ``unit_id`` and one ``ref_<class>`` column per
    class with the share, one row per COMPLETE place, UTF-8, plus a
    ``status`` column: ``done``, or ``cant_tell`` for a place marked "Can't
    tell" (written with no shares, so the library leaves it out as
    nonresponse). Unfinished places are left out. ``map_shares``
    ({unit_id: {class: share}}, from :func:`map_values.shares_for`) adds the
    ``map_<class>`` columns; the map is never read here. Returns the
    finished rows written."""
    table = session.read()
    classes = session.point_classes
    rows, cant = [], []
    for u in session.order:
        kind = session.kind(u, table)
        if kind == "complete":
            sh = session.shares_of(u, table)
            rows.append([u] + [sh[c] for c in classes])
        elif kind in ("cant_tell", "inaccessible"):
            cant.append([u] + [""] * len(classes))
    if not rows:
        raise FieldLabelError(tr("No place is complete yet."))
    header = ["unit_id"] + ["ref_" + c for c in classes]
    if map_shares is not None:
        norm = {str(k): v for k, v in map_shares.items()}
        miss = [r[0] for r in rows if r[0] not in norm]
        if miss:
            raise FieldLabelError(tr(
                "%1 finished places have no dataset shares.")
                .replace("%1", str(len(miss))))
        header += ["map_" + c for c in classes]
        for r in rows:
            m = fixed_row(norm[r[0]], classes)
            r.extend(m[c] for c in classes)
        for r in cant:
            r.extend([""] * len(classes))
    header.append(field_labels.STATUS_COL)
    try:
        with open(out_path, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(header)
            w.writerows(r + [field_labels.STATUS_DONE] for r in rows)
            w.writerows(r + [session.export_status(r[0])] for r in cant)
    except PermissionError:
        raise FieldLabelError(tr(
            "The labels file is open in another program (often Excel). "
            "Close it and save again.")) from None
    return len(rows)


def use_labels(study_path, labels_path):
    """Point the study at the exported table: ``audit.labels`` (relative to
    the study file when possible; the default columns, ``ref_<class>`` /
    ``map_<class>`` for Land cover and ``ref_label`` / ``map_label`` for
    Damage, need no keys). Used for both. Validate, then save; the file is
    unchanged on any refusal. Returns the new_study.Result."""
    from . import new_study
    data = digitise._data(study_path)
    audit = dict(data.get("audit") or {})
    d = os.path.dirname(os.path.abspath(study_path))
    try:
        rel = os.path.relpath(os.path.abspath(labels_path), d)
    except ValueError:      # other drive
        rel = os.path.abspath(labels_path)
    audit["labels"] = rel.replace("\\", "/")
    data["audit"] = audit
    return new_study._write_validated(str(study_path), data)


# ---- the completeness rule for Run check -----------------------------------------
def labels_finished(study_path, reader=None) -> bool:
    """The Label step is done in Check mode (Land cover): every point of
    every place has a class (``check_ready`` says yes)."""
    try:
        return (digitise._task(study_path) == TASK
                and os.path.isfile(points_path(study_path))
                and check_ready(study_path, reader) == "")
    except Exception:  # noqa: BLE001 - unreadable: not done
        return False


def check_ready(study_path, reader=None) -> str:
    """'' when the check may run, else the plain reason it may not.

    Applies only to a Land cover study. First the completeness rule (every
    place has every point classed, or is marked "Can't tell", which the
    library leaves out as nonresponse; not every place may be "Can't
    tell"). While ``LIBRARY_RUNS_SEMANTIC`` is False
    the check is also refused with NEEDS_LIBRARY."""
    if digitise._task(study_path) != TASK:
        return ""
    msgs = []
    try:
        s = open_session(study_path, reader)
        k = s.summary_counts()
    except FieldLabelError as exc:
        msgs.append(str(exc))
    except OSError:
        pass
    else:
        unfinished = k["partial"] + k["unvisited"]
        if unfinished:
            msgs.append(tr(
                "Places not finished yet: %1. Give every point of "
                "every place a class.").replace("%1", str(unfinished)))
        elif (k["cant_tell"] or k["inaccessible"]) and not k["complete"]:
            msgs.append(field_labels.all_cant_tell())
    if not LIBRARY_RUNS_SEMANTIC:
        msgs.append(tr(NEEDS_LIBRARY))
    return " ".join(msgs)


def write_for_check(study_path, map_shares=None, reader=None) -> str:
    """Run check, Land cover labelled in FairSample: write ``labels.csv``
    from the points, with the map's shares read now (so the file is never
    older than the labelling), and point the study at it. '' when done or
    not needed (another task, nothing labelled here, or labels made
    elsewhere), else the plain reason the check cannot run. Slow for big
    maps: call from the run task. ``map_shares(study, classes)`` returns
    {unit_id: {class: share}}; the default reads the map with the library."""
    if digitise._task(study_path) != TASK \
            or field_labels.labels_made_elsewhere(study_path) \
            or not os.path.isfile(points_path(study_path)):
        return ""
    try:
        sess = open_session(study_path, reader)
    except FieldLabelError as exc:
        return str(exc)
    if map_shares is None:
        from . import map_values as mv

        def map_shares(study, classes):
            return mv.shares_for(study, mv.read_source(study), classes)
    try:
        maps = map_shares(study_path, sess.point_classes)
    except FieldLabelError as exc:
        return str(exc)
    except Exception as exc:  # noqa: BLE001 - never run on an old file
        return tr("The dataset's class of the sampled places could not be "
                  "read: %1").replace("%1", str(exc) or type(exc).__name__)
    out = field_labels.labels_path(study_path)
    try:
        export_csv(sess, out, map_shares=maps)
    except FieldLabelError as exc:
        return str(exc)
    if field_labels._audit(study_path).get("labels"):
        return ""   # already points at it
    r = use_labels(study_path, out)
    return "" if r.ok else r.message
