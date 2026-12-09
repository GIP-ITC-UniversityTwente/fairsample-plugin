# SPDX-License-Identifier: GPL-2.0-or-later
"""core/health without QGIS: python tests/core/test_health.py (or pytest)."""
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import health as h  # noqa: E402
from fairsample_qgis.core.version import FAIRSAMPLE_REQUIRED  # noqa: E402

GOOD = {
    "gdal_qgis": {"ok": True, "value": "GDAL 3.12.2"},
    "rasterio_gdal": {"ok": True, "value": "3.11.4"},
    "pyproj_proj": {"ok": True, "value": "9.8.0"},
    "epsg_pyproj": {"ok": True, "value": "WGS 84 / UTM zone 36S"},
    "epsg_rasterio": {"ok": True, "value": "EPSG:32736"},
}


class Proc:
    def __init__(self, out="", err="", code=0):
        self.stdout, self.stderr, self.returncode = out, err, code


def test_redact_home_both_slashes_and_case():
    home = r"C:\Users\Jane"
    text = r"c:\users\jane\AppData and C:/Users/Jane/x"
    assert h.redact(text, home) == r"~\AppData and ~/x"
    assert "Jane" not in h.redact(text, home)


def test_line_text_shows_repair_only_when_not_ok():
    assert "->" not in h.Line("a", h.OK, "fine", h.REINSTALL).text
    assert h.Line("a", h.FAIL, "bad", h.REINSTALL).text.endswith("-> Reinstall")


def test_pin_match_mismatch_missing_editable():
    pin = FAIRSAMPLE_REQUIRED
    assert h.probe_pin(lambda: ("git", pin)).status == h.OK
    assert h.probe_pin(lambda: ("git", pin[:7])).status == h.OK
    bad = h.probe_pin(lambda: ("git", "0" * 40))
    assert bad.status == h.FAIL and bad.repair == h.REINSTALL
    assert h.probe_pin(lambda: ("none", ""), importable=False).repair == h.REINSTALL
    assert h.probe_pin(lambda: ("none", ""), importable=True).status == h.WARN
    assert h.probe_pin(lambda: ("editable", "")).status == h.WARN


def test_pin_marker_read_when_direct_url_absent():
    d = tempfile.mkdtemp()
    info = os.path.join(d, "fairsample-0.1.0.dist-info")
    os.makedirs(info)
    with open(os.path.join(info, "METADATA"), "w") as f:
        f.write("Metadata-Version: 2.1\nName: fairsample\nVersion: 0.1.0\n")
    marker = os.path.join(d, "fairsample_pin.json")

    def read():
        sys.path.insert(0, d)
        try:
            return h.installed_commit()
        finally:
            sys.path.remove(d)
    assert read() == ("unknown", "")  # no marker yet
    with open(marker, "w") as f:
        json.dump({"commit": FAIRSAMPLE_REQUIRED, "source": "offline pack"}, f)
    assert h.probe_pin(read).status == h.OK
    with open(marker, "w") as f:
        json.dump({"commit": "0" * 40, "source": "offline pack"}, f)
    bad = h.probe_pin(read)
    assert bad.status == h.FAIL and bad.repair == h.REINSTALL


def test_proj_env_foreign_and_own():
    own = [r"C:\QGIS"]
    ok = h.probe_proj_env({"PROJ_DATA": r"C:\QGIS\share\proj"}, own)
    assert ok.status == h.OK
    warn = h.probe_proj_env({"PROJ_LIB": r"C:\PostgreSQL\share",
                             "PROJ_DATA": r"C:\QGIS\share\proj"}, own)
    assert warn.status == h.WARN
    bad = h.probe_proj_env({"PROJ_LIB": r"C:\PostgreSQL\share"}, own)
    assert bad.status == h.FAIL and bad.repair == h.COPY_REPORT
    assert h.probe_proj_env({"PROJ_DATA": r"D:\other"}, own).status == h.FAIL
    assert h.probe_proj_env({}, own).status == h.OK


def test_clash_lines_good_and_bad():
    assert all(ln.status == h.OK for ln in h.probe_dll_clash(GOOD))
    bad = dict(GOOD, rasterio_gdal={"ok": False, "value": "ImportError: DLL load failed"},
               epsg_rasterio={"ok": False, "value": "CRSError"})
    lines = {ln.label: ln for ln in h.probe_dll_clash(bad)}
    assert lines["GDAL inside rasterio"].status == h.FAIL
    assert lines["GDAL inside rasterio"].repair == h.REINSTALL
    assert lines["EPSG lookup (rasterio)"].status == h.FAIL
    assert lines["EPSG lookup (pyproj)"].status == h.OK


