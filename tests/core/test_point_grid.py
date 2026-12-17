# SPDX-License-Identifier: GPL-2.0-or-later
"""core/point_grid: the grid, the share rule, completeness, export, reload
and the Run check refusals for Land cover.
Run: python tests/core/test_point_grid.py
"""
import csv
import os
import pathlib
import shutil
import sys
import tempfile
from decimal import Decimal

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import run_job  # noqa: E402
from fairsample_qgis.core import point_grid as pg  # noqa: E402
from fairsample_qgis.core.field_labels import FieldLabelError  # noqa: E402

FIX = pathlib.Path(__file__).resolve().parents[1] / "fixtures"
CLASSES = ["trees", "crops", "built", "water"]


def _study(classes=CLASSES):
    d = tempfile.mkdtemp()
    for n in ("aoi.geojson", "pred.gpkg", "ref.gpkg"):
        shutil.copy(FIX / n, d)
    shutil.copytree(FIX / "out", os.path.join(d, "out"))
    cfg = yaml.safe_load((FIX / "study.yaml").read_text(encoding="utf-8"))
    cfg["design"]["task"] = "semantic"
    cfg["audit"]["classes"] = list(classes)
    p = os.path.join(d, "study.yaml")
    with open(p, "w", encoding="utf-8") as fh:
        yaml.safe_dump(cfg, fh)
    return p


def _raises(fn, *a):
    try:
        fn(*a)
    except FieldLabelError as exc:
        return str(exc)
    raise AssertionError("no refusal")


def _session(p, create=True):
    s = pg.open_session(p)
    if create:
        pg.ensure_points(s)
    return s


def _classify(s, uid, cls_by_pid):
    pg.write_classes(s.points_file,
                     {(uid, pid): c for pid, c in cls_by_pid.items()})


def _all(c, n=25):
    return {pid: c for pid in range(1, n + 1)}


def test_grid_is_25_cell_centres_numbered_from_the_north_west():
    pts = pg.point_positions((0, 0, 250, 250))
    assert len(pts) == 25 and [p[0] for p in pts] == list(range(1, 26))
    assert pts[0] == (1, 25.0, 225.0) and pts[4] == (5, 225.0, 225.0)
    assert pts[24] == (25, 225.0, 25.0)
    assert all(0 < x < 250 and 0 < y < 250 for _, x, y in pts)


def test_points_file_has_the_fields_and_every_place_gets_25():
    p = _study()
    s = _session(p)
    t = s.read()
    assert set(t) == set(s.order) and all(len(v) == 25 for v in t.values())
    assert all(c == "" for v in t.values() for c in v.values())
    import geopandas as gpd
    g = gpd.read_file(s.points_file, layer="points")
    assert list(g.columns) == ["unit_id", "point_id", "class", "geometry"]
    # a point lies inside its tile (design CRS, tile = centre +- half size)
    u = g.iloc[0]
    x0, y0, x1, y1 = s.tiles[str(u["unit_id"])]
    assert x0 < u.geometry.x < x1 and y0 < u.geometry.y < y1
    assert str(g.crs) != "None"


def test_share_rule_counts_and_sums_to_one():
    pts = ["trees"] * 10 + ["crops"] * 5 + ["built"] * 10
    sh = pg.shares(pts, CLASSES)
    assert sh == {"trees": "0.400000", "crops": "0.200000",
                  "built": "0.400000", "water": "0.000000"}
    assert sum(Decimal(v) for v in sh.values()) == 1


def test_share_rows_sum_to_exactly_one_even_when_rounding_bites():
    for n in (3, 7, 9, 11, 13):
        for combo in ([n, 0, 0, 0], [1, n - 1, 0, 0], [1, 1, n - 2, 0]):
            if min(combo[:3]) < 0 or sum(combo) != n:
                continue
            pts = [c for c, k in zip(CLASSES, combo) for _ in range(k)]
            sh = pg.shares(pts, CLASSES)
            assert sum(Decimal(v) for v in sh.values()) == 1, (n, combo, sh)
            for c, k in zip(CLASSES, combo):      # a class with no points
                assert (k == 0) == (Decimal(sh[c]) == 0)   # stays zero
    sh = pg.shares(["trees", "crops", "built"] * 3, CLASSES[:3])
    assert sum(Decimal(v) for v in sh.values()) == 1


