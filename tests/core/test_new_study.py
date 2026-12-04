# SPDX-License-Identifier: GPL-2.0-or-later
"""core/new_study with the real library template; the validator is faked
except in the last test.

Run: python tests/core/test_new_study.py (or pytest).
"""
import os
import random
import sys
import tempfile

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import library, new_study  # noqa: E402
from fairsample_qgis.core.new_study import Area  # noqa: E402


def _study(target="SAM3 roofs"):
    d = tempfile.mkdtemp()
    folder = os.path.join(d, "Kigali 2026")
    res = new_study.create_study("Kigali 2026", folder, target,
                                 rng=random.Random(1))
    assert res.ok, res.message
    return d, folder, res.path


def _load(path):
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _apply(path, area, fake=lambda p: (None, [])):
    orig = library.load_and_validate
    library.load_and_validate = fake
    try:
        return new_study.apply_area(path, area)
    finally:
        library.load_and_validate = orig


def _file(d, name="aoi.geojson"):
    p = os.path.join(d, name)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("{}")
    return p


def test_slug_and_folder():
    assert new_study.slug("Kigali 2026 / v2") == "kigali_2026_v2"
    assert new_study.slug("???") == "study"
    assert new_study.default_folder("A b", "D").endswith(
        os.path.join("FairSample", "a_b"))


def test_defaults_come_from_library_template():
    from fairsample.config import EXAMPLE
    tpl = yaml.safe_load(EXAMPLE)
    d, folder, path = _study()
    data = _load(path)
    for k, v in tpl["design"].items():
        if k not in ("seed", "audit_target"):
            assert data["design"][k] == v, k
    assert data["budget"] == tpl["budget"]
    assert data["design"]["audit_target"] == "SAM3 roofs"
    assert 1000 <= data["design"]["seed"] <= 9999
    assert data["output"] == {"dir": "outputs", "name": "kigali_2026"}
    assert "strata" not in data and "audit" not in data
    assert os.path.isdir(os.path.join(folder, "inputs"))
    assert os.path.isdir(os.path.join(folder, "outputs"))


def test_requires_name_folder_and_audit_target():
    d = tempfile.mkdtemp()
    assert new_study.create_study("", d, "x").message == new_study.NEEDS_NAME
    assert new_study.create_study("n", "", "x").message == new_study.NEEDS_FOLDER
    r = new_study.create_study("n", os.path.join(d, "f"), "  ")
    assert not r.ok and "name" in r.message
    assert not os.path.exists(os.path.join(d, "f"))


def test_refuses_existing_study():
    d, folder, path = _study()
    r = new_study.create_study("again", folder, "x")
    assert not r.ok and "already a study" in r.message
    assert _load(path)["aoi"]["name"] == "Kigali 2026"


def test_file_is_utf8():
    d = tempfile.mkdtemp()
    r = new_study.create_study("Kigali \u2013 \u00d1", os.path.join(d, "k"),
                               "\u041a\u0430\u0440\u0442\u0430")
    raw = open(r.path, "rb").read()
    assert not raw.startswith((b"\xff\xfe", b"\xfe\xff"))
    assert "Kigali \u2013 \u00d1" in raw.decode("utf-8")


def test_area_copied_and_validated():
    d, folder, path = _study()
    seen = []

    def fake(p):
        seen.append(_load(p))
        return None, ["warn"]
    res = _apply(path, Area(aoi=_file(d)), fake)
    assert res.ok and res.validated and res.notes == ["warn"]
    assert seen[0]["aoi"]["path"] == "inputs/aoi.geojson"
    assert os.path.exists(os.path.join(folder, "inputs", "aoi.geojson"))
    assert _load(path)["aoi"]["path"] == "inputs/aoi.geojson"
    assert _load(path)["aoi"]["name"] == "Kigali 2026"
    assert not os.path.exists(os.path.join(folder, ".fairsample_new.yaml"))


def test_link_instead_of_copy_and_layer():
    d, folder, path = _study()
    res = _apply(path, Area(aoi=_file(d), aoi_layer="aoi", copy=False))
    assert res.ok
    data = _load(path)
    assert data["aoi"]["path"] == "../aoi.geojson"
    assert data["aoi"]["layer"] == "aoi"
    assert not os.listdir(os.path.join(folder, "inputs"))


