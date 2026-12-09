# SPDX-License-Identifier: GPL-2.0-or-later
"""core/deps without QGIS: python tests/core/test_deps.py (or pytest)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import deps  # noqa: E402
from fairsample_qgis.core import deps_install as di  # noqa: E402


def S(module, found):
    return deps.DepStatus(module, deps.REQUIRED_MODULES[module], found)


def test_check_reports_every_module():
    rows = deps.check()
    assert [r.module for r in rows] == list(deps.REQUIRED_MODULES)
    assert next(r for r in rows if r.module == "numpy").found


def test_plan_installs_only_rasterio_and_library():
    rows = [S(m, m not in ("rasterio", "fairsample")) for m in deps.REQUIRED_MODULES]
    plan = di.install_plan(rows)
    assert plan[:len(di.RASTERIO_PACKAGES)] == di.RASTERIO_PACKAGES
    assert plan[-1] == di.FAIRSAMPLE_URL and "fairsample" in plan[-1]


def test_plan_refuses_packages_qgis_should_ship():
    rows = [S(m, m != "geopandas") for m in deps.REQUIRED_MODULES]
    try:
        di.install_plan(rows)
    except RuntimeError as e:
        assert "geopandas" in str(e)
    else:
        raise AssertionError("expected RuntimeError")


def test_add_to_path_appends(tmp_path=None):
    import tempfile
    d = tempfile.mkdtemp()
    deps.add_to_path(d)
    assert sys.path[-1] == os.path.abspath(d)
    sys.path.remove(os.path.abspath(d))


def test_deps_dir_and_python():
    assert deps.deps_dir("P").replace("\\", "/") == "P/python/fairsample_deps"
    assert os.path.isfile(deps.python_executable())


def test_no_qt_or_qgis_in_core():
    core = os.path.join(os.path.dirname(__file__), "..", "..", "fairsample_qgis", "core")
    for name in os.listdir(core):
        if name.endswith(".py"):
            src = open(os.path.join(core, name), encoding="utf-8").read()
            assert "PyQt" not in src and "import qgis" not in src and "from qgis" not in src, name


def test_pip_env_puts_git_on_path():
    env = di._pip_env(["git+https://example/x.git@abc"], log=lambda s: None)
    assert os.path.dirname(di.find_git()) in env["PATH"].split(os.pathsep)




# -- offline pack (fake wheels, fake pip runner: nothing is installed)

import json  # noqa: E402
import tempfile  # noqa: E402
import zipfile  # noqa: E402

PY, PLAT = 12, "win_amd64"


def _wheel_names(ext_tag="cp312-cp312-win_amd64", skip=()):
    names = []
    for n in sorted(di.required_dists()):
        if n in skip:
            continue
        tag = "py3-none-any" if n in ("fairsample", "affine", "attrs", "click",
                                      "click_plugins", "cligj", "pyparsing",
                                      "certifi") else ext_tag
        names.append(f"{n}-1.0-{tag}.whl")
    return names


def _manifest(commit=None):
    from fairsample_qgis.core.version import FAIRSAMPLE_REQUIRED
    return json.dumps({"plugin_version": "0.1.0",
                       "fairsample_commit": commit or FAIRSAMPLE_REQUIRED})


def _make_zip(path, names, extra=(), manifest="ok"):
    with zipfile.ZipFile(path, "w") as zf:
        for n in list(names) + list(extra):
            zf.writestr(n, b"fake")
        if manifest:
            zf.writestr("pack.json", _manifest(None if manifest == "ok" else manifest))


class Runner:
    def __init__(self, code=0):
        self.cmd, self.code, self.seen = None, code, None

    def __call__(self, cmd, env, log):
        self.cmd = cmd
        folder = cmd[cmd.index("--find-links") + 1]
        self.seen = sorted(os.listdir(folder))
        return self.code


def _install(pack, runner=None, **kw):
    target = tempfile.mkdtemp()
    r = runner or Runner()
    code = di.install_from_pack(target, pack, log=lambda s: None, python="py",
                                  runner=r, py_minor=PY, platform=PLAT, **kw)
    return code, r


def test_pack_zip_installs_offline():
    d = tempfile.mkdtemp()
    z = os.path.join(d, "pack.zip")
    _make_zip(z, _wheel_names(), extra=["readme.txt", "sub/extra-1-py3-none-any.whl"])
    code, r = _install(z)
    assert code == 0
    for flag in ("--no-index", "--no-deps", "--target", "--find-links"):
        assert flag in r.cmd
    assert "rasterio" in r.cmd and "fairsample" in r.cmd
    assert "readme.txt" not in r.seen and len(r.seen) == len(_wheel_names()) + 2
    assert not os.path.exists(r.cmd[r.cmd.index("--find-links") + 1])  # temp removed


def test_pack_folder_is_used_in_place():
    d = tempfile.mkdtemp()
    for n in _wheel_names():
        open(os.path.join(d, n), "wb").close()
    open(os.path.join(d, "pack.json"), "w").write(_manifest())
    code, r = _install(d)
    assert code == 0 and r.cmd[r.cmd.index("--find-links") + 1] == os.path.abspath(d)
    assert os.path.isdir(d)


def _fails(pack, text, **kw):
    try:
        _install(pack, **kw)
    except di.PackError as e:
        assert text in str(e), str(e)
        return
    raise AssertionError("expected PackError")


def test_pack_missing_wheel_named():
    d = tempfile.mkdtemp()
    z = os.path.join(d, "p.zip")
    _make_zip(z, _wheel_names(skip=("fairsample", "cligj")))
    _fails(z, "missing: cligj, fairsample")


def test_pack_wrong_python_tag_explained():
    d = tempfile.mkdtemp()
    z = os.path.join(d, "p.zip")
    _make_zip(z, _wheel_names(ext_tag="cp311-cp311-win_amd64"))
    _fails(z, "Python 3.12")
    z2 = os.path.join(d, "q.zip")
    _make_zip(z2, _wheel_names(ext_tag="cp312-cp312-manylinux_2_17_x86_64"))
    _fails(z2, "another Python or system")


def test_pack_not_a_zip_or_not_found_or_empty():
    d = tempfile.mkdtemp()
    bad = os.path.join(d, "bad.zip")
    open(bad, "wb").write(b"nope")
    _fails(bad, "not a valid .zip")
    _fails(os.path.join(d, "none.zip"), "was not found")
    _fails(tempfile.mkdtemp(), "No wheel")


def test_pack_zip_path_traversal_refused():
    d = tempfile.mkdtemp()
    z = os.path.join(d, "evil.zip")
    _make_zip(z, _wheel_names(), extra=["../evil-1-py3-none-any.whl"])
    _fails(z, "unsafe path")
    assert not os.path.exists(os.path.join(os.path.dirname(d), "evil-1-py3-none-any.whl"))


def test_pack_pip_failure_code_returned():
    d = tempfile.mkdtemp()
    for n in _wheel_names():
        open(os.path.join(d, n), "wb").close()
    open(os.path.join(d, "pack.json"), "w").write(_manifest())
    code, _ = _install(d, runner=Runner(code=1))
    assert code == 1


def test_pack_without_manifest_refused():
    d = tempfile.mkdtemp()
    z = os.path.join(d, "p.zip")
    _make_zip(z, _wheel_names(), manifest=None)
    _fails(z, "not made for this plugin version")


def test_pack_wrong_commit_refused_with_both_versions():
    from fairsample_qgis.core.version import FAIRSAMPLE_REQUIRED
    d = tempfile.mkdtemp()
    z = os.path.join(d, "p.zip")
    _make_zip(z, _wheel_names(), manifest="abcdef0" + "0" * 33)
    _fails(z, "carries fairsample abcdef0")
    _fails(z, "needs " + FAIRSAMPLE_REQUIRED[:7])


def test_pack_right_commit_writes_pin_marker():
    from fairsample_qgis.core.version import FAIRSAMPLE_REQUIRED
    d = tempfile.mkdtemp()
    z = os.path.join(d, "p.zip")
    _make_zip(z, _wheel_names())
    target = tempfile.mkdtemp()
    code = di.install_from_pack(target, z, log=lambda s: None, python="py",
                                  runner=Runner(), py_minor=PY, platform=PLAT)
    assert code == 0
    with open(os.path.join(target, "fairsample_pin.json"), encoding="utf-8") as f:
        assert json.load(f) == {"commit": FAIRSAMPLE_REQUIRED, "source": "offline pack"}
    t2 = tempfile.mkdtemp()  # a failed pip run leaves no marker
    di.install_from_pack(t2, z, log=lambda s: None, python="py", runner=Runner(1),
                           py_minor=PY, platform=PLAT)
    assert not os.path.exists(os.path.join(t2, "fairsample_pin.json"))


def test_wheel_fits_abi3_and_any():
    assert di.wheel_fits("a-1-cp39-abi3-win_amd64.whl", 12, PLAT)
    assert di.wheel_fits("a-1-py3-none-any.whl", 12, PLAT)
    assert not di.wheel_fits("a-1-cp313-cp313-win_amd64.whl", 12, PLAT)
    assert not di.wheel_fits("a-1-cp312-cp312-win32.whl", 12, PLAT)


def test_pip_runs_through_the_launcher_not_dash_m():
    cmd = di.pip_command("py.exe", "install", "--target", "T", "x")
    assert cmd[:2] == ["py.exe", "-c"] and cmd[2] == di.PIP_LAUNCHER
    assert cmd[3:] == ["install", "--target", "T", "x"]
    import subprocess
    r = subprocess.run(di.pip_command(sys.executable, "--version"),
                       capture_output=True, text=True)
    assert r.returncode == 0 and r.stdout.startswith("pip "), r.stderr


def test_launcher_turns_owner_only_mkdir_into_default_mode():
    seen = []
    ns = {}
    head = di.PIP_LAUNCHER.split("sys.argv")[0]
    import os as real_os
    fake = type(real_os)("os")
    fake.mkdir = lambda path, mode=0o777, *a, **k: seen.append(mode)
    exec(head.replace("import os, runpy, sys", "import runpy, sys"),
         {"os": fake, **ns})
    fake.mkdir("a", 0o700)
    fake.mkdir("b", 0o755)
    fake.mkdir("c")
    assert seen == [0o777, 0o755, 0o777]


def test_reinstall_takes_only_what_the_check_flags():
    from fairsample_qgis.core import health as h
    ok = h.Line("Package rasterio", h.OK, "1.5.2")
    pin = h.Line("Library version (fairsample)", h.FAIL, "installed 29a2d92",
                 h.REINSTALL)
    ras = h.Line("Package rasterio", h.FAIL, "not installed", h.REINSTALL)
    proj = h.Line("Map projection data (PROJ_LIB)", h.WARN, "x")
    # a wrong pin reinstalls the library only, never rasterio (DLLs in use)
    assert di.repair_plan([ok, pin, proj]) == [di.FAIRSAMPLE_URL]
    assert di.repair_plan([ras, proj]) == di.RASTERIO_PACKAGES
    assert di.repair_plan([ras, pin]) == (di.RASTERIO_PACKAGES
                                          + [di.FAIRSAMPLE_URL])
    assert di.repair_plan([]) == di.full_plan()


def test_unreadable_folders_are_named_with_the_fix():
    def lister(p):
        if p.endswith("fairsample"):
            raise PermissionError(13, "Access is denied")
        return ["fairsample", "rasterio", "x.txt"] if p == "T" else []
    isdir = os.path.isdir
    os.path.isdir = lambda p: not p.endswith(".txt")
    try:
        assert di.unreadable("T", lister) == ["fairsample"]
        lines = []
        assert di._check_readable("T", lines.append, lister) == 1
        assert "fairsample" in lines[0] and "icacls" in lines[0]
        assert di._check_readable("T", lines.append,
                                  lambda p: [] if p != "T" else []) == 0
    finally:
        os.path.isdir = isdir


def _fake_bundle():
    import tempfile
    d = tempfile.mkdtemp()
    os.makedirs(os.path.join(d, "fairsample"))
    open(os.path.join(d, "fairsample", "__init__.py"), "w").close()
    return d


def test_bundle_goes_first_and_is_recognised():
    import tempfile
    assert not deps.bundled(tempfile.mkdtemp())
    d = _fake_bundle()
    assert deps.bundled(d)
    deps.add_bundle(d)
    try:
        assert sys.path[0] == os.path.abspath(d)
        assert deps.from_bundle(os.path.join(d, "fairsample", "__init__.py"), d)
        assert not deps.from_bundle(os.path.join(d + "x", "fairsample", "__init__.py"), d)
        assert not deps.from_bundle("", d)
    finally:
        sys.path.remove(os.path.abspath(d))


def test_bundled_build_never_installs_the_library():
    assert set(di.installable(is_bundled=False)) == {"rasterio", "fairsample"}
    assert set(di.installable(is_bundled=True)) == {"rasterio"}
    real = di.bundled
    di.bundled = lambda: True
    try:
        assert di.FAIRSAMPLE_URL not in di.full_plan()
        rows = [S(m, m != "rasterio") for m in deps.REQUIRED_MODULES]
        assert di.FAIRSAMPLE_URL not in di.install_plan(rows)
    finally:
        di.bundled = real


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v()
            print("ok", k)
    print("ALL OK")