def test_share_refuses_an_unset_or_foreign_point():
    assert "classes" in _raises(pg.shares, ["trees", ""], CLASSES)
    assert "classes" in _raises(pg.shares, ["trees", "sand"], CLASSES)


def test_complete_only_when_every_point_has_a_class():
    p = _study()
    s = _session(p)
    u = s.order[0]
    assert s.kind(u) == "unvisited"
    _classify(s, u, {pid: "trees" for pid in range(1, 25)})   # 24 of 25
    assert s.kind(u) == "partial" and s.sync(u) == "partial"
    assert s.status(u) == "open"
    _classify(s, u, {25: "water"})
    assert s.kind(u) == "complete" and s.sync(u) == "complete"
    assert s.status(u) == "done" and s.counts().done == 1
    # a foreign value in the file is not a class
    _classify(s, u, {3: "sand"})
    assert s.kind(u) == "partial" and s.sync(u) == "partial"
    assert s.status(u) == "open"


def test_cant_tell_is_skipped_and_stays_until_completed():
    p = _study()
    s = _session(p)
    u = s.order[1]
    s.cant_tell(u)
    assert s.kind(u) == "cant_tell" and s.counts().skipped == 1
    assert s.sync(u) == "cant_tell"
    _classify(s, u, _all("crops"))
    assert s.sync(u) == "complete" and s.status(u) == "done"
    assert u not in s.skipped


def test_next_unfinished_skips_complete_places_and_wraps():
    p = _study()
    s = _session(p)
    n = len(s.order)
    assert n >= 4
    for u in s.order:
        if u not in (s.order[1], s.order[3]):
            _classify(s, u, _all("trees"))      # complete, not yet synced
    _classify(s, s.order[3], {1: "crops"})      # partial
    s.cant_tell(s.order[1])
    assert s.next_unfinished(0) == 1
    assert s.next_unfinished(1) == 3
    assert s.next_unfinished(3) == 1             # wraps past the end
    assert s.unfinished_places() == "2, 4"
    _classify(s, s.order[1], _all("water"))
    _classify(s, s.order[3], _all("water"))
    s.sync(s.order[1])            # the page syncs on each class
    assert s.next_unfinished(0) is None and s.unfinished_places() == ""


def test_unknown_place_is_refused_never_added():
    s = _session(_study())
    assert "not in the sample" in _raises(s.place_points, "99999")
    assert "not in the sample" in _raises(s.cant_tell, "99999")


def test_reload_by_labels_load():
    p = _study()
    s = _session(p)
    a, b, c = s.order[:3]
    _classify(s, a, _all("trees"))
    s.sync(a)
    s.cant_tell(b)
    s.save()
    s2 = pg.open_session(p)             # FieldLabels.load via open_session
    assert s2.status(a) == "done" and s2.status(b) == "skipped"
    assert s2.status(c) == "open" and s2.order == s.order
    assert s2.kind(a) == "complete"
    # a file from another kind of audit is refused
    s.labels[c] = "forest"
    s.save()
    assert "another kind of audit" in _raises(pg.open_session, p)


def test_export_has_ref_columns_that_sum_to_one_and_skips_the_rest():
    p = _study()
    s = _session(p)
    a, b, c = s.order[:3]
    mix = {pid: ("trees" if pid <= 10 else "crops" if pid <= 15 else "built")
           for pid in range(1, 26)}
    _classify(s, a, mix)
    _classify(s, b, _all("water"))
    s.sync(a)
    s.sync(b)
    s.cant_tell(c)
    out = os.path.join(os.path.dirname(p), "labels.csv")
    assert pg.export_csv(s, out) == 2
    with open(out, newline="", encoding="utf-8") as fh:
        rows = list(csv.reader(fh))
    assert rows[0] == ["unit_id", "ref_trees", "ref_crops", "ref_built",
                       "ref_water", "status"]
    assert [r[0] for r in rows[1:]] == [a, b, c]
    assert rows[1][1:] == ["0.400000", "0.200000", "0.400000", "0.000000",
                           "done"]
    assert rows[2][1:] == ["0.000000", "0.000000", "0.000000", "1.000000",
                           "done"]
    for r in rows[1:3]:
        assert sum(Decimal(v) for v in r[1:-1]) == 1
    # the "Can't tell" place: no shares, status cant_tell
    assert rows[3][1:] == ["", "", "", "", "cant_tell"]
    # nothing complete -> refusal, no file written
    q = _study()
    s2 = _session(q)
    assert "No place" in _raises(pg.export_csv, s2,
                                 os.path.join(os.path.dirname(q), "x.csv"))


