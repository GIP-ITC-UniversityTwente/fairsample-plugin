# SPDX-License-Identifier: GPL-2.0-or-later
"""Land cover (``semantic``) labelling by a point grid, place by place (M4).
No Qt.

What the library reads for Land cover (checked 2026-11-25, see UI_Design
'Field labelling'): per-place class SHARES, one column per class, rows
summing to 1 (``multiclass.estimate_multiclass(map_cols=, ref_cols=)``), or an
(n, C, C) array of confusion cells. ``config.run`` passes neither (library PR
(p)), so the check itself cannot run yet: :func:`check_ready` says so in
plain words, after the completeness rule.

The labelling built here:

* A fixed grid of N x N points per sampled place (default 5 x 5 = 25) at the
  centres of the grid cells of the tile, numbered 1..N*N row by row from the
  north-west corner. Tile = design CSV ``x``/``y`` (tile CENTRES) +- half the
  ``context.tile_size_m`` of the sidecar, in the design CRS (``context.crs``).
* Points are written to ``inputs/land_cover_points.gpkg`` (layer ``points``;
  fields ``unit_id``, ``point_id``, ``class``; ``class`` empty until set).
* ONE class per point, from ``audit.classes``. There is no 'unknown' class: a
  point that cannot be told makes the whole place "Can't tell" (skipped, as
  for Damage; its treatment waits on D5 / library PR-9).
* The share of class c in a place = points of class c / points in the place.
  Plain counting, no estimation; rows sum to exactly 1 (:func:`shares`).
* A place is COMPLETE only when every one of its points has a class.
  :func:`check_ready` refuses the check until every place is complete, in the
  words of ``digitise.check_ready``. Places cannot be added (#18).
* The grid gives the REFERENCE share only. The map's share at the same
  points is not computed here (library helper, like PR (o) for Damage), so
  the export holds only the ``ref_<class>`` columns.
* The map's own classes are never read or shown (blind labelling).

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
#: Set True when library PR (p) (config.run passes the semantic columns) has
#: landed in the pinned commit; until then the check is refused.
LIBRARY_RUNS_SEMANTIC = False

NEEDS_LIBRARY = ("Checking land cover maps needs a library update (p); your "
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
    q = Decimal(1).scaleb(-DECIMALS)
    total = len(pts)
    out = {c: (Decimal(pts.count(c)) / Decimal(total)).quantize(
        q, rounding=ROUND_HALF_EVEN) for c in classes}
    gap = Decimal(1) - sum(out.values())
    if gap:
        big = max(classes, key=lambda c: (pts.count(c), -classes.index(c)))
        out[big] += gap
    return {c: format(v, "f") for c, v in out.items()}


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
        """'complete', 'cant_tell', 'partial' (some points set) or
        'unvisited'."""
        uid = self._check_known(uid)
        if uid in self.skipped:
            return "cant_tell"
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

    def summary_counts(self, table=None) -> dict:
        table = self.read() if table is None else table
        k = {"complete": 0, "cant_tell": 0, "partial": 0, "unvisited": 0}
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
                                 "check only."))
    csv_path, side = digitise.design_paths(study_path)
    if not csv_path or not os.path.exists(csv_path):
        raise FieldLabelError(tr("Run the design first to get the places "
                                 "to label."))
    classes = field_labels.study_classes(study_path)
    if len(classes) < 2:
        raise FieldLabelError(tr(
            "Give the list of classes first (at least two) under "
            "'Map and reference', then come back to label."))
    crs, size = digitise.read_context(side)
    tiles = digitise.read_tiles(csv_path, size)
    order = field_labels.visiting_order(csv_path)
    s = PointLabels(order, classes, field_labels.labelling_path(study_path),
                    points_path(study_path), crs, tiles, reader=reader)
    s.load()
    if any(v != DONE for v in s.labels.values()):
        raise FieldLabelError(tr(
            "The saved labelling is for another kind of check. Move "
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
def export_csv(session, out_path) -> int:
    """Write ``labels.csv``: ``unit_id`` and one ``ref_<class>`` column per
    class with the share, one row per COMPLETE place (places marked "Can't
    tell" or not finished are left out), UTF-8. Returns the rows written."""
    table = session.read()
    rows = []
    for u in session.order:
        if session.kind(u, table) == "complete":
            sh = session.shares_of(u, table)
            rows.append([u] + [sh[c] for c in session.point_classes])
    if not rows:
        raise FieldLabelError(tr("No place is complete yet."))
    try:
        with open(out_path, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["unit_id"] + ["ref_" + c
                                      for c in session.point_classes])
            w.writerows(rows)
    except PermissionError:
        raise FieldLabelError(tr(
            "The labels file is open in another program (often Excel). "
            "Close it and save again.")) from None
    return len(rows)


# ---- the completeness rule for Run check -----------------------------------------
def check_ready(study_path, reader=None) -> str:
    """'' when the check may run, else the plain reason it may not.

    Applies only to a Land cover study. First the completeness rule (every
    place has every point classed; a "Can't tell" place also blocks, its
    treatment waits on D5 / PR-9), then the library refusal while
    ``config.run`` cannot take the share columns (PR (p))."""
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
                "%1 places are not finished yet. Give every point of "
                "every place a class.").replace("%1", str(unfinished)))
        if k["cant_tell"]:
            msgs.append(tr(
                "%1 places are marked \"Can't tell\". How they are treated "
                "waits on the method decision (D5), so the check cannot run "
                "yet. Label their points if you can now.")
                .replace("%1", str(k["cant_tell"])))
    if not LIBRARY_RUNS_SEMANTIC:
        msgs.append(tr(NEEDS_LIBRARY))
    return " ".join(msgs)
