# SPDX-License-Identifier: GPL-2.0-or-later
"""core/digitise: the outlines layer, per-place counts by the library's
centroid rule, per-place status (zero outlines vs unvisited) and the
completeness refusal in front of Run check.
Run: python tests/core/test_digitise.py
"""
import csv
import os
import pathlib
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import digitise as dg  # noqa: E402
from fairsample_qgis.core import field_labels as fl  # noqa: E402
from fairsample_qgis.core import run_job  # noqa: E402
from fairsample_qgis.core.field_labels import FieldLabelError  # noqa: E402

FIX = pathlib.Path(__file__).resolve().parents[1] / "fixtures"


def _study(reference="ref.gpkg"):
    """A copy of the fixture study with its design in out/."""
    d = tempfile.mkdtemp()
    for n in ("aoi.geojson", "pred.gpkg", "ref.gpkg", "study.yaml"):
        shutil.copy(FIX / n, d)
    shutil.copytree(FIX / "out", os.path.join(d, "out"))
    p = os.path.join(d, "study.yaml")
    if reference == "this":
        crs, _ = dg.read_context(dg.design_paths(p)[1])
        dg.ensure_layer(p, crs)
        res = dg.apply_reference(p)
        assert res.ok, res.message
    return p


def _raises(fn, *a):
    try:
        fn(*a)
    except FieldLabelError as exc:
        return str(exc)
    raise AssertionError("no refusal")


class Fake:
    """Stands in for the file: outlines as centroids per place."""
    def __init__(self, s, per_place):
        self.cents = []
        for u, n in per_place.items():
            x0, y0, x1, y1 = s.tiles[u]
            self.cents += [((x0 + x1) / 2, (y0 + y1) / 2)] * n

    def __call__(self, path, crs):
        return list(self.cents)


def test_is_training_reads_design_purpose():
    d = tempfile.mkdtemp()
    p = os.path.join(d, "study.yaml")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("design: {task: instance, purpose: training}\n")
    assert dg.is_training(p)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("design: {task: instance, purpose: validation}\n")
    assert not dg.is_training(p)
    assert not dg.is_training(os.path.join(d, "missing.yaml"))


def test_map_chosen_reads_audit_predicted():
    d = tempfile.mkdtemp()
    p = os.path.join(d, "study.yaml")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("design: {task: instance}\n")
    assert not dg.map_chosen(p)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("design: {task: instance}\naudit: {predicted: m.gpkg}\n")
    assert dg.map_chosen(p)
    assert not dg.map_chosen(os.path.join(d, "missing.yaml"))


def test_counts_follow_the_librarys_tile_rule():
    p = _study()
    crs, size = dg.read_context(dg.design_paths(p)[1])
    tiles = dg.read_tiles(dg.design_paths(p)[0], size)
    import pyogrio
    lyr = pyogrio.list_layers(str(FIX / "ref.gpkg"))[0][0]
    cents = dg.read_centroids(str(FIX / "ref.gpkg"), crs, layer=lyr)
    counts, outside = dg.count_outlines(cents, tiles)
    import csv
    with open(dg.design_paths(p)[0], newline="", encoding="utf-8") as fh:
        want = {r["unit_id"]: int(r["reference_count"])
                for r in csv.DictReader(fh)}
    assert counts == want, (counts, want)
    assert outside > 0 and sum(counts.values()) + outside == len(cents)


def test_layer_is_empty_polygon_in_design_crs_without_fields():
    p = _study()
    crs, _ = dg.read_context(dg.design_paths(p)[1])
    path = dg.ensure_layer(p, crs)
    assert path.endswith(os.path.join("inputs", "reference_buildings.gpkg"))
    import pyogrio
    info = pyogrio.read_info(path, layer="buildings")
    assert info["geometry_type"] == "Polygon" and info["features"] == 0
    assert info["fields"].size == 0
    from pyproj import CRS
    assert CRS.from_user_input(info["crs"]).equals(CRS.from_user_input(crs))
    assert dg.read_centroids(path, crs) == []


def test_zero_outlines_is_not_unvisited():
    p = _study()
    s = dg.open_session(p)
    a, b, c, d = s.order[:4]
    assert s.kind(a) == "unvisited"
    s.mark_none(a, 0)
    s.mark_done(b, 2)
    s.cant_tell(c)
    assert [s.kind(u) for u in (a, b, c, d)] == \
        ["none", "outlines", "cant_tell", "unvisited"]
    k = s.summary_counts()
    assert (k["none"], k["outlines"], k["cant_tell"]) == (1, 1, 1)
    assert "No outline" in _raises(s.mark_done, d, 0)
    assert "outline(s)" in _raises(s.mark_none, d, 3)
    assert "not in the sample" in _raises(s.mark_none, "999999", 0)
    s.mark_done(c, 1)                     # a place can be revisited
    assert s.kind(c) == "outlines" and c not in s.skipped
    s.save()
    s2 = dg.open_session(p)
    assert [s2.kind(u) for u in (a, b, c, d)] == \
        ["none", "outlines", "outlines", "unvisited"]


