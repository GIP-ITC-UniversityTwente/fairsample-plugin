# SPDX-License-Identifier: GPL-2.0-or-later
"""core/design_fields: values, schema-allowed lists, validate-then-save.

Run: python tests/core/test_design_fields.py (or pytest).
"""
import os
import random
import sys
import tempfile

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import design_fields as df  # noqa: E402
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


def _fake(path, f):
    orig = library.load_and_validate
    library.load_and_validate = lambda p: (None, [])
    try:
        return df.apply_fields(path, f)
    finally:
        library.load_and_validate = orig


def test_cards_match_library_schema():
    assert {v for _, v in df.CARDS} <= set(df.allowed("task"))
    assert {v for _, v in df.PURPOSES} == set(df.allowed("purpose"))


def test_no_nonprobability_path():
    with open(df.__file__, encoding="utf-8") as fh:
        src = fh.read()
    assert "coreset" not in src


def test_check_fields():
    assert df.check_fields(df.DesignFields()) == ""
    assert df.check_fields(df.DesignFields(task="change"))
    assert df.check_fields(df.DesignFields(purpose="x"))
    for bad in (0, -5, "abc", None, float("nan"), float("inf")):
        assert df.check_fields(
            df.DesignFields(tile_size_m=bad)) == df.NEEDS_TILE
    assert df.check_fields(df.DesignFields(seed=-1))
    assert df.check_fields(df.DesignFields(audit_target="  "))


def test_apply_writes_fields_and_keeps_target():
    p = _study()
    res = _fake(p, df.DesignFields(task="semantic", purpose="training",
                                   tile_size_m=500, seed=1234))
    assert res.ok, res.message
    d = _load(p)["design"]
    assert (d["task"], d["purpose"], d["tile_size_m"], d["seed"]) == (
        "semantic", "training", 500, 1234)
    assert d["audit_target"] == "SAM3 roofs"   # untouched when None
    f = df.read_fields(p)
    assert f.task == "semantic" and f.seed == 1234 and f.tile_size_m == 500


def test_custom_tile_and_rename_target():
    p = _study()
    assert _fake(p, df.DesignFields(tile_size_m=150.5,
                                    audit_target=" New map ")).ok
    d = _load(p)["design"]
    assert d["tile_size_m"] == 150.5 and d["audit_target"] == "New map"


def test_refused_leaves_file_unchanged():
    p = _study()
    with open(p, "rb") as fh:
        before = fh.read()
    res = _fake(p, df.DesignFields(tile_size_m=0))
    with open(p, "rb") as fh:
        assert not res.ok and fh.read() == before


def test_library_refusal_not_saved():
    p = _study()
    with open(p, "rb") as fh:
        before = fh.read()

    def boom(_p):
        raise ValueError("nope")
    orig = library.load_and_validate
    library.load_and_validate = boom
    try:
        res = df.apply_fields(p, df.DesignFields())
    finally:
        library.load_and_validate = orig
    with open(p, "rb") as fh:
        assert not res.ok and fh.read() == before


def test_missing_target_refused():
    p = _study()
    data = _load(p)
    del data["design"]["audit_target"]
    with open(p, "w", encoding="utf-8") as fh:
        yaml.safe_dump(data, fh)
    res = _fake(p, df.DesignFields())
    assert not res.ok and "name" in res.message.lower()


def test_seed_dice():
    assert 1000 <= df.new_seed(random.Random(3)) <= 9999


if __name__ == "__main__":
    for n, fn in list(globals().items()):
        if n.startswith("test_"):
            fn()
    print("ok")
