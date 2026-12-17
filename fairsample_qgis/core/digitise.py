# SPDX-License-Identifier: GPL-2.0-or-later
"""Buildings reference by digitising, place by place. No Qt.

For Buildings (``instance``) the checked reference is a polygon layer, one
feature per building, in ``audit.reference``. The plugin makes that layer
(``inputs/reference_buildings.gpkg``, layer ``buildings``, in the design's
local CRS, no attribute fields: the library reads geometry only) and the
person draws the outlines in it, one sampled place at a time.

What the library does with it (io.per_tile_instance_metrics):

* A building belongs to the tile holding its CENTROID (in the design CRS);
  matching runs inside that tile. :func:`count_outlines` uses the same rule
  (tile = [xmin, xmax) x (ymin, ymax], row from the top).
* EVERY sampled tile is matched. There is no list of "labelled tiles": a tile
  with no outline counts as "no buildings there", so a place nobody visited
  would silently be scored as empty and bias omission and commission. The
  plugin therefore REFUSES to run the check until every place is either
  drawn or marked 'No buildings here' (:func:`check_ready`). It never drops
  tiles itself. Places marked "Can't tell" do not block: Run check writes
  ``inputs/labels.csv`` (``unit_id``, ``status``: done, none_present or
  cant_tell) as ``audit.labels`` (:func:`write_for_check`) and the library
  leaves the ``cant_tell`` places out as nonresponse within their stratum.

Per-place progress is ``inputs/labelling.json`` in the same file format as
``core.field_labels`` (and re-uses :class:`field_labels.FieldLabels`: same
fixed order by unit_id, same counter, a place can be revisited, never
added). The two "classes" here are DONE ("done, has outlines") and NONE
("no buildings here"); "can't tell" is the skipped list; everything else is
unvisited. This is what tells zero outlines from an unvisited place.

The map's own outlines are never read here (blind labelling). Geometry I/O
is behind two small functions (:func:`create_layer`, :func:`read_centroids`)
so a PyQGIS/OGR backend can replace geopandas later.
"""
from __future__ import annotations

import csv
import json
import os
from dataclasses import dataclass, field

import yaml

from . import field_labels, sample_summary, study_file
from .field_labels import FieldLabelError, FieldLabels, tr

REF_REL = "inputs/reference_buildings.gpkg"
LAYER = "buildings"
TASK = "instance"
DONE = "outlines"
NONE = "no buildings"

EDGE_HINT = ("An outline belongs to the place that holds its centre. Draw "
             "a building that crosses the edge of a place in full; it is "
             "counted in the place that holds its centre, and outlines "
             "whose centre is outside every sampled place are ignored.")


# ---- paths ------------------------------------------------------------------
def reference_path(study_path) -> str:
    return os.path.join(os.path.dirname(os.path.abspath(study_path)),
                        *REF_REL.split("/"))


def design_paths(study_path):
    """(design CSV, design JSON sidecar) from the study's output settings,
    or (None, None)."""
    name, folder = sample_summary._output(study_path)
    if not name:
        return None, None
    return (os.path.join(folder, f"{name}_design.csv"),
            os.path.join(folder, f"{name}_design.json"))


def design_gpkg(study_path):
    """The design GeoPackage a run rewrites, or None."""
    name, folder = sample_summary._output(study_path)
    return os.path.join(folder, f"{name}_design.gpkg") if name else None


def _data(study_path) -> dict:
    try:
        text, bad = study_file.read_text(study_path)
        if bad:
            return {}
        d = yaml.safe_load(text)
        return d if isinstance(d, dict) else {}
    except (OSError, yaml.YAMLError):
        return {}


def reference_state(study_path) -> str:
    """'unset', 'this' (the digitised file) or 'other' (a file the person
    chose)."""
    ref = (_data(study_path).get("audit") or {}).get("reference")
    if not ref:
        return "unset"
    base = os.path.dirname(os.path.abspath(study_path))
    got = os.path.normcase(os.path.normpath(os.path.join(base, str(ref))))
    return "this" if got == os.path.normcase(
        os.path.normpath(reference_path(study_path))) else "other"