def test_mask_needs_reason():
    d, folder, path = _study()
    m = _file(d, "builtup.gpkg")
    r = _apply(path, Area(aoi=_file(d), mask=m))
    assert not r.ok and r.message == new_study.NEEDS_REASON
    r = _apply(path, Area(aoi=_file(d), mask=m, mask_description="insecure"))
    assert r.ok
    a = _load(path)["aoi"]
    assert a["mask"] == "inputs/builtup.gpkg"
    assert a["mask_description"] == "insecure"
    # clearing the mask removes both keys
    assert _apply(path, Area(aoi=_file(d))).ok
    assert "mask" not in _load(path)["aoi"]
    assert "mask_description" not in _load(path)["aoi"]


def _poly(d, name, box, crs="EPSG:4326"):
    import geopandas as gpd
    from shapely.geometry import box as mk
    p = os.path.join(d, name)
    gpd.GeoDataFrame({"a": [1]}, geometry=[mk(*box)], crs=crs).to_file(
        p, driver="GPKG")
    return p


def test_several_masks_merged_with_reasons():
    import geopandas as gpd
    d, folder, path = _study()
    m1 = _poly(d, "a.gpkg", (0, 0, 1, 1))
    m2 = _poly(d, "b.gpkg", (3000000, 0, 3000001, 1), "EPSG:3857")
    area = Area(aoi=_file(d), masks=[
        new_study.Mask(m1, "insecure"),
        new_study.Mask(m2, " no road   access "),
        new_study.Mask(m1, "insecure")])
    # a row without a reason is refused
    bad = Area(aoi=_file(d), masks=[new_study.Mask(m1, "insecure"),
                                    new_study.Mask(m2, "  ")])
    r = _apply(path, bad)
    assert not r.ok and r.message == new_study.NEEDS_REASON
    r = _apply(path, area)
    assert r.ok, r.message
    a = _load(path)["aoi"]
    assert a["mask"] == "inputs/mask_merged.gpkg"
    assert a["mask_description"] == "insecure; no road access"
    g = gpd.read_file(os.path.join(folder, a["mask"]))
    assert list(g["reason"]) == ["insecure", "no road access", "insecure"]
    assert g.crs.to_epsg() == 4326
    # reopening gives the rows back, in order
    rows = new_study.read_masks(path)
    assert [m.reason for m in rows] == ["insecure", "no road access",
                                        "insecure"]
    assert all(os.path.exists(m.path) for m in rows)
    # back to one mask: file used directly, merged file removed
    r = _apply(path, Area(aoi=_file(d), masks=[new_study.Mask(m1, "x")]))
    assert r.ok and _load(path)["aoi"]["mask"] == "inputs/a.gpkg"
    assert not os.path.exists(os.path.join(folder, "inputs",
                                           "mask_merged.gpkg"))
    assert [m.reason for m in new_study.read_masks(path)] == ["x"]
    # none: everything cleared
    assert _apply(path, Area(aoi=_file(d))).ok
    assert "mask" not in _load(path)["aoi"]
    assert new_study.read_masks(path) == []


def test_read_masks_single_from_study_only():
    d, folder, path = _study()
    m = _file(d, "builtup.gpkg")
    assert _apply(path, Area(aoi=_file(d), mask=m,
                             mask_description="insecure")).ok
    os.remove(os.path.join(folder, "inputs", "mask_sources.json"))
    rows = new_study.read_masks(path)
    assert len(rows) == 1 and rows[0].reason == "insecure"


def test_library_refusal_keeps_old_file():
    d, folder, path = _study()
    before = open(path, "rb").read()

    def boom(p):
        raise ValueError("bad tile size")
    r = _apply(path, Area(aoi=_file(d)), boom)
    assert not r.ok and "cannot use" in r.message
    assert open(path, "rb").read() == before


def test_missing_inputs():
    d, folder, path = _study()
    assert new_study.apply_area(path, Area()).message == new_study.NEEDS_AOI
    r = new_study.apply_area(path, Area(aoi=os.path.join(d, "nope.shp")))
    assert "could not be found" in r.message


