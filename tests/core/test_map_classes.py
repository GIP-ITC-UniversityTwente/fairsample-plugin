# SPDX-License-Identifier: GPL-2.0-or-later
"""core/map_classes: the map's classes read from the map (raster pixel values,
a vector map's class field), checked, and saved by step 2 so Check and save
passes for Land cover and Damage.
Run: python tests/core/test_map_classes.py
"""
import os
import pathlib
import shutil
import sys
import tempfile

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import map_classes as mc  # noqa: E402
from fairsample_qgis.core import map_reference as m  # noqa: E402
from fairsample_qgis.core.field_labels import FieldLabelError  # noqa: E402

FIX = pathlib.Path(__file__).resolve().parents[1] / "fixtures"


def _raster(d, values, nodata=0):
    import numpy as np
    import rasterio
    from rasterio.transform import from_origin
    a = np.array(values, dtype="uint8")
    p = os.path.join(d, "cover.tif")
    with rasterio.open(p, "w", driver="GTiff", height=a.shape[0],
                       width=a.shape[1], count=1, dtype="uint8",
                       crs="+proj=longlat +datum=WGS84 +no_defs",
                       nodata=nodata,
                       transform=from_origin(30.0, -1.9, 0.001, 0.001)) as f:
        f.write(a, 1)
    return p


def _vector(d):
    import geopandas as gpd
    from shapely.geometry import box
    g = gpd.GeoDataFrame(
        {"damage": ["minor", "none", "minor", None],
         "code": [2, 1, 2, 3]},
        geometry=[box(i, 0, i + 1, 1) for i in range(4)], crs="EPSG:4326")
    p = os.path.join(d, "dmg.gpkg")
    g.to_file(p)
    return p


def test_raster_worldcover_codes_get_names_and_nodata_is_left_out():
    d = tempfile.mkdtemp()
    p = _raster(d, [[10, 40, 0], [50, 10, 0]])
    rows = mc.read_from_map(p)
    assert [(c.name, c.value) for c in rows] == [
        ("tree", 10), ("crop", 40), ("built", 50)]
    assert mc.needs_values(p)


def test_raster_other_codes_get_numbered_names():
    d = tempfile.mkdtemp()
    rows = mc.read_from_map(_raster(d, [[1, 2], [2, 7]]))
    assert [(c.name, c.value) for c in rows] == [
        ("class 1", 1), ("class 2", 2), ("class 7", 7)]


def test_vector_text_field_gives_names_and_number_field_values():
    d = tempfile.mkdtemp()
    p = _vector(d)
    rows = mc.read_from_map(p, "damage")
    assert [(c.name, c.value) for c in rows] == [("minor", None),
                                                 ("none", None)]
    assert not mc.needs_values(p, "damage")
    rows = mc.read_from_map(p, "code")
    assert [c.value for c in rows] == [1, 2, 3]
    assert mc.needs_values(p, "code")
    try:
        mc.read_from_map(p, "")
        assert False, "no field: refused"
    except FieldLabelError as exc:
        assert "field" in str(exc)


def test_check_names_and_values_plainly():
    C = mc.MapClass
    assert "Read classes" in mc.check([], True)
    assert "name" in mc.check([C("", 1)], True)
    assert "once: a" in mc.check([C("a", 1), C("a", 2)], True)
    assert "dataset's value" in mc.check([C("a", None)], True)
    assert "once: 1" in mc.check([C("a", 1), C("b", 1)], True)
    assert mc.check([C("a"), C("b")], False) == ""
    assert mc.parse_value("250,0") == 250 and mc.parse_value("x") is None


def test_apply_and_read_back():
    C = mc.MapClass
    a = mc.apply({"predicted": "x.tif", "class_values": {"old": 1}},
                 [C(" tree ", 10), C("crop", 40)], True)
    assert a["classes"] == ["tree", "crop"]
    assert a["class_values"] == {"tree": 10, "crop": 40}
    a = mc.apply(a, [C("minor"), C("none")], False)
    assert "class_values" not in a and a["predicted"] == "x.tif"