# ---- the design: tiles and CRS ----------------------------------------------
def read_context(sidecar) -> tuple:
    """(crs, tile_size_m) from the design sidecar's ``context``."""
    try:
        with open(sidecar, encoding="utf-8") as fh:
            ctx = (json.load(fh) or {}).get("context") or {}
        crs, size = ctx["crs"], float(ctx["tile_size_m"])
    except FileNotFoundError:
        raise FieldLabelError(tr("The sample was not found. Run the design "
                                 "first.")) from None
    except (OSError, ValueError, KeyError, TypeError):
        raise FieldLabelError(tr("The sample's settings file could not be "
                                 "read. Run the design again.")) from None
    if not crs or size <= 0:
        raise FieldLabelError(tr("The sample's settings file has no CRS or "
                                 "tile size. Run the design again."))
    return crs, size


def read_tiles(design_csv, size) -> dict:
    """{unit_id text: (xmin, ymin, xmax, ymax)} in the design CRS; x, y of
    the design CSV are tile centres."""
    out = {}
    try:
        with open(design_csv, newline="", encoding="utf-8-sig") as fh:
            for r in csv.DictReader(fh):
                x, y = float(r["x"]), float(r["y"])
                out[str(r["unit_id"]).strip()] = (
                    x - size / 2, y - size / 2, x + size / 2, y + size / 2)
    except (OSError, ValueError, KeyError):
        raise FieldLabelError(tr("The sample file could not be read. Run "
                                 "the design again.")) from None
    return out


def with_reserves(session, design_csv, size) -> None:
    """Give a session the design's reserve places (PR-10) and their tiles
    (all of them: a reserve opened later needs no new read)."""
    strata, reserves = field_labels.read_reserves(design_csv)
    if reserves:
        session.tiles.update(read_tiles(
            field_labels.reserves_csv(design_csv), size))
    session.set_reserves(strata, reserves)


def count_outlines(centroids, tiles) -> tuple:
    """({unit_id: n outlines whose centre is in the tile}, n outside every
    sampled tile). ``centroids`` is a list of (x, y) in the design CRS."""
    counts = {u: 0 for u in tiles}
    outside = 0
    for cx, cy in centroids:
        for u, (x0, y0, x1, y1) in tiles.items():
            if x0 <= cx < x1 and y0 < cy <= y1:
                counts[u] += 1
                break
        else:
            outside += 1
    return counts, outside


# ---- geometry I/O adapter ---------------------------------------------------
def create_layer(path, crs, layer=LAYER) -> None:
    """Make an empty polygon layer, no attribute fields, in ``crs`` (any
    PROJ/WKT/EPSG text). The folder is made if needed."""
    import geopandas as gpd
    import pyogrio
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    empty = gpd.GeoDataFrame({"geometry": gpd.GeoSeries([], crs=crs)})
    try:
        pyogrio.write_dataframe(empty, path, layer=layer, driver="GPKG",
                                geometry_type="Polygon")
    except PermissionError:
        raise FieldLabelError(tr("The outlines file is open in another "
                                 "program. Close it and try again.")) \
            from None


def read_centroids(path, crs, layer=LAYER) -> list:
    """Centroids of every outline, as (x, y) in ``crs``."""
    import geopandas as gpd
    gdf = gpd.read_file(path, layer=layer)
    if gdf.crs is None:
        raise FieldLabelError(tr("The outlines file has no CRS."))
    gdf = gdf[gdf.geometry.notna() & ~gdf.geometry.is_empty]
    if gdf.empty:
        return []
    c = gdf.geometry.to_crs(crs).centroid
    return list(zip(c.x.tolist(), c.y.tolist()))


# ---- the session --------------------------------------------------------------
@dataclass
class Tally:
    counts: dict = field(default_factory=dict)
    outside: int = 0


