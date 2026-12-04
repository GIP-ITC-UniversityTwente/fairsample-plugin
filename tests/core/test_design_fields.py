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


def test_parse_ids():
    assert df.parse_ids("a, b;c\n a ,,") == ["a", "b", "c"]
    assert df.parse_ids(None) == [] and df.parse_ids(["x ", "x"]) == ["x"]


def test_target_inputs_write_read_remove_and_keep():
    p = _study()
    assert _fake(p, df.DesignFields(
        target_inputs=["vhr_imagery", "google_open_buildings_v3"])).ok
    assert _load(p)["design"]["audit_target_inputs"] == [
        "vhr_imagery", "google_open_buildings_v3"]
    assert df.read_fields(p).target_inputs == [
        "vhr_imagery", "google_open_buildings_v3"]
    assert _fake(p, df.DesignFields()).ok            # None: left alone
    assert "audit_target_inputs" in _load(p)["design"]
    assert _fake(p, df.DesignFields(target_inputs=[])).ok   # [] removes
    assert "audit_target_inputs" not in _load(p)["design"]
    assert df.read_fields(p).target_inputs == []


def test_target_inputs_real_library_and_hint():
    p = _study()
    d = _load(p)
    gj = os.path.join(os.path.dirname(p), "aoi.geojson")
    with open(gj, "w", encoding="utf-8") as fh:
        fh.write("{}")
    d["aoi"] = {"path": gj}
    with open(p, "w", encoding="utf-8") as fh:
        yaml.safe_dump(d, fh)
    res = df.apply_fields(p, df.DesignFields(target_inputs=["vhr_imagery"]))
    assert res.ok, res.message
    assert "only add" in df.INPUTS_HINT or "only add" in " ".join(
        df.INPUTS_HINT.split())
    assert "never remove" in df.INPUTS_HINT


def test_unknown_target_note_in_plain_words():
    raw = ("design.audit_target 'SAM3' is an unknown product; declare its "
           "inputs to enable the circularity check.")
    out = library.plain_notes([raw, "other note"])
    assert out[1] == "other note" and len(out) == 2
    assert "'SAM3'" in out[0] and "audit_target" not in out[0]
    assert "What was this map made from?" in out[0]
    # the real library's wording is still recognised (fixture target
    # 'test_predictions' has no declared inputs)
    fx = os.path.join(os.path.dirname(__file__), "..", "fixtures",
                      "study.yaml")
    _cfg, notes = library.load_and_validate(fx)
    assert any("does not know what 'test_predictions'" in n
               for n in notes), notes
    assert not any("unknown product" in n for n in notes), notes

if __name__ == "__main__":
    for n, fn in list(globals().items()):
        if n.startswith("test_"):
            fn()
    print("ok")


def test_reference_after_draw_notes_in_plain_words():
    # the library's wording (fairsample.config.validate_config)
    raws = {
        "classification": "a classification audit needs audit.labels, a "
                          "table with the map class and the reference class "
                          "of every sampled tile, before the report can run "
                          "(not needed to draw the design)",
        "semantic": "a semantic audit needs audit.labels, a table with the "
                    "class shares per sampled tile, before the report can "
                    "run (not needed to draw the design)",
        "instance": "an instance audit needs audit.reference, the reference "
                    "objects of the sampled tiles, before the report can run "
                    "(not needed to draw the design)",
    }
    for task, raw in raws.items():
        out = library.plain_notes([raw])[0]
        assert "audit." not in out and "step 6 (Label)" in out, (task, out)
    out = library.plain_notes(["audit.labels: no file at labels/x.csv yet; "
                               "it is needed before the report can run"])[0]
    assert "labels/x.csv" in out and "audit." not in out