def _semantic_study():
    d = tempfile.mkdtemp()
    for f in ("aoi.geojson", "study.yaml"):
        shutil.copy(FIX / f, d)
    p = os.path.join(d, "study.yaml")
    with open(p, encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    data.pop("strata", None)
    data["design"]["task"] = "semantic"
    data.pop("audit", None)
    with open(p, "w", encoding="utf-8") as fh:
        yaml.safe_dump(data, fh)
    return d, p


def test_check_and_save_writes_the_classes_of_a_raster_map():
    """Step 2 for Land cover with a raster map: the class list goes in with
    the map, so the library's 'needs audit.classes' never comes up."""
    d, p = _semantic_study()
    tif = _raster(d, [[10, 40], [50, 10]])
    mr = m.MapReference(predicted=tif, audit_target="WorldCover",
                        label_here=True, classes=[],
                        values_needed=True)
    assert "Read classes" in m.check_inputs(mr)
    mr.classes = mc.read_from_map(tif)
    r = m.apply(p, mr)
    assert r.ok, r.message
    with open(p, encoding="utf-8") as fh:
        audit = yaml.safe_load(fh)["audit"]
    assert audit["classes"] == ["tree", "crop", "built"]
    assert audit["class_values"] == {"tree": 10, "crop": 40, "built": 50}
    assert [c.name for c in mc.read_saved(p)] == ["tree", "crop", "built"]
    assert mc.read_saved(p)[1].value == 40


def test_check_and_save_keeps_the_field_of_a_vector_map():
    from fairsample_qgis.core import map_values as mv
    d, p = _semantic_study()
    vec = _vector(d)
    mr = m.MapReference(predicted=vec, audit_target="dmg", label_here=True,
                        classes=mc.read_from_map(vec, "damage"))
    assert "field" in m.check_inputs(mr)
    mr.class_field = "damage"
    r = m.apply(p, mr)
    assert r.ok, r.message
    assert mv.read_source(p).field == "damage"
    with open(p, encoding="utf-8") as fh:
        audit = yaml.safe_load(fh)["audit"]
    assert audit["classes"] == ["minor", "none"]
    assert "class_values" not in audit

def _aoi(d, x1):
    import geopandas as gpd
    from shapely.geometry import box
    p = os.path.join(d, f"aoi_{x1}.geojson")
    gpd.GeoDataFrame(geometry=[box(30.0, -1.902, x1, -1.9)],
                     crs="+proj=longlat +datum=WGS84 +no_defs").to_file(p)
    return p


def test_a_map_smaller_than_the_study_area_is_named_on_step_2():
    d = tempfile.mkdtemp()
    tif = _raster(d, [[10, 40], [50, 10]])      # lon 30.000 .. 30.002
    assert mc.coverage_note(tif, _aoi(d, 30.002)) == ""
    assert abs(mc.uncovered_share(tif, _aoi(d, 30.004)) - 0.5) < 1e-6
    note = mc.coverage_note(tif, _aoi(d, 30.004))
    assert "50% of it is outside the dataset" in note, note
    assert mc.coverage_note(tif, os.path.join(d, "missing.geojson")) == ""


def test_run_check_names_places_the_map_does_not_reach():
    from fairsample_qgis.core import map_values as mv
    why = mv._plain(ValueError(
        "1 sampled place(s) has no map pixels, e.g. unit_id ['10268']. "
        "Class shares must add up to 1: name the class for uncovered "
        "ground with outside=, or fix the map"))
    assert why.startswith("Places with no value in the dataset: 1 (for example "
                          "unit_id 10268)"), why
    assert "outside=" not in why
    assert mv._plain(ValueError("other")).endswith("read: other")



if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v()
    print("ok")