class BuildingLabels(FieldLabels):
    """Per-place progress for digitising. Re-uses the order, counter, save
    and load of :class:`field_labels.FieldLabels`; the two stored values are
    DONE and NONE, "can't tell" is the skipped list."""

    def __init__(self, order, path, ref_path, crs, tiles, reader=None):
        super().__init__(order, [DONE, NONE], path)
        self.ref_path, self.crs, self.tiles = ref_path, crs, tiles
        self._reader = reader or read_centroids

    # -- what is in the file now
    def tally(self) -> Tally:
        if not os.path.exists(self.ref_path):
            return Tally({u: 0 for u in self.tiles}, 0)
        cents = self._reader(self.ref_path, self.crs)
        c, out = count_outlines(cents, self.tiles)
        return Tally(c, out)

    def kind(self, uid) -> str:
        """'outlines', 'none', 'cant_tell', 'inaccessible' or 'unvisited'."""
        st = self.status(uid)
        if st == "skipped":
            return "inaccessible" if self.is_inaccessible(uid) \
                else "cant_tell"
        if st == "open":
            return "unvisited"
        return "outlines" if self.labels[str(uid)] == DONE else "none"

    # -- changing a place (revisits allowed, additions never)
    def mark_done(self, uid, n_outlines):
        if n_outlines < 1:
            raise FieldLabelError(tr(
                "No outline is inside this place yet. Draw the buildings, "
                "or press 'No buildings here'."))
        self.label(uid, DONE)

    def mark_none(self, uid, n_outlines):
        if n_outlines > 0:
            raise FieldLabelError(tr(
                "This place has %1 outline(s). Delete them first, or press "
                "'Mark place done'.").replace("%1", str(n_outlines)))
        self.label(uid, NONE)

    def cant_tell(self, uid):
        self.skip(uid)

    def summary_counts(self) -> dict:
        k = {"outlines": 0, "none": 0, "cant_tell": 0, "inaccessible": 0,
             "unvisited": 0}
        for u in self.order:
            k[self.kind(u)] += 1
        return k


def open_session(study_path, reader=None) -> BuildingLabels:
    """The session for a Buildings study. Raises FieldLabelError in plain
    words. Does not create the outlines file (see :func:`ensure_layer`)."""
    if _task(study_path) != TASK:
        raise FieldLabelError(tr("Drawing outlines is for the Buildings "
                                 "audit only."))
    csv_path, side = design_paths(study_path)
    if not csv_path or not os.path.exists(csv_path):
        raise FieldLabelError(tr("Run the design first to get the places "
                                 "to draw in."))
    crs, size = read_context(side)
    tiles = read_tiles(csv_path, size)
    order = field_labels.visiting_order(csv_path)
    s = BuildingLabels(order, field_labels.labelling_path(study_path),
                       reference_path(study_path), crs, tiles, reader)
    with_reserves(s, csv_path, size)
    s.load()
    bad = sorted({v for v in s.labels.values() if v not in (DONE, NONE)})
    if bad:
        raise FieldLabelError(tr(
            "The saved labelling is for another kind of audit. Move "
            "inputs/labelling.json out of the study folder to start "
            "again."))
    return s


def _task(study_path) -> str:
    return str((_data(study_path).get("design") or {}).get("task") or TASK)


def ensure_layer(study_path, crs) -> str:
    """Create the empty outlines file if it is missing; return its path."""
    p = reference_path(study_path)
    if not os.path.exists(p):
        create_layer(p, crs)
    return p


def is_training(study_path) -> bool:
    """``design.purpose: training``: the labels are training data and must
    never become the reference a map is checked against."""
    try:
        design = _data(study_path).get("design") or {}
    except Exception:  # noqa: BLE001 - unreadable file: say no
        return False
    return design.get("purpose") == "training"


def map_chosen(study_path) -> bool:
    """Is the map being checked (``audit.predicted``) set? The library
    accepts a reference only together with it."""
    try:
        audit = _data(study_path).get("audit") or {}
    except Exception:  # noqa: BLE001 - unreadable file: say no
        return False
    return bool(str(audit.get("predicted") or "").strip())


def apply_reference(study_path):
    """Write ``audit.reference`` (validate, then save; unchanged on any
    refusal). Returns the new_study.Result."""
    from . import new_study
    data = _data(study_path)
    audit = dict(data.get("audit") or {})
    audit["reference"] = REF_REL
    data["audit"] = audit
    return new_study._write_validated(str(study_path), data)