def test_check_refused_until_every_place_is_complete():
    p = _study()
    why = pg.check_ready(p)                      # no points file yet
    assert "not finished yet" in why and "library update" not in why
    s = _session(p)
    for u in s.order[:-1]:
        _classify(s, u, _all("trees"))
        s.sync(u)
    s.save()
    why = pg.check_ready(p)
    assert why.startswith("Places not finished yet: 1.")
    assert not pg.labels_finished(p)
    last = s.order[-1]
    s.cant_tell(last)
    s.save()
    # "Can't tell" does not block: the library leaves it out
    assert pg.check_ready(p) == ""
    _classify(s, last, _all("water"))
    s.sync(last)
    s.save()
    # the pinned library runs Land cover: a complete grid passes
    assert pg.LIBRARY_RUNS_SEMANTIC and pg.check_ready(p) == ""
    assert pg.labels_finished(p)   # ticks the Label step
    # the switch still refuses in plain words when turned off
    pg.LIBRARY_RUNS_SEMANTIC = False
    try:
        assert pg.check_ready(p) == pg.NEEDS_LIBRARY
    finally:
        pg.LIBRARY_RUNS_SEMANTIC = True


def test_run_check_writes_the_labels_file_from_the_points():
    p = _study()
    s = _session(p)
    for u in s.order:
        _classify(s, u, _all("trees"))
        s.sync(u)
    s.save()

    def maps(study, classes):
        return {u: {c: float(c == "crops") for c in classes}
                for u in s.order}
    assert pg.write_for_check(p, map_shares=maps) == ""
    out = pg.field_labels.labels_path(p)
    with open(out, newline="", encoding="utf-8") as fh:
        rows = list(csv.reader(fh))
    assert rows[0][:2] == ["unit_id", "ref_trees"] and "map_crops" in rows[0]
    assert len(rows) == len(s.order) + 1
    cfg = yaml.safe_load(open(p, encoding="utf-8"))
    assert cfg["audit"]["labels"] == "inputs/labels.csv", cfg["audit"]
    # labelled again: the next Run check writes the new class
    _classify(s, s.order[0], _all("water"))
    s.sync(s.order[0])
    s.save()
    assert pg.write_for_check(p, map_shares=maps) == ""
    with open(out, newline="", encoding="utf-8") as fh:
        row = next(r for r in csv.reader(fh) if r[0] == s.order[0])
    assert row[rows[0].index("ref_water")] == "1.000000", row

    def broken(study, classes):
        raise RuntimeError("disk")
    assert "could not be read: disk" in pg.write_for_check(
        p, map_shares=broken)
    # nothing labelled here, or another task: nothing to do
    assert pg.write_for_check(_study(), map_shares=broken) == ""


def test_other_tasks_are_not_judged_and_classes_are_needed():
    p = os.path.join(tempfile.mkdtemp(), "study.yaml")
    d = tempfile.mkdtemp()
    for n in ("aoi.geojson", "pred.gpkg", "ref.gpkg", "study.yaml"):
        shutil.copy(FIX / n, d)
    shutil.copytree(FIX / "out", os.path.join(d, "out"))
    assert pg.check_ready(os.path.join(d, "study.yaml")) == ""
    assert "Land cover" in _raises(pg.open_session,
                                   os.path.join(d, "study.yaml"))
    q = _study(classes=["trees"])
    assert "at least two" in _raises(pg.open_session, q)
    del p


def test_run_job_refuses_an_unfinished_land_cover_grid():
    p = _study()
    called = []
    r = run_job.execute(p, load=lambda path: called.append("load"),
                        run=lambda *a, **k: called.append("run"))
    assert not r.ok and "not finished yet" in r.message and not called
    # the design stage is never held back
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
