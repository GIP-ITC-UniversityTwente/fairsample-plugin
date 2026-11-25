# SPDX-License-Identifier: GPL-2.0-or-later
"""scripts/make_plugin_zip.py: python tests/core/test_plugin_zip.py (no QGIS)."""
import importlib.util
import os
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "..", "scripts", "make_plugin_zip.py")


def load():
    spec = importlib.util.spec_from_file_location("make_plugin_zip", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_zip_contents():
    mod = load()
    with tempfile.TemporaryDirectory() as tmp:
        assert mod.main(["--out", tmp, "--allow-dirty"]) == 0
        zips = [n for n in os.listdir(tmp) if n.endswith(".zip")]
        assert len(zips) == 1 and zips[0].startswith("fairsample_qgis-")
        with zipfile.ZipFile(os.path.join(tmp, zips[0])) as z:
            names = z.namelist()
    assert {n.split("/")[0] for n in names} == {"fairsample_qgis"}
    assert "fairsample_qgis/metadata.txt" in names
    assert "fairsample_qgis/LICENSE" in names
    assert "fairsample_qgis/__init__.py" in names
    for lang in ("fr", "es", "pt", "nl"):
        assert "fairsample_qgis/i18n/fairsample_qgis_%s.qm" % lang in names
    for n in names:
        parts = n.split("/")
        assert not set(parts) & {"tests", "data", "venv", "dist", "__pycache__", ".git"}, n
        assert not n.endswith((".pyc", ".whl")), n


def test_metadata_validation():
    mod = load()
    errors, _ = mod.validate_metadata({"name": "x"})
    assert any("version" in e for e in errors)
    meta = mod.read_metadata(os.path.join(HERE, "..", "..", "fairsample_qgis", "metadata.txt"))
    errors, _ = mod.validate_metadata(meta)
    assert errors == [], errors


if __name__ == "__main__":
    test_zip_contents()
    test_metadata_validation()
    print("ok")