# ---- the completeness rule for Run check ------------------------------------
def check_ready(study_path, reader=None) -> str:
    """'' when the check may run, else the plain reason it may not.

    Applies only to a Buildings study whose ``audit.reference`` is the
    outlines file drawn here; any other reference is the person's own and is
    not judged. The library has no way to leave places out, so an unfinished
    place would count as 'no buildings' and bias the result."""
    try:
        if _task(study_path) != TASK \
                or reference_state(study_path) != "this":
            return ""
        s = open_session(study_path, reader)
        t = s.tally()
    except FieldLabelError as exc:
        return str(exc)
    except OSError:
        return ""
    unv, cant, wrong = [], [], []
    for u in s.order:
        k = s.kind(u)
        n = t.counts.get(u, 0)
        if k == "unvisited":
            unv.append(u)
        elif k in ("cant_tell", "inaccessible"):
            cant.append(u)
        elif k == "outlines" and n == 0:
            wrong.append(u)      # drawn, then deleted
        elif k == "none" and n > 0:
            wrong.append(u)      # marked empty, then drawn in
    if unv or wrong:
        return tr(
            "Places not finished yet: %1. Finish them, or mark them "
            "'No buildings here'.").replace("%1", str(len(unv) + len(wrong)))
    if cant and len(cant) == len(s.order):
        return field_labels.all_cant_tell()
    return ""


def write_for_check(study_path) -> str:
    """Run check, Buildings drawn here: write ``inputs/labels.csv`` with the
    status of every sampled place (outlines -> done, 'No buildings here' ->
    none_present, "Can't tell" -> cant_tell) and point ``audit.labels`` at
    it, so the library leaves the "Can't tell" places out. When the
    reference is not the drawn file, a status table written here earlier is
    unhooked (it would describe someone else's reference). '' when done or
    not needed, else the plain reason the check cannot run."""
    from . import point_grid
    try:
        if _task(study_path) != TASK or field_labels.labels_made_elsewhere(
                study_path):
            return ""
        own = field_labels.labels_path(study_path)
        if reference_state(study_path) != "this":
            if field_labels._audit(study_path).get("labels"):
                return _unhook_labels(study_path)
            return ""
        s = open_session(study_path)
    except FieldLabelError as exc:
        return str(exc)
    value = {"outlines": field_labels.STATUS_DONE, "none": "none_present",
             "cant_tell": field_labels.STATUS_CANT_TELL,
             "inaccessible": field_labels.STATUS_INACCESSIBLE}
    try:
        with open(own, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["unit_id", field_labels.STATUS_COL])
            for u in s.order:
                w.writerow([u, value.get(s.kind(u), "")])
    except PermissionError:
        return tr("The labels file is open in another program (often "
                  "Excel). Close it and save again.")
    if field_labels._audit(study_path).get("labels"):
        return ""   # already points at it
    r = point_grid.use_labels(study_path, own)
    return "" if r.ok else r.message


def _unhook_labels(study_path) -> str:
    """Remove ``audit.labels`` (validate, then save)."""
    from . import new_study
    data = _data(study_path)
    audit = dict(data.get("audit") or {})
    audit.pop("labels", None)
    data["audit"] = audit
    r = new_study._write_validated(str(study_path), data)
    return "" if r.ok else r.message


# ---- a partial reference: draw the missing places (PR-11) -------------------
GAP_FILL_REL = "inputs/gap_fill.json"


def copy_outlines(src, dst, crs, tiles, layer=LAYER) -> dict:
    """Copy the polygons of ``src`` whose centre lies in a sampled tile into
    a new outlines file ``dst`` (geometry only, in ``crs``). Returns
    {unit_id: n outlines copied}. Geometry I/O adapter (geopandas)."""
    import geopandas as gpd
    import numpy as np
    import pyogrio
    try:
        gdf = gpd.read_file(src)
    except Exception:  # noqa: BLE001 - any read failure: say so plainly
        raise FieldLabelError(tr("Your reference file could not be "
                                 "read.")) from None
    if gdf.crs is None:
        raise FieldLabelError(tr("Your reference file has no CRS."))
    gdf = gdf[gdf.geometry.notna() & ~gdf.geometry.is_empty]
    gdf = gdf[gdf.geometry.geom_type.isin(["Polygon", "MultiPolygon"])]
    geom = gdf.geometry.to_crs(crs)
    c = geom.centroid
    cx, cy = c.x.to_numpy(), c.y.to_numpy()
    keep = np.zeros(len(geom), dtype=bool)
    counts = {}
    for u, (x0, y0, x1, y1) in tiles.items():
        m = (cx >= x0) & (cx < x1) & (cy > y0) & (cy <= y1)
        counts[u] = int(m.sum())
        keep |= m
    out = gpd.GeoDataFrame({"geometry": geom[keep].reset_index(drop=True)},
                           crs=crs)
    multi = bool((out.geometry.geom_type == "MultiPolygon").any())
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    try:
        pyogrio.write_dataframe(
            out, dst, layer=layer, driver="GPKG",
            geometry_type="MultiPolygon" if multi else "Polygon")
    except PermissionError:
        raise FieldLabelError(tr("The outlines file is open in another "
                                 "program. Close it and try again.")) \
            from None
    return counts