def test_shapefile_sidecars_copied():
    d, folder, path = _study()
    shp = _file(d, "a.shp")
    _file(d, "a.dbf")
    _file(d, "a.prj")
    assert new_study.bring_in(folder, shp) == "inputs/a.shp"
    assert sorted(os.listdir(os.path.join(folder, "inputs"))) == [
        "a.dbf", "a.prj", "a.shp"]


def test_file_already_in_study_is_not_copied():
    d, folder, path = _study()
    p = _file(folder, "mine.geojson")
    assert new_study.bring_in(folder, p) == "mine.geojson"


def test_saved_area_is_read_back_for_the_page():
    d, folder, path = _study()
    assert new_study.read_area(path) == (None, None)
    r = _apply(path, new_study.Area(aoi=_file(d)))
    assert r.ok, r.message
    p, layer = new_study.read_area(path)
    assert p == os.path.join(folder, "inputs", "aoi.geojson") and layer is None
    # saving the shown file again keeps it where it is (no second copy)
    r = _apply(path, new_study.Area(aoi=p))
    assert r.ok and _load(path)["aoi"]["path"] == "inputs/aoi.geojson"


def test_split_source():
    assert new_study.split_source("C:/x/a.gpkg|layername=aoi") == \
        ("C:/x/a.gpkg", "aoi")
    assert new_study.split_source("C:/x/a.shp") == ("C:/x/a.shp", None)


def test_real_library_accepts_created_study():
    d, folder, path = _study()
    aoi = os.path.join(d, "aoi.geojson")
    with open(aoi, "w", encoding="utf-8") as fh:
        fh.write('{"type":"FeatureCollection","features":[{"type":"Feature",'
                 '"properties":{},"geometry":{"type":"Polygon","coordinates":'
                 '[[[30.0,-1.95],[30.02,-1.95],[30.02,-1.93],[30.0,-1.93],'
                 '[30.0,-1.95]]]}}]}')
    res = new_study.apply_area(path, Area(aoi=aoi))
    # Everything but the groups (strata, chosen at step 3) is accepted.
    assert res.ok, res.message
    assert not res.validated and "groups" in res.message
    assert _load(path)["aoi"]["path"] == "inputs/aoi.geojson"
    # with groups added, the library accepts the whole file
    data = _load(path)
    data["strata"] = {"layers": {"ghs_smod": {"backend": "ghsl",
                                              "class_table": "l1"}}}
    with open(path, "w", encoding="utf-8") as fh:
        yaml.safe_dump(data, fh)
    cfg, notes = library.load_and_validate(path)
    assert cfg.design["audit_target"] == "SAM3 roofs"


def test_other_library_refusals_are_not_swallowed():
    d, folder, path = _study()
    data = _load(path)
    data["design"]["tile_size_m"] = -5
    with open(path, "w", encoding="utf-8") as fh:
        yaml.safe_dump(data, fh)
    r = new_study.apply_area(path, Area(aoi=_file(d)))
    assert not r.ok and "cannot use" in r.message


def test_refusal_before_groups_names_only_the_real_fault():
    """A study made from scratch has no groups before step 3: when something
    else is wrong (here a missing map), the message names only that."""
    d, folder, path = _study()
    aoi = os.path.join(d, "aoi.geojson")
    with open(aoi, "w", encoding="utf-8") as fh:
        fh.write('{"type":"FeatureCollection","features":[{"type":"Feature",'
                 '"properties":{},"geometry":{"type":"Polygon","coordinates":'
                 '[[[30.0,-1.95],[30.02,-1.95],[30.02,-1.93],[30.0,-1.93],'
                 '[30.0,-1.95]]]}}]}')
    data = _load(path)
    data["audit"] = {"predicted": "inputs/no_such_map.gpkg"}
    with open(path, "w", encoding="utf-8") as fh:
        yaml.safe_dump(data, fh)
    r = new_study.apply_area(path, Area(aoi=aoi))
    assert not r.ok and "no_such_map.gpkg" in r.message, r.message
    assert "strata" not in r.message, r.message


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
            print("ok", n)
