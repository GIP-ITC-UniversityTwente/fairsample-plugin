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


def test_no_combined_score_or_bypass():
    with open(g.__file__, encoding="utf-8") as fh:
        src = fh.read().lower()
    assert "coreset" not in src and "fairness_score" not in src


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
    print("OK")