def fill_gaps(study_path, to_label, copier=None):
    """A partial reference (``audit.reference_coverage: partial``): draw the
    missing places in FairSample to get a full audit.

    Copies the person's outlines that lie in sampled places into the
    study's outlines file, marks every sampled place that already has the
    reference (not in ``to_label``, the report's ``gap_plan``) as finished
    (outlines, or 'No buildings here' when the complete reference has none
    there), and makes the outlines file the reference over the whole area
    (``reference_coverage`` removed). The places in ``to_label`` are then
    drawn on the Label step as usual. The old reference and coverage are
    kept in ``inputs/gap_fill.json``. Returns the new_study.Result; nothing
    is changed on a refusal."""
    from . import new_study, reference_coverage
    Result = new_study.Result
    if _task(study_path) != TASK:
        return Result(message=tr("Drawing the missing places is for the "
                                 "Buildings audit only."))
    data = _data(study_path)
    audit = dict(data.get("audit") or {})
    base = os.path.dirname(os.path.abspath(study_path))
    cov = reference_coverage.from_audit(audit, base)
    if cov.mode != reference_coverage.PARTIAL \
            or reference_state(study_path) != "other":
        return Result(message=tr("This study's reference does not cover "
                                 "only some places, so there is nothing "
                                 "to add."))
    fc = (data.get("strata") or {}).get("from_counts") or {}
    if isinstance(fc, dict) and fc.get("source") == "reference":
        # the groups are counted from the reference: another reference
        # file would give other groups, so another sample
        return Result(message=tr(
            "The groups of this study are counted from your reference, so "
            "changing the reference would change the sample. Add the "
            "missing buildings to your own reference file instead, then "
            "set the reference to 'The whole area'."))
    dst = reference_path(study_path)
    if os.path.exists(dst):
        return Result(message=tr(
            "The study already has outlines drawn in FairSample "
            "(inputs/reference_buildings.gpkg). Move that file out of the "
            "study folder first, so nothing drawn is lost."))
    try:
        s = open_session(study_path)
    except FieldLabelError as exc:
        return Result(message=str(exc))
    todo = {str(u) for u in to_label}
    if not todo <= set(s.order):
        return Result(message=tr("These results are from another sample. "
                                 "Run the audit again first."))
    src = os.path.normpath(os.path.join(base, str(audit["reference"])))
    try:
        counts = (copier or copy_outlines)(src, dst, s.crs, s.tiles)
    except FieldLabelError as exc:
        return Result(message=str(exc))
    old = {k: audit.get(k) for k in ("reference", "reference_coverage",
                                     "coverage", "coverage_description")}
    audit = reference_coverage.build(audit, None)
    audit["reference"] = REF_REL
    data["audit"] = audit
    res = new_study._write_validated(str(study_path), data)
    if not res.ok:
        os.remove(dst)
        return res
    for u in s.order:
        if u not in todo:
            s.label(u, DONE if counts.get(u, 0) else NONE)
    s.save()
    with open(os.path.join(base, *GAP_FILL_REL.split("/")), "w",
              encoding="utf-8") as fh:
        json.dump({"previous": old, "to_label": sorted(todo)}, fh, indent=1)
    res.message = tr(
        "Your outlines are copied into the study. Draw the buildings in the "
        "%1 places still to label on the Label step, then run the audit "
        "again.").replace("%1", str(len(todo)))
    return res


def outlines_finished(study_path, reader=None) -> bool:
    """Step 6 is done in Check mode: the reference is the outlines drawn
    here and every sampled place is finished (``check_ready`` says yes)."""
    try:
        if (_task(study_path) != TASK
                or reference_state(study_path) != "this"
                or not os.path.isfile(reference_path(study_path))):
            return False
        return check_ready(study_path, reader) == ""
    except Exception:  # noqa: BLE001 - unreadable: not done
        return False
