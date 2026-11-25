# SPDX-License-Identifier: GPL-2.0-or-later
"""core/groups: catalogue from the library, write/remove layers, roles.

Run: python tests/core/test_groups.py (or pytest).
"""
import os
import random
import sys
import tempfile

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import groups as g  # noqa: E402
from fairsample_qgis.core import library, new_study  # noqa: E402


def _study():
    folder = os.path.join(tempfile.mkdtemp(), "s")
    res = new_study.create_study("S", folder, "SAM3 roofs",
                                 rng=random.Random(1))
    assert res.ok, res.message
    return res.path


def _load(p):
    with open(p, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _fake(fn, *a):
    orig = library.load_and_validate
    library.load_and_validate = lambda p: (None, [])
    try:
        return fn(*a)
    finally:
        library.load_and_validate = orig


def test_catalogue_is_library_ghsl_only():
    from fairsample.strata.fetch import GHSL_PRODUCTS
    ids = [e.id for e in g.catalogue()]
    assert set(ids) == set(GHSL_PRODUCTS)
    assert "ghs_smod" in ids
    assert not {"landscan_global", "meta_rwi"} & set(ids)
    smod = g.entry("ghs_smod")
    assert smod.backend == "ghsl" and not smod.needs_file
    assert smod.default_class_table == "l1"
    assert smod.categories == ["water", "rural", "town_semidense", "city"]
    assert "l2" in smod.class_tables and smod.axis and smod.info()


def test_checks():
    assert g.check_choices({}) == g.NEEDS_ONE
    assert g.check_choices({"ghs_smod": g.Choice("ghs_smod", g.REPORT)}) \
        == g.NEEDS_ONE
    assert g.check_choices({"ghs_smod": g.Choice("ghs_smod")}) == ""
    assert g.check_choices({"nope": g.Choice("nope")})
    assert g.check_choices({"ghs_smod": g.Choice("ghs_smod", "x")})
    assert g.check_choices({"ghs_smod": g.Choice("ghs_smod",
                                                 class_table="zz")})
    # a design layer outside the catalogue also satisfies the rule
    assert g.check_choices({}, other_design=1) == ""


def test_write_and_remove():
    p = _study()
    ch = g.default_choices()
    assert set(ch) == {e.id for e in g.catalogue()}
    res = _fake(g.apply_choices, p, ch)
    assert res.ok, res.message
    d = _load(p)
    assert d["strata"]["layers"]["ghs_smod"] == {"backend": "ghsl",
                                                 "class_table": "l1"}
    assert "report_axes" not in d.get("output", {})
    assert set(g.read_choices(p)) == set(ch)
    res = _fake(g.apply_choices, p, {"ghs_smod": g.Choice("ghs_smod")})
    assert res.ok
    assert list(_load(p)["strata"]["layers"]) == ["ghs_smod"]


def test_results_only_adds_report_axis():
    p = _study()
    axis = g.entry("ghs_built_c").axis
    ch = {"ghs_smod": g.Choice("ghs_smod", g.DESIGN, "l1"),
          "ghs_built_c": g.Choice("ghs_built_c", g.REPORT)}
    assert _fake(g.apply_choices, p, ch).ok
    d = _load(p)
    assert d["strata"]["layers"]["ghs_built_c"]["role"] == "report"
    assert d["output"]["report_axes"] == ["stratum", axis]
    assert g.read_choices(p)["ghs_built_c"].role == g.REPORT
    ch["ghs_built_c"].role = g.DESIGN
    assert _fake(g.apply_choices, p, ch).ok
    d = _load(p)
    assert "role" not in d["strata"]["layers"]["ghs_built_c"]
    assert "report_axes" not in d["output"]


def test_refused_leaves_file_unchanged():
    p = _study()
    with open(p, "rb") as fh:
        before = fh.read()
    res = _fake(g.apply_choices, p, {})
    assert not res.ok and res.message == g.NEEDS_ONE

    def boom(_p):
        raise ValueError("nope")
    orig = library.load_and_validate
    library.load_and_validate = boom
    try:
        res = g.apply_choices(p, g.default_choices())
    finally:
        library.load_and_validate = orig
    with open(p, "rb") as fh:
        assert not res.ok and fh.read() == before


def test_keeps_other_layers_and_options():
    p = _study()
    d = _load(p)
    d["strata"] = {"layers": {
        "mine": {"backend": "local_raster", "path": "x.tif", "bins": 3},
        "ghs_smod": {"backend": "ghsl", "inputs": ["a"]}}}
    with open(p, "w", encoding="utf-8") as fh:
        yaml.safe_dump(d, fh)
    assert _fake(g.apply_choices, p, {}).ok   # other design layer exists
    layers = _load(p)["strata"]["layers"]
    assert list(layers) == ["mine"]


# -- own layer as a group (backend: vector) ---------------------------------

def _polys(numeric=False):
    """Two squares side by side in EPSG:32736 (metres)."""
    import geopandas as gpd
    from shapely.geometry import box
    vals = [1.0, 9.0] if numeric else ["north district", "south district"]
    gdf = gpd.GeoDataFrame({"grp": vals, "other": ["a", "b"]},
                           geometry=[box(0, 0, 1000, 1000),
                                     box(1000, 0, 2000, 1000)],
                           crs="EPSG:32736")
    path = os.path.join(tempfile.mkdtemp(), "districts.gpkg")
    gdf.to_file(path, layer="districts", driver="GPKG")
    return path


def test_own_name_and_checks():
    assert g.own_name("My Districts (2020)") == "my_districts_2020"
    assert g.own_name("ghs_smod") == "own_ghs_smod"
    assert g.own_name("***") == "layer"
    path = _polys()
    ok = g.OwnLayer("d", path, "grp")
    assert g.check_own(ok) == ""
    assert g.check_own(g.OwnLayer("d", "nope.gpkg", "grp"))
    assert g.check_own(g.OwnLayer("d", path, ""))
    assert g.check_own(g.OwnLayer("d", path, "grp", role="x"))
    assert g.check_own(g.OwnLayer("d", path, "grp", bins=7))
    assert g.check_own(g.OwnLayer("d", path, "grp", bins=3,
                                  labels=["a", "b"]))


def test_own_layer_write_read_remove():
    p = _study()
    src = _polys()
    own = g.OwnLayer("districts", src, "grp", layer="districts",
                     source_name="Districts 2020")
    res = _fake(g.apply_choices, p, {}, own)   # own layer alone is a design
    assert res.ok, res.message
    d = _load(p)
    sp = d["strata"]["layers"]["districts"]
    assert sp == {"backend": "vector", "path": "inputs/districts.gpkg",
                  "field": "grp", "layer": "districts"}
    assert os.path.exists(os.path.join(os.path.dirname(p), "inputs",
                                       "districts.gpkg"))
    back = g.read_own(p)
    assert back.name == "districts" and back.field == "grp"
    assert back.source_name == "Districts 2020" and back.role == g.DESIGN
    assert os.path.exists(back.path)
    # catalogue choices are kept when own is left alone
    res = _fake(g.apply_choices, p, {"ghs_smod": g.Choice("ghs_smod")})
    assert res.ok and "districts" in _load(p)["strata"]["layers"]
    # None removes it and its sidecar
    res = _fake(g.apply_choices, p, {"ghs_smod": g.Choice("ghs_smod")}, None)
    assert res.ok and list(_load(p)["strata"]["layers"]) == ["ghs_smod"]
    assert g.read_own(p) is None
    assert not os.path.exists(os.path.join(os.path.dirname(p), "inputs",
                                           g.OWN_SIDECAR))


def test_own_layer_number_results_only_and_report_axis():
    p = _study()
    own = g.OwnLayer("remote", _polys(True), "grp", role=g.REPORT, bins=2,
                     labels=["near", "far"])
    ch = {"ghs_smod": g.Choice("ghs_smod")}
    res = _fake(g.apply_choices, p, ch, own)
    assert res.ok, res.message
    d = _load(p)
    assert d["strata"]["layers"]["remote"]["role"] == "report"
    assert d["strata"]["layers"]["remote"]["bins"] == 2
    assert d["output"]["report_axes"] == ["stratum", "remote_class"]
    assert g.read_own(p).bins == 2 and g.read_own(p).role == g.REPORT
    # alone and results-only: the sample would have no design group
    res = _fake(g.apply_choices, p, {}, own)
    assert not res.ok and res.message == g.NEEDS_ONE
    # replacing drops the old axis
    own2 = g.OwnLayer("remote", _polys(True), "grp", role=g.DESIGN, bins=3)
    assert _fake(g.apply_choices, p, ch, own2).ok
    assert "report_axes" not in _load(p).get("output", {})


def test_own_layer_validated_by_real_library():
    """No fake: the library accepts the written layer (needs geopandas)."""
    p = _study()
    d = _load(p)
    d["aoi"] = {"path": _polys()}
    with open(p, "w", encoding="utf-8") as fh:
        yaml.safe_dump(d, fh)
    own = g.OwnLayer("districts", _polys(), "grp", layer="districts")
    res = g.apply_choices(p, {}, own)
    assert res.ok, res.message
    # a field that is not in the file is refused by the library at run time,
    # not by the plugin; a missing file is refused here in plain words
    bad = g.OwnLayer("d2", os.path.join(os.path.dirname(p), "no.gpkg"), "x")
    assert not g.apply_choices(p, {}, bad).ok


def test_own_layer_library_reads_it():
    """Round trip through the library's VectorLayer + classify_layer."""
    import types

    import numpy as np
    import pandas as pd
    from fairsample.strata.layers import VectorLayer, classify_layer
    ctx = types.SimpleNamespace(crs="EPSG:32736")
    frame = pd.DataFrame({"x": [500.0, 1500.0, 5000.0],
                          "y": [500.0, 500.0, 500.0]})
    vl = VectorLayer(_polys(), field="grp", layer="districts")
    spec = vl.layer_spec("districts")
    cls = classify_layer(vl.sample(frame, spec=spec, ctx=ctx), spec)
    assert list(cls) == ["north district", "south district", "missing"]
    vn = VectorLayer(_polys(True), field="grp", bins=2)
    sn = vn.layer_spec("remote", labels=["near", "far"])
    raw = vn.sample(frame, spec=sn, ctx=ctx)
    assert sn.kind == "continuous" and np.isnan(raw[2])


def test_no_combined_score_or_bypass():
    with open(g.__file__, encoding="utf-8") as fh:
        src = fh.read().lower()
    assert "coreset" not in src and "fairness_score" not in src


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
    print("OK")
