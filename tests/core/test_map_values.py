# SPDX-License-Identifier: GPL-2.0-or-later
"""core/map_values: the map's class (Damage) and class shares (Land cover) at
the sampled places, read by the library's map_labels helpers, written into
the labels files, and a real Land cover check run on them.
Run: python tests/core/test_map_values.py
"""
import csv
import json
import os
import pathlib
import shutil
import sys
import tempfile
from decimal import Decimal

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import digitise, run_job  # noqa: E402
from fairsample_qgis.core import field_labels as fl  # noqa: E402
from fairsample_qgis.core import map_values as mv  # noqa: E402
from fairsample_qgis.core import point_grid as pg  # noqa: E402
from fairsample_qgis.core.field_labels import FieldLabelError  # noqa: E402

FIX = pathlib.Path(__file__).resolve().parents[1] / "fixtures"
DAMAGE = ["intact", "damaged"]
COVER = ["trees", "water"]


def _study(task, classes, map_file=True):
    d = tempfile.mkdtemp()
    for n in ("aoi.geojson", "pred.gpkg", "ref.gpkg"):
        shutil.copy(FIX / n, d)
    shutil.copytree(FIX / "out", os.path.join(d, "out"))
    cfg = yaml.safe_load((FIX / "study.yaml").read_text(encoding="utf-8"))
    cfg["design"]["task"] = task
    cfg["audit"]["classes"] = list(classes)
    if map_file:
        cfg["audit"]["predicted"] = "classmap.gpkg"
    p = os.path.join(d, "study.yaml")
    with open(p, "w", encoding="utf-8") as fh:
        yaml.safe_dump(cfg, fh)
    return p


def _tiles(p):
    csv_path, side = digitise.design_paths(p)
    crs, size = digitise.read_context(side)
    return crs, digitise.read_tiles(csv_path, size)


def _write_map(p, rows):
    import geopandas as gpd
    from shapely.geometry import box
    crs, _ = _tiles(p)
    gdf = gpd.GeoDataFrame([{"cls": c, "geometry": box(*b)} for c, b in rows],
                           geometry="geometry", crs=crs)
    gdf.to_file(os.path.join(os.path.dirname(p), "classmap.gpkg"),
                driver="GPKG")


def _damage_map(p):
    """Each sampled tile is one polygon: the first half 'damaged', the rest
    'intact'. Returns {unit_id: class}."""
    _, tiles = _tiles(p)
    order = sorted(tiles, key=lambda u: int(u))
    half = len(order) // 2
    want = {u: ("damaged" if i < half else "intact")
            for i, u in enumerate(order)}
    _write_map(p, [(want[u], tiles[u]) for u in order])
    return want


def _cover_map(p):
    """Each sampled tile is split: west quarter 'water', the rest 'trees'."""
    _, tiles = _tiles(p)
    rows = []
    for x0, y0, x1, y1 in tiles.values():
        xm = x0 + (x1 - x0) / 4
        rows += [("water", (x0, y0, xm, y1)), ("trees", (xm, y0, x1, y1))]
    _write_map(p, rows)


def _raises(fn, *a, **k):
    try:
        fn(*a, **k)
    except FieldLabelError as exc:
        return str(exc)
    raise AssertionError("no refusal")


def test_source_round_trip_and_defaults():
    p = _study("classification", DAMAGE)
    assert mv.read_source(p) == mv.MapSource()
    mv.save_source(p, mv.MapSource("cls", "majority", "intact"))
    assert mv.read_source(p) == mv.MapSource("cls", "majority", "intact")
    assert "read" in _raises(mv.save_source, p, mv.MapSource("cls", "x"))


def test_plain_refusals_before_the_library():
    p = _study("classification", DAMAGE)
    assert "could not be found" in _raises(mv.labels_for, p,
                                           mv.MapSource("cls"), DAMAGE)
    _damage_map(p)
    assert mv.map_fields(mv.map_path(p)) == ["cls"]
    assert "Choose the field" in _raises(mv.labels_for, p, mv.MapSource(),
                                         DAMAGE)
    assert "no field 'kind'" in _raises(mv.labels_for, p,
                                        mv.MapSource("kind"), DAMAGE)
    q = _study("classification", DAMAGE, map_file=False)
    data = yaml.safe_load(open(q, encoding="utf-8"))
    data["audit"]["predicted"] = "classmap.tif"
    yaml.safe_dump(data, open(q, "w", encoding="utf-8"))
    open(os.path.join(os.path.dirname(q), "classmap.tif"), "wb").close()
    assert "dataset value of each class" in _raises(mv.labels_for, q,
                                                mv.MapSource(), DAMAGE)


def test_damage_map_label_comes_from_the_library_and_is_exported():
    p = _study("classification", DAMAGE)
    want = _damage_map(p)
    got, notes = mv.labels_for(p, mv.MapSource("cls"), DAMAGE)
    assert got == want and notes == []
    # a class the study does not know is named, in plain words
    _write_map(p, [("rubble", b) for b in _tiles(p)[1].values()])
    assert "rubble" in _raises(mv.labels_for, p, mv.MapSource("cls"), DAMAGE)
    want = _damage_map(p)
    csv_path, _ = digitise.design_paths(p)
    s = fl.open_session(p, csv_path)
    for u in s.order[:3]:
        s.label(u, "intact")
    out = os.path.join(os.path.dirname(p), "labels.csv")
    n = fl.export_csv(s, p, out, map_labels=got)
    rows = list(csv.DictReader(open(out, encoding="utf-8")))
    assert n == 3 and list(rows[0]) == ["unit_id", "ref_label", "map_label",
                                        "status"]
    assert all(r["map_label"] == want[r["unit_id"]] for r in rows)