def test_clash_without_results_is_one_failed_line():
    (line,) = h.probe_dll_clash(None, "the test took longer than 90 seconds")
    assert line.status == h.FAIL and "90 seconds" in line.detail


def test_run_probe_parses_last_json_line_and_handles_crash():
    out = "noise\n" + json.dumps(GOOD) + "\n"
    res, problem = h.run_probe("x", "py", lambda *a, **k: Proc(out))
    assert res == GOOD and problem == ""
    res, problem = h.run_probe("x", "py", lambda *a, **k: Proc("", "DLL load failed", 3221225781))
    assert res is None and "3221225781" in problem and "DLL" in problem

    def boom(*a, **k):
        raise subprocess.TimeoutExpired("py", 1)
    res, problem = h.run_probe("x", "py", boom)
    assert res is None and "longer than" in problem

    def nostart(*a, **k):
        raise FileNotFoundError("no python")
    assert h.run_probe("x", "py", nostart)[0] is None


def test_write_access_ok_and_missing_folder_and_denied():
    with tempfile.TemporaryDirectory() as d:
        assert h.probe_write_access(d).status == h.OK
        new = os.path.join(d, "a", "b")
        line = h.probe_write_access(new)
        assert line.status == h.OK and "will be created" in line.detail
        assert not os.path.exists(new)
        nowhere = os.path.join(d, "file.txt")
        open(nowhere, "w").close()
        bad = h.probe_write_access(os.path.join(nowhere, "sub"))
        assert bad.status == h.FAIL and bad.repair == h.FROM_FILE


def test_one_failing_probe_does_not_stop_the_others(monkeypatch=None):
    def broken(*a, **k):
        raise RuntimeError("boom")
    saved = h.probe_versions, h.probe_proj_env
    h.probe_versions = broken
    try:
        with tempfile.TemporaryDirectory() as d:
            lines = h.run_health(d, "4.0.0", python="py",
                                 runner=lambda *a, **k: Proc(json.dumps(GOOD)),
                                 pin_reader=lambda: ("git", FAIRSAMPLE_REQUIRED), env={})
    finally:
        h.probe_versions, h.probe_proj_env = saved
    labels = [ln.label for ln in lines]
    assert lines[0].status == h.FAIL and "boom" in lines[0].detail
    assert "Library version (fairsample)" in labels
    assert "Write access to the install folder" in labels
    assert "GDAL inside rasterio" in labels


def test_run_health_survives_runner_crash_and_real_python():
    with tempfile.TemporaryDirectory() as d:
        def boom(*a, **k):
            raise OSError("cannot spawn")
        lines = h.run_health(d, "", python="py", runner=boom, env={})
        assert any(ln.label == "GDAL / PROJ clash test" and ln.status == h.FAIL
                   for ln in lines)
        # real subprocess with this interpreter: environment-dependent, must not raise
        lines = h.run_health(d, "4.0.0", python=sys.executable, env={})
        assert all(isinstance(ln, h.Line) for ln in lines) and len(lines) > 8


def test_report_is_redacted_and_actions_listed():
    home = os.path.expanduser("~")
    lines = [h.Line("Folder", h.FAIL, os.path.join(home, "x"), h.FROM_FILE),
             h.Line("Pkg", h.FAIL, "gone", h.REINSTALL),
             h.Line("Fine", h.OK, "yes", h.COPY_REPORT)]
    rep = h.format_report(lines)
    assert home not in rep and "~" in rep and "installation report" in rep
    assert h.repair_actions(lines) == [h.REINSTALL, h.FROM_FILE]
    assert len(h.failed(lines)) == 2


def test_full_plan_has_rasterio_and_library():
    from fairsample_qgis.core import deps_install as di
    plan = di.full_plan()
    assert "rasterio" in plan and plan[-1] == di.FAIRSAMPLE_URL


def test_pin_says_when_the_library_is_bundled():
    pin = FAIRSAMPLE_REQUIRED
    inside = os.path.join(h.deps.bundle_dir(), "fairsample", "__init__.py")
    ok = h.probe_pin(lambda: ("git", pin), origin=inside)
    assert ok.status == h.OK and ok.detail.endswith(h.BUNDLED_NOTE)
    assert not h.probe_pin(lambda: ("git", pin), origin="/x/fairsample/__init__.py"
                           ).detail.endswith(h.BUNDLED_NOTE)
    bad = h.probe_pin(lambda: ("git", "0" * 40), origin=inside)
    assert bad.status == h.FAIL and bad.repair != h.REINSTALL


if __name__ == "__main__":
    n = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            n += 1
    print(f"test_health OK ({n})")