def test_fixed_order_by_unit_id():
    s = dg.open_session(_study())
    assert s.order == sorted(s.order, key=int)


def test_reference_state_and_writer():
    p = _study()
    assert dg.reference_state(p) == "other"
    assert dg.check_ready(p) == ""        # their own file is not judged
    assert not dg.outlines_finished(p)    # ... and is not a drawn label
    crs, _ = dg.read_context(dg.design_paths(p)[1])
    dg.ensure_layer(p, crs)
    res = dg.apply_reference(p)
    assert res.ok, res.message
    assert dg.reference_state(p) == "this"
    assert "reference_buildings.gpkg" in open(p, encoding="utf-8").read()


def test_check_refused_until_every_place_is_finished():
    p = _study("this")
    s = dg.open_session(p)
    n = len(s.order)
    msg = dg.check_ready(p)
    assert f"Places not finished yet: {n}." in msg and \
        "No buildings here" in msg
    # all but one finished: still refused
    for u in s.order[:-1]:
        s.mark_none(u, 0)
    s.save()
    assert "Places not finished yet: 1." in dg.check_ready(p)
    # "Can't tell" does not block: the library leaves it out as nonresponse
    s.cant_tell(s.order[-1])
    s.save()
    assert dg.check_ready(p) == ""
    assert dg.outlines_finished(p)
    # everything finished: allowed, and step 6 is done
    s.mark_none(s.order[-1], 0)
    s.save()
    assert dg.check_ready(p) == ""
    assert dg.outlines_finished(p)
    # every place "Can't tell": nothing to check, said plainly
    for u in s.order:
        s.cant_tell(u)
    s.save()
    assert "nothing to check" in dg.check_ready(p)


def test_run_check_writes_the_status_of_every_place():
    p = _study("this")
    s = dg.open_session(p)
    a, b = s.order[0], s.order[1]
    for u in s.order:
        s.mark_none(u, 0)
    s.cant_tell(b)
    s.save()
    assert dg.write_for_check(p) == ""
    out = fl.labels_path(p)
    with open(out, newline="", encoding="utf-8") as fh:
        rows = list(csv.reader(fh))
    assert rows[0] == ["unit_id", "status"]
    status = dict(rows[1:])
    assert len(status) == len(s.order)
    assert status[a] == "none_present" and status[b] == "cant_tell"
    assert "inputs/labels.csv" in open(p, encoding="utf-8").read()
    # the library reads the table: no validation error
    from fairsample.config import load_config, validate_config
    errs = [q.message for q in validate_config(load_config(p), structured=True)
            if q.severity == "error"]
    assert errs == [], errs
    # the reference is no longer the drawn file: the table is unhooked
    text = open(p, encoding="utf-8").read().replace(
        dg.REF_REL, "ref.gpkg")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)
    assert dg.write_for_check(p) == ""
    assert "labels" not in fl._audit(p)


def test_marks_that_no_longer_match_the_file_block():
    p = _study("this")
    s = dg.open_session(p)
    for u in s.order:
        s.mark_none(u, 0)
    s.mark_done(s.order[0], 1)            # claims an outline that is not there
    s.save()
    assert "Places not finished yet: 1." in dg.check_ready(p)
    s.mark_none(s.order[0], 0)
    s.save()
    # marked empty but an outline was drawn in afterwards
    assert "Places not finished yet: 1." in dg.check_ready(
        p, reader=Fake(s, {s.order[0]: 1}))
    assert dg.check_ready(p) == ""


def test_real_outline_file_is_counted():
    import geopandas as gpd
    from shapely.geometry import box
    p = _study("this")
    s = dg.open_session(p)
    x0, y0, x1, y1 = s.tiles[s.order[0]]
    g = gpd.GeoDataFrame(
        geometry=[box(x0 + 10, y0 + 10, x0 + 30, y0 + 30),
                  box(x0 + 50, y0 + 50, x0 + 70, y0 + 70),
                  box(x1 + 5000, y1 + 5000, x1 + 5020, y1 + 5020)],
        crs=s.crs)
    g.to_file(dg.reference_path(p), layer="buildings", driver="GPKG")
    t = s.tally()
    assert t.counts[s.order[0]] == 2 and t.outside == 1
    for u in s.order:
        if t.counts[u]:
            s.mark_done(u, t.counts[u])
        else:
            s.mark_none(u, 0)
    s.save()
    assert dg.check_ready(p) == ""


def test_run_job_refuses_before_the_library_runs():
    p = _study("this")
    called = []
    r = run_job.execute(p, load=lambda path: called.append("load"),
                        run=lambda *a, **k: called.append("run"))
    assert not r.ok and "not finished yet" in r.message and not called
    r = run_job.execute(p, load=lambda path: called.append("load") or (
        type("C", (), {"output": {}})(), []),
        run=lambda *a, **k: called.append("run"), stage="design")
    assert r.ok and called == ["load", "run"]


if __name__ == "__main__":
    n = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            n += 1
            print("ok", name)
    print(f"ALL {n} PASSED")
