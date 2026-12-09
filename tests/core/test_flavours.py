# SPDX-License-Identifier: GPL-2.0-or-later
"""Official / field builds, the forbidden-pattern scan and plugins.xml (no QGIS).

    python tests/core/test_flavours.py
"""
import importlib.util
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "..", "scripts")
PKG = "fairsample_qgis"


def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


zipper = load("make_plugin_zip")
xmler = load("make_plugins_xml")


def build(tmp, flavour):
    assert zipper.main(["--flavour", flavour, "--out", tmp, "--allow-dirty"]) == 0
    name = zipper.zip_name(zipper.read_metadata(
        os.path.join(zipper.ROOT, PKG, "metadata.txt"))["version"], flavour)
    path = os.path.join(tmp, name)
    assert os.path.isfile(path), path
    with zipfile.ZipFile(path) as z:
        return path, {n: z.read(n) for n in z.namelist() if not n.endswith("/")}


def test_both_flavours():
    with tempfile.TemporaryDirectory() as tmp:
        opath, official = build(tmp, "official")
        fpath, field = build(tmp, "field")
        assert os.path.basename(opath) == "fairsample_qgis-0.1.0.zip"
        assert os.path.basename(fpath) == "fairsample_qgis-0.1.0-field.zip"
        # official: no install modules, scan clean, flavour file says so
        for m in zipper.INSTALL_MODULES:
            assert m not in official, m
            assert m in field, m
        assert zipper.scan_entries(official) == []
        assert b'FLAVOUR = "official"' in official[PKG + "/flavour.py"]
        assert b'FLAVOUR = "field"' in field[PKG + "/flavour.py"]
        # the field zip is the official one plus exactly the install modules
        assert set(field) - set(official) == set(zipper.INSTALL_MODULES)
        # the field build would NOT pass the scan (that is the point of the scan)
        assert zipper.scan_entries(field)


def test_scan_catches_each_forbidden_thing():
    rules = {
        "a.py": (b"import subprocess\nsubprocess.run(['python','-m','pip','install','x'])\n", "pip"),
        "b.py": (b"args = ['--target', d]\n", "--target"),
        "c.py": (b"url = 'git+https://x/y.git'\n", "git+"),
        "d.py": (b"import urllib.request\n", "network download"),
        "e.py": (b"import requests\n", "network download"),
        "f.py": (b"from qgis.core import QgsFileDownloader\n", "network download"),
        "g.py": (b"class InstallTask: pass\n", "installer code"),
        "h.txt": (b"see x-1-py3-none-any.whl\n", "wheel"),
        "i.py": (b"from .deps_install import install\n", "install module name"),
        "x.whl": (b"zip", "binary file name"),
        "x.pyd": (b"zip", "binary file name"),
        "x.dll": (b"zip", "binary file name"),
        "x.so": (b"zip", "binary file name"),
        "x.exe": (b"zip", "binary file name"),
        "blob.dat": (b"MZ\x90\x00", "binary content"),
        "blob2.dat": (b"\x7fELF....", "binary content"),
        PKG + "/core/deps_install.py": (b"x = 1\n", "install module present"),
    }
    for name, (data, rule) in rules.items():
        got = [f[2] for f in zipper.scan_entries({name: data})]
        assert rule in got, (name, rule, got)
    assert zipper.scan_entries({"ok.py": b"import urllib.parse\nx = 'pipeline'\n"}) == []


def test_bundle_lifts_only_data_download_and_pip_wording():
    lib = zipper.BUNDLE + "/fairsample/strata/fetch.py"
    assert zipper.scan_entries({lib: b"import urllib.request\n"
                                     b"msg = 'pip install -e .[cli]'\n"}) == []
    # the same lines outside ext/ are still flagged
    assert zipper.scan_entries({PKG + "/core/x.py": b"import urllib.request\n"})
    # a real pip call, a wheel, git+ or a binary is refused in ext/ too
    for data, rule in ((b"subprocess.run(['python', '-m', 'pip', 'install', 'x'])\n",
                        "pip call"),
                       (b"import ensurepip\n", "pip call"),
                       (b"u = 'git+https://x/y.git'\n", "git+"),
                       (b"see x-1-py3-none-any.whl\n", "wheel")):
        got = [f[2] for f in zipper.scan_entries({lib: data})]
        assert rule in got, (data, got)
    assert zipper.scan_entries({zipper.BUNDLE + "/x.pyd": b"MZ"})


def test_allow_list_is_narrow():
    path = PKG + "/core/health.py"
    ok = b'x = "development install (pip -e); the pin is not checked"\n'
    assert zipper.scan_entries({path: ok}) == []
    # same line in another file, or another pip line in the same file, is still flagged
    assert zipper.scan_entries({PKG + "/core/other.py": ok})
    assert zipper.scan_entries({path: b'run("pip install x")\n'})
    assert zipper.scan_entries({path: ok}, allow=()), "allow=() must disable the list"
    for entry in zipper.ALLOW:  # every entry has a path, a rule, a substring and a reason
        assert len(entry) == 4 and all(entry), entry
    assert len(zipper.ALLOW) <= 8


