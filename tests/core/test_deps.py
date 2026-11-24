# SPDX-License-Identifier: GPL-2.0-or-later
"""core/deps without QGIS: python tests/core/test_deps.py (or pytest)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import deps  # noqa: E402


def S(module, found):
    return deps.DepStatus(module, deps.REQUIRED_MODULES[module], found)


def test_check_reports_every_module():
    rows = deps.check()
    assert [r.module for r in rows] == list(deps.REQUIRED_MODULES)
    assert next(r for r in rows if r.module == "numpy").found


def test_plan_installs_only_rasterio_and_library():
    rows = [S(m, m not in ("rasterio", "fairsample")) for m in deps.REQUIRED_MODULES]
    plan = deps.install_plan(rows)
    assert plan[:len(deps.RASTERIO_PACKAGES)] == deps.RASTERIO_PACKAGES
    assert plan[-1] == deps.FAIRSAMPLE_URL and "fairsample" in plan[-1]


def test_plan_refuses_packages_qgis_should_ship():
    rows = [S(m, m != "geopandas") for m in deps.REQUIRED_MODULES]
    try:
        deps.install_plan(rows)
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
    env = deps._pip_env(["git+https://example/x.git@abc"], log=lambda s: None)
    assert os.path.dirname(deps.find_git()) in env["PATH"].split(os.pathsep)


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v()
            print("ok", k)
    print("ALL OK")
