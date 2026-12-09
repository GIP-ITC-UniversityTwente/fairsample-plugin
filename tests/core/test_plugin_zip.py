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


def test_library_is_bundled_and_loads_first():
    """The zip carries the pinned library in ext/, unchanged, with its licence and
    a dist-info naming the commit; with ext/ first on sys.path, Python loads it and
    the library's own provenance reports the pinned commit."""
    import subprocess
    import sys
    mod = load()
    _, commit = mod.read_pin()
    with tempfile.TemporaryDirectory() as tmp:
        assert mod.main(["--out", tmp, "--allow-dirty"]) == 0
        path = [os.path.join(tmp, n) for n in os.listdir(tmp) if n.endswith(".zip")][0]
        with zipfile.ZipFile(path) as z:
            names = z.namelist()
            meta = z.read("fairsample_qgis/metadata.txt").decode()
            init = z.read("fairsample_qgis/ext/fairsample/__init__.py")
            z.extractall(tmp)
        lib = os.path.join(HERE, "..", "..", "..", "package")
        orig = subprocess.run(["git", "-C", lib, "show", commit + ":fairsample/__init__.py"],
                              capture_output=True).stdout
        assert init == orig, "the bundled library must be an unchanged copy"
        dist = [n for n in names if n.startswith("fairsample_qgis/ext/fairsample-")
                and n.endswith(".dist-info/direct_url.json")]
        assert len(dist) == 1, dist
        assert any(n.endswith(".dist-info/LICENSE") for n in names)
        assert "fairsampleLibrary=" in meta and commit[:7] in meta
        assert not [n for n in names if "__pycache__" in n]
        ext = os.path.join(tmp, "fairsample_qgis", "ext")
        code = ("import sys; sys.path.insert(0, sys.argv[1]); import fairsample, json; "
                "from fairsample._provenance import software_info; "
                "print(json.dumps([fairsample.__file__, software_info()]))")
        r = subprocess.run([sys.executable, "-I", "-c", code, ext],
                           capture_output=True, text=True, cwd=tmp)
        assert r.returncode == 0, r.stderr
        import json
        where, info = json.loads(r.stdout.strip().splitlines()[-1])
        assert os.path.abspath(where).startswith(os.path.abspath(ext)), where
        assert info.get("git_sha") == commit, info


if __name__ == "__main__":
    test_zip_contents()
    test_metadata_validation()
    test_library_is_bundled_and_loads_first()
    print("ok")