def test_official_build_fails_on_forbidden_content():
    real = zipper.collect

    def tainted(flavour, files):
        entries = real(flavour, files)
        entries[PKG + "/core/sneaky.py"] = b"import subprocess\nsubprocess.run(['pip', 'install', 'x'])\n"
        return entries

    zipper.collect = tainted
    try:
        with tempfile.TemporaryDirectory() as tmp:
            assert zipper.main(["--flavour", "official", "--out", tmp, "--allow-dirty"]) == 1
            assert not [n for n in os.listdir(tmp) if n.endswith(".zip")], "no zip may be written"
            assert zipper.main(["--flavour", "field", "--out", tmp, "--allow-dirty"]) == 0
    finally:
        zipper.collect = real


CHILD = r'''
import importlib, os, pkgutil, sys
root = sys.argv[1]
sys.path.insert(0, root)
import fairsample_qgis
from fairsample_qgis import flavour
from fairsample_qgis.core import deps, health, install_help
assert flavour.FLAVOUR == "official", flavour.FLAVOUR
assert not deps.install_available()
for name in ("deps_install",):
    try:
        importlib.import_module("fairsample_qgis.core." + name)
    except ImportError:
        pass
    else:
        raise SystemExit("deps_install importable in the official tree")
# every Qt-free module imports cleanly without the installer
import fairsample_qgis.core as core
n = 0
for m in pkgutil.iter_modules(core.__path__):
    importlib.import_module("fairsample_qgis.core." + m.name)
    n += 1
# GUI modules need QGIS: import them only where it exists
gui = 0
try:
    import qgis.core  # noqa: F401
except ImportError:
    pass
else:
    import fairsample_qgis.gui as g
    for sub in ("pages", "dialogs"):
        pk = importlib.import_module("fairsample_qgis.gui." + sub)
        for m in pkgutil.iter_modules(pk.__path__):
            importlib.import_module("fairsample_qgis.gui.%s.%s" % (sub, m.name))
            gui += 1
# health without an installer: Reinstall / Install from file become instructions
lines = [health.Line("Pkg", health.FAIL, "gone", health.REINSTALL),
         health.Line("Folder", health.FAIL, "ro", health.FROM_FILE)]
assert health.repair_actions(lines) == [health.HOWTO], health.repair_actions(lines)
text = health.format_report(lines)
assert "Reinstall" not in text and "official build" in text, text
msg = install_help.instructions(["rasterio"], "F")
assert "rasterio" in msg and "user guide" in msg and "offline pack" in msg
assert "pip" not in msg.lower() and install_help.NOT_PUBLISHED in msg
print("child ok: %d core modules, %d gui modules" % (n, gui))
'''


def test_official_tree_imports_without_install_modules():
    with tempfile.TemporaryDirectory() as tmp:
        zpath, _ = build(tmp, "official")
        ex = os.path.join(tmp, "x")
        with zipfile.ZipFile(zpath) as z:
            z.extractall(ex)
        r = subprocess.run([sys.executable, "-I", "-c", CHILD, ex],
                           capture_output=True, text=True)
        assert r.returncode == 0, r.stdout + r.stderr
        assert "child ok" in r.stdout


def test_field_tree_has_installer():
    from importlib import import_module
    sys.path.insert(0, os.path.join(HERE, "..", ".."))
    deps = import_module("fairsample_qgis.core.deps")
    assert deps.install_available()


def test_plugins_xml():
    with tempfile.TemporaryDirectory() as tmp:
        zpath, _ = build(tmp, "field")
        # required argument: no default URL
        try:
            xmler.main(["--zip", zpath])
        except SystemExit as e:
            assert e.code == 2
        else:
            raise AssertionError("--base-url must be required")
        assert xmler.main(["--zip", zpath, "--base-url", "ftp://x"]) == 1
        out = os.path.join(tmp, "plugins.xml")
        assert xmler.main(["--zip", zpath, "--base-url", "https://host.test/repo/",
                           "--out", out]) == 0
        root = ET.parse(out).getroot()  # well-formed
        assert root.tag == "plugins"
        p = root.find("pyqgis_plugin")
        assert p.get("name") == "FairSample" and p.get("version") == "0.1.0"
        for tag in ("description", "about", "version", "qgis_minimum_version", "author_name",
                    "file_name", "download_url", "uploaded_by", "create_date", "update_date",
                    "tracker", "repository", "tags", "experimental", "deprecated"):
            assert (p.findtext(tag) or "").strip(), tag
        assert p.findtext("download_url") == \
            "https://host.test/repo/fairsample_qgis-0.1.0-field.zip"
        assert p.findtext("file_name") == "fairsample_qgis-0.1.0-field.zip"
        # an official zip is refused
        opath, _ = build(tmp, "official")
        assert xmler.main(["--zip", opath, "--base-url", "https://h.test/"]) == 1


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print("ok", name)
    print("ALL OK")