def test_damage_gap_left_empty_with_a_note_or_outside_class():
    p = _study("classification", DAMAGE)
    _, tiles = _tiles(p)
    order = sorted(tiles, key=int)
    _write_map(p, [("damaged", tiles[u]) for u in order[1:]])
    got, notes = mv.labels_for(p, mv.MapSource("cls"), DAMAGE)
    assert order[0] not in got and len(got) == len(order) - 1 and notes
    got, notes = mv.labels_for(p, mv.MapSource("cls", outside="intact"),
                               DAMAGE)
    assert got[order[0]] == "intact" and not notes


def _complete_grid(p, cls="trees"):
    s = pg.open_session(p)
    pg.ensure_points(s)
    pg.write_classes(s.points_file, {(u, pid): cls for u in s.order
                                     for pid in range(1, 26)})
    for u in s.order:
        s.sync(u)
    s.save()
    return s


def test_land_cover_map_shares_exported_beside_the_reference():
    p = _study("semantic", COVER)
    _cover_map(p)
    sh = mv.shares_for(p, mv.MapSource("cls"), COVER)
    assert all(abs(v["water"] - 0.25) < 1e-9 and abs(v["trees"] - 0.75)
               < 1e-9 for v in sh.values())
    s = _complete_grid(p)
    out = os.path.join(os.path.dirname(p), "labels.csv")
    n = pg.export_csv(s, out, map_shares=sh)
    rows = list(csv.DictReader(open(out, encoding="utf-8")))
    assert n == len(s.order)
    assert list(rows[0]) == ["unit_id", "ref_trees", "ref_water",
                             "map_trees", "map_water", "status"]
    for r in rows:
        assert r["map_water"] == "0.250000" and r["ref_trees"] == "1.000000"
        assert sum(Decimal(r[c]) for c in ("map_trees", "map_water")) == 1
    # a share missing for a finished place is refused, not written short
    del sh[s.order[0]]
    assert "no dataset shares" in _raises(pg.export_csv, s, out, map_shares=sh)


def test_fixed_row_sums_to_exactly_one():
    r = pg.fixed_row({"a": 1 / 3, "b": 1 / 3, "c": 1 / 3}, ["a", "b", "c"])
    assert sum(Decimal(v) for v in r.values()) == 1
    assert pg.fixed_row({"a": 1.0, "b": 0.0}, ["a", "b"])["b"] == "0.000000"


def test_land_cover_gap_refused_unless_outside_class():
    p = _study("semantic", COVER)
    _, tiles = _tiles(p)
    _write_map(p, [("trees", (x0, y0, (x0 + x1) / 2, y1))
                   for x0, y0, x1, y1 in tiles.values()])
    assert "not fully covered" in _raises(mv.shares_for, p,
                                          mv.MapSource("cls"), COVER)
    sh = mv.shares_for(p, mv.MapSource("cls", outside="water"), COVER)
    assert all(abs(v["water"] - 0.5) < 1e-9 for v in sh.values())


def test_land_cover_check_runs_with_the_library():
    p = _study("semantic", COVER)
    _cover_map(p)
    s = _complete_grid(p)
    # one place "Can't tell": the library leaves it out as nonresponse
    cant = s.order[3]
    s.cant_tell(cant)
    s.save()
    assert pg.LIBRARY_RUNS_SEMANTIC and pg.check_ready(p) == ""
    out = os.path.join(os.path.dirname(p), "inputs", "labels.csv")
    sh = mv.shares_for(p, mv.MapSource("cls"), COVER)
    pg.export_csv(s, out, map_shares=sh)
    r = pg.use_labels(p, out)
    assert r.ok, r.message
    data = yaml.safe_load(open(p, encoding="utf-8"))
    assert data["audit"]["labels"] == "inputs/labels.csv"
    mv.save_source(p, mv.MapSource("cls"))   # Run check reads it
    res = run_job.execute(p)
    assert res.ok, res.message
    rep = [f for f in os.listdir(os.path.join(os.path.dirname(p), "out"))
           if f.endswith("_report.json")]
    assert rep
    j = json.load(open(os.path.join(os.path.dirname(p), "out", rep[0]),
                       encoding="utf-8"))
    assert "trees" in json.dumps(j)
    resp = j["response"]
    assert resp["n_cant_tell"] == 1 and resp["cant_tell_unit_ids"] == [int(cant)]
    assert j["n_tiles"] == len(s.order) - 1
    from fairsample_qgis.core import lights
    lines = lights.response_lines(j, "stratum")
    assert lines and lines[0].startswith(f"1 of {len(s.order)} places")


if __name__ == "__main__":
    n = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            n += 1
            print(f"ok {name}")
    print(f"{n} checks passed")
