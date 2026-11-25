# SPDX-License-Identifier: GPL-2.0-or-later
"""core/audit_fields: overlap, label columns, read extent; read, validate-then-
save, task rules, label column pre-check.

Run: python tests/core/test_audit_fields.py (or pytest).
"""
import os
import random
import shutil
import sys
import tempfile

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import audit_fields as af  # noqa: E402
from fairsample_qgis.core import labels, library, new_study  # noqa: E402

FIXTURES = os.path.join(os.path.dirname(__file__), "..", "fixtures")


def _study(task=None):
    folder = os.path.join(tempfile.mkdtemp(), "s")
    res = new_study.create_study("S", folder, "SAM3 roofs",
                                 rng=random.Random(1))
    assert res.ok, res.message
    if task:
        d = _load(res.path)
        d.setdefault("design", {})["task"] = task
        with open(res.path, "w", encoding="utf-8") as fh:
            yaml.safe_dump(d, fh, sort_keys=False)
    return res.path


def _load(p):
    with open(p, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _fake(path, f, task=None):
    orig = library.load_and_validate
    library.load_and_validate = lambda p: (None, [])
    try:
        return af.apply_fields(path, f, task)
    finally:
        library.load_and_validate = orig


def test_schema_values():
    d = af.defaults()
    assert (d.iou, d.map_col, d.ref_col, d.read_extent) == (
        0.5, "map_label", "ref_label", "aoi")
    assert af.extent_values() == ["aoi", "sample"]      # 'all' hidden
    assert 0.5 in af.IOU_CHOICES and set(af.EXTENT_LABELS) >= set(
        af.extent_values())
    assert af.shows_iou("instance") and not af.shows_iou("semantic")
    assert af.shows_label_cols("classification")
    assert not af.shows_label_cols("instance")
    assert not af.shows_label_cols("semantic")


def test_roundtrip_and_default_removes_key():
    p = _study()
    assert af.read_fields(p) == af.defaults()
    assert _fake(p, af.AuditFields(0.25, "map_label", "ref_label",
                                   "sample")).ok
    a = _load(p)["audit"] if "audit" in _load(p) else {}
    assert a["iou_threshold"] == 0.25 and a["read_extent"] == "sample"
    r = af.read_fields(p)
    assert (r.iou, r.read_extent) == (0.25, "sample")
    assert _fake(p, af.defaults()).ok
    a = _load(p).get("audit") or {}
    assert "iou_threshold" not in a and "read_extent" not in a


def test_task_decides_what_is_written():
    p = _study("instance")
    assert _fake(p, af.AuditFields(0.75, "m", "r", "aoi")).ok
    a = _load(p)["audit"]
    assert a["iou_threshold"] == 0.75
    assert "map_label_col" not in a            # buildings: no label columns
    p = _study("classification")
    assert _fake(p, af.AuditFields(0.75, "dmg_map", "dmg_ref", "aoi")).ok
    a = _load(p)["audit"]
    assert a["map_label_col"] == "dmg_map" and a["ref_label_col"] == "dmg_ref"
    assert "iou_threshold" not in a            # damage: no overlap
    assert af.read_fields(p).map_col == "dmg_map"
    p = _study("semantic")
    assert _fake(p, af.AuditFields(0.25, "m", "r", "sample")).ok
    a = _load(p)["audit"]
    assert set(a) == {"read_extent"}


def test_refusals_leave_file_unchanged():
    p = _study("instance")
    before = open(p, encoding="utf-8").read()
    for bad in (0.3, 1, 0, True, None, "0.5"):
        res = af.apply_fields(p, af.AuditFields(bad))
        assert not res.ok and res.message, bad
    res = af.apply_fields(p, af.AuditFields(0.5, "map_label", "ref_label",
                                            "all"))
    assert not res.ok and "read" in res.message
    assert open(p, encoding="utf-8").read() == before
    p = _study("classification")
    before = open(p, encoding="utf-8").read()
    for m, r in (("", "x"), ("x", "  "), ("same", "same")):
        res = af.apply_fields(p, af.AuditFields(0.5, m, r, "aoi"))
        assert not res.ok and res.message, (m, r)
    assert open(p, encoding="utf-8").read() == before


def test_real_library_accepts_complete_study():
    folder = os.path.join(tempfile.mkdtemp(), "f")
    shutil.copytree(FIXTURES, folder, ignore=shutil.ignore_patterns("out"))
    p = os.path.join(folder, "study.yaml")
    res = af.apply_fields(p, af.AuditFields(0.25, "map_label", "ref_label",
                                            "sample"))
    assert res.ok, res.message
    assert _load(p)["audit"]["iou_threshold"] == 0.25


def test_missing_label_columns_message():
    assert af.missing_label_columns(["a", "map_label", "ref_label"],
                                    "map_label", "ref_label") == ""
    msg = af.missing_label_columns(["a", "map_label"], "map_label",
                                   "ref_label")
    assert "'ref_label'" in msg and "'map_label'" not in msg
    assert "Advanced" in msg


def test_labels_load_warns_about_missing_columns():
    import pandas as pd
    sample = pd.DataFrame({"unit_id": [1, 2]})
    lab = pd.DataFrame({"unit_id": [1, 2], "map_label": ["a", "b"]})
    path = os.path.join(tempfile.mkdtemp(), "labels.csv")
    open(path, "w").close()
    res = labels.load(
        path, "s.csv", read_sample=lambda p: sample,
        load_labels=lambda p, s, on="unit_id", layer=None: s.merge(
            lab, on="unit_id"),
        label_cols=("map_label", "ref_label"))
    assert res.ok and any("ref_label" in w for w in res.warnings)


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v()
    print("OK")
