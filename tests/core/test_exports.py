# SPDX-License-Identifier: GPL-2.0-or-later
"""core/exports against the clean fixture.

Run: python tests/core/test_exports.py (or pytest).
"""
import os
import pathlib
import sys
import tempfile
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import exports, results  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "fixtures" / "out"


def test_available():
    keys = [e.key for e in exports.available(results.locate(OUT))]
    assert keys == ["groups_csv", "tiles_geojson", "design_csv",
                    "design_geojson"]


def test_copy_is_identical():
    res = results.locate(OUT)
    with tempfile.TemporaryDirectory() as tmp:
        for e in exports.available(res):
            dest = exports.save_copy(e, pathlib.Path(tmp) / e.default_name)
            assert dest.read_bytes() == e.source.read_bytes()


def test_permission_error_is_plain():
    e = exports.available(results.locate(OUT))[0]
    with mock.patch("shutil.copyfile", side_effect=PermissionError):
        try:
            exports.save_copy(e, "x.csv")
        except exports.ExportError as exc:
            assert "open in Excel" in str(exc)
        else:
            raise AssertionError("expected ExportError")


if __name__ == "__main__":
    test_available()
    test_copy_is_identical()
    test_permission_error_is_plain()
    print("OK")
