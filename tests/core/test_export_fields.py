# SPDX-License-Identifier: GPL-2.0-or-later
"""core/export_fields: output.exports choices, read, validate-then-save, and
that missing export files do not break Results copies or the archive helper.

Run: python tests/core/test_export_fields.py (or pytest).
"""
import os
import random
import sys
import tempfile

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import export_fields as ef  # noqa: E402
from fairsample_qgis.core import exports, library, new_study  # noqa: E402
from fairsample_qgis.core import results, sample_summary  # noqa: E402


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
        return ef.apply_fields(path, f)
    finally:
        library.load_and_validate = orig


def test_schema_values():
    assert ef.allowed() == ["csv", "geojson"]
    assert ef.default() == ["csv", "geojson"]
    assert {v for v, _ in ef.LABELS} <= set(ef.allowed())
    assert "geopandas" in ef.HINT


def test_default_removes_key_and_roundtrip():
    p = _study()
    assert ef.read_fields(p).exports == ef.default()
    assert _fake(p, ef.ExportFields(["csv"])).ok
    assert _load(p)["output"]["exports"] == ["csv"]
    assert ef.read_fields(p).exports == ["csv"]
    assert _fake(p, ef.ExportFields([])).ok
    assert _load(p)["output"]["exports"] == []
    assert ef.read_fields(p).exports == []        # [] = none, not default
    assert _fake(p, ef.ExportFields(["geojson", "csv"])).ok
    assert "exports" not in _load(p)["output"]    # both = default, removed
    assert _load(p)["output"]["dir"]              # other keys survive


def test_refused_file_unchanged():
    p = _study()
    before = open(p, encoding="utf-8").read()
    for bad in (["shp"], ["csv", "csv"], "csv", [1], None):
        res = ef.apply_fields(p, ef.ExportFields(bad))
        assert not res.ok and res.message, bad
    assert open(p, encoding="utf-8").read() == before


def test_missing_export_files_do_not_break_results_or_archive():
    p = _study()
    folder = os.path.join(os.path.dirname(p), "outputs")
    os.makedirs(folder, exist_ok=True)
    # a design written with exports: []: gpkg, csv and sidecar only
    for ext in ("gpkg", "csv", "json"):
        with open(os.path.join(folder, f"S_design.{ext}"), "w") as fh:
            fh.write("x")
    res = results.Results(name="S", folder=__import__("pathlib").Path(folder))
    assert exports.available(res) == [] or all(
        e.source.is_file() for e in exports.available(res))
    ex = sample_summary.existing_design(p)
    assert ex.files and not ex.report_files
    new = sample_summary.archive_existing(p)
    assert new.endswith("_v1")
    assert os.path.isfile(os.path.join(folder, new + "_design.csv"))


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
