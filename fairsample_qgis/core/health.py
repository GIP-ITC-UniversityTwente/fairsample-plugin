# SPDX-License-Identifier: GPL-2.0-or-later
"""Installation health check. No Qt, no qgis.

``run_health`` returns plain-language ``Line`` objects. Every probe is isolated:
an exception in one becomes a failed line and the others still run. Anything
that loads native DLLs (rasterio, pyproj, geopandas next to QGIS's GDAL/PROJ)
runs in a subprocess, so a DLL clash cannot take QGIS down.
Reports are redacted: the home folder becomes ``~``.
"""
import json
import os
import platform
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from importlib import metadata

from . import deps
from ..flavour import FLAVOUR
from .version import FAIRSAMPLE_REQUIRED, PLUGIN_VERSION

OK, WARN, FAIL = "ok", "warn", "fail"
REINSTALL = "Reinstall"
FROM_FILE = "Install from file"
COPY_REPORT = "Copy report"
HOWTO = "See the install instructions"  # official build: replaces Reinstall / Install from file

PROBE_TIMEOUT_S = 90
TEST_EPSG = 32736

# Runs in a separate python. Loads QGIS's own GDAL first (as QGIS does), then the
# the packages. Each step is separate so one failure does not hide the others.
PROBE = r'''
import json, sys
sys.path.append(sys.argv[1])
if len(sys.argv) > 2 and sys.argv[2]:
    sys.path.insert(0, sys.argv[2])
res = {}
def step(name, fn):
    try:
        res[name] = {"ok": True, "value": str(fn())}
    except BaseException as e:
        res[name] = {"ok": False, "value": type(e).__name__ + ": " + str(e)[:300]}
def imp(mod):
    def f():
        m = __import__(mod)
        return getattr(m, "__version__", "")
    return f
step("gdal_qgis", lambda: __import__("osgeo.gdal", fromlist=["x"]).VersionInfo("RELEASE_NAME"))
for mod in MODULES:
    step("import:" + mod, imp(mod))
step("rasterio_gdal", lambda: __import__("rasterio").__gdal_version__)
step("pyproj_proj", lambda: __import__("pyproj").proj_version_str)
step("epsg_pyproj", lambda: __import__("pyproj").CRS.from_epsg(EPSG).name)
step("epsg_rasterio",
     lambda: __import__("rasterio.crs", fromlist=["x"]).CRS.from_epsg(EPSG).to_string())
print(json.dumps(res))
'''


@dataclass
class Line:
    label: str
    status: str            # OK / WARN / FAIL
    detail: str = ""
    repair: str = ""       # "", REINSTALL, FROM_FILE or COPY_REPORT

    @property
    def text(self):
        mark = {OK: "OK  ", WARN: "WARN", FAIL: "FAIL"}[self.status]
        out = f"[{mark}] {self.label}"
        if self.detail:
            out += f": {self.detail}"
        if self.repair and self.status != OK:
            out += f"  -> {_shown(self.repair)}"
        return out


def redact(text, home=None):
    """Replace the user's home folder (either slash style) with ``~``."""
    home = home or os.path.expanduser("~")
    if not home or home in ("~", os.sep):
        return text
    for variant in {home, home.replace("\\", "/"), home.replace("/", "\\")}:
        text = _replace_ci(text, variant, "~")
    return text


def _replace_ci(text, old, new):
    low, lo = text.lower(), old.lower()
    out, i = [], 0
    while True:
        j = low.find(lo, i)
        if j < 0:
            out.append(text[i:])
            return "".join(out)
        out.append(text[i:j])
        out.append(new)
        i = j + len(old)


def format_report(lines, home=None, header=True):
    body = [ln.text for ln in lines]
    if header:
        body.insert(0, f"FairSample plugin {PLUGIN_VERSION} ({FLAVOUR} build) - installation report")
    return redact("\n".join(body), home)


def failed(lines):
    return [ln for ln in lines if ln.status == FAIL]


def repair_actions(lines):
    """Distinct repair actions needed, in a stable order."""
    need = {_shown(ln.repair) for ln in lines if ln.repair and ln.status != OK}
    return [a for a in (REINSTALL, FROM_FILE, HOWTO, COPY_REPORT) if a in need]


def _shown(repair):
    """Official build: no installer, so Reinstall / Install from file become instructions."""
    if repair in (REINSTALL, FROM_FILE) and not deps.install_available():
        return HOWTO
    return repair


def _guard(label, fn, repair=COPY_REPORT):
    """Run one probe; an exception becomes a failed line, never propagates."""
    try:
        out = fn()
    except Exception as e:  # noqa: BLE001 (isolation is the point)
        return [Line(label, FAIL, f"this check crashed ({type(e).__name__}: {e})", repair)]
    return out if isinstance(out, list) else [out]


# --- probes -----------------------------------------------------------------

def probe_versions(qgis_version=""):
    py = f"{platform.python_version()} ({platform.architecture()[0]}, {platform.system()})"
    return [Line("Plugin", OK, f"{PLUGIN_VERSION}, {FLAVOUR} build"),
            Line("Python", OK, py),
            Line("QGIS", OK if qgis_version else WARN, qgis_version or "version not given")]


def _dist_version(pip_name):
    try:
        return metadata.version(pip_name)
    except metadata.PackageNotFoundError:
        return ""


def probe_dependencies(import_results=None):
    """One line per required package: found, version, and (if probed) imports."""
    lines = []
    for status in deps.check():
        label = f"Package {status.pip_name}"
        in_bundle = deps.from_bundle(status.location)
        repair = (REINSTALL if status.module in deps.INSTALLABLE_MODULES and not in_bundle
                  else COPY_REPORT)
        if not status.found:
            lines.append(Line(label, FAIL, "not installed", repair))
            continue
        imp = (import_results or {}).get("import:" + status.module)
        if imp is not None and not imp["ok"]:
            lines.append(Line(label, FAIL, f"found but cannot be loaded ({imp['value']})",
                              repair))
        else:
            ver = _dist_version(status.pip_name) or (imp or {}).get("value") or "version unknown"
            lines.append(Line(label, OK, ver + (BUNDLED_NOTE if in_bundle else "")))
    return lines


def _marker_commit(dist):
    """Pin recorded by an offline-pack install (fairsample_pin.json beside the package)."""
    try:
        path = os.path.join(str(dist.locate_file("")), deps.PIN_MARKER)
        with open(path, encoding="utf-8") as f:
            commit = str(json.load(f).get("commit", ""))
    except (OSError, ValueError, AttributeError):
        return "unknown", ""
    return ("git", commit) if commit else ("unknown", "")


def installed_commit(dist_name="fairsample"):
    """(kind, commit): kind is 'git', 'editable', 'none' or 'unknown'."""
    try:
        dist = metadata.distribution(dist_name)
    except metadata.PackageNotFoundError:
        return "none", ""
    raw = dist.read_text("direct_url.json")
    if not raw:
        return _marker_commit(dist)
    info = json.loads(raw)
    if info.get("dir_info", {}).get("editable"):
        return "editable", ""
    commit = info.get("vcs_info", {}).get("commit_id", "")
    if commit:
        return "git", commit
    url = info.get("url", "")
    if url:
        tail = url.rsplit("/", 1)[-1]
        return "git", (tail[:-4] if tail.endswith(".zip") else tail)
    return "unknown", ""


BUNDLED_NOTE = ", included in the plugin"


def _fairsample_origin():
    for status in deps.check():
        if status.module == "fairsample":
            return status.location
    return ""


def probe_pin(reader=installed_commit, importable=None, origin=None):
    label = "Library version (fairsample)"
    kind, commit = reader()
    in_bundle = deps.from_bundle(_fairsample_origin() if origin is None else origin)
    if kind == "none" and importable is None:
        importable = any(s.module == "fairsample" and s.found for s in deps.check())
    if kind == "none" and importable:
        return Line(label, WARN, "found, but not installed with pip (a source folder?); "
                    "the pin is not checked")
    pin = FAIRSAMPLE_REQUIRED[:7]
    if kind == "none":
        return Line(label, FAIL, f"not installed; the plugin needs {pin}", REINSTALL)
    if kind == "editable":
        return Line(label, WARN, "development install (pip -e); the pin is not checked")
    if kind == "unknown":
        return Line(label, WARN, "cannot tell which version is installed; "
                    f"the plugin needs {pin}", REINSTALL)
    if len(commit) >= 7 and FAIRSAMPLE_REQUIRED.lower().startswith(commit.lower()):
        return Line(label, OK, f"matches the plugin's pin ({pin})"
                    + (BUNDLED_NOTE if in_bundle else ""))
    if in_bundle:  # a broken build: Reinstall cannot replace the bundled copy
        return Line(label, FAIL, f"the copy included in the plugin is {commit[:7]}, "
                    f"the plugin needs {pin}; install the plugin zip again", COPY_REPORT)
    return Line(label, FAIL, f"installed {commit[:7]}, the plugin needs {pin}", REINSTALL)


def run_probe(deps_folder, python=None, runner=subprocess.run, bundle=None):
    """Run the DLL-risky probe in a subprocess, with the same path order as the
    plugin (bundled library first, deps folder last). Returns (results dict,
    problem text)."""
    if bundle is None:
        bundle = deps.bundle_dir() if deps.bundled() else ""
    code = PROBE.replace("MODULES", repr(list(deps.REQUIRED_MODULES))).replace(
        "EPSG", str(TEST_EPSG))
    try:
        exe = python or deps.python_executable()
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        proc = runner([exe, "-c", code, deps_folder, bundle], capture_output=True, text=True,
                      timeout=PROBE_TIMEOUT_S, creationflags=flags)
    except subprocess.TimeoutExpired:
        return None, f"the test took longer than {PROBE_TIMEOUT_S} seconds"
    except Exception as e:  # noqa: BLE001
        return None, f"could not start the test ({type(e).__name__}: {e})"
    for raw in reversed((proc.stdout or "").splitlines()):
        if raw.startswith("{"):
            try:
                return json.loads(raw), ""
            except ValueError:
                break
    tail = (proc.stderr or "").strip().splitlines()[-1:] or [""]
    return None, f"the test process stopped (exit code {proc.returncode}) {tail[0][:200]}".strip()


def _foreign(path, own_roots):
    """True if an env path is not under any of QGIS's own folders."""
    if not path:
        return False
    norm = os.path.normcase(os.path.normpath(path))
    return not any(norm.startswith(os.path.normcase(os.path.normpath(r)))
                   for r in own_roots if r)


def probe_proj_env(env=None, own_roots=None):
    """A PROJ_LIB / PROJ_DATA from another program (e.g. PostGIS)."""
    env = os.environ if env is None else env
    roots = own_roots if own_roots is not None else [
        sys.prefix, sys.base_prefix, env.get("QGIS_PREFIX_PATH", ""),
        os.path.dirname(os.path.dirname(os.path.abspath(sys.prefix)))]
    lib, data = env.get("PROJ_LIB", ""), env.get("PROJ_DATA", "")
    lib_bad, data_bad = _foreign(lib, roots), _foreign(data, roots)
    fix = " Remove it from the Windows environment variables, then restart QGIS."
    if data_bad:
        return Line("Map projection data (PROJ_DATA)", FAIL,
                    f"points to another program's folder ({data}); projection "
                    "lookups may fail." + fix, COPY_REPORT)
    if lib_bad and not data:
        return Line("Map projection data (PROJ_LIB)", FAIL,
                    f"points to another program's folder ({lib}); projection "
                    "lookups may fail." + fix, COPY_REPORT)
    if lib_bad:
        return Line("Map projection data (PROJ_LIB)", WARN,
                    f"set by another program ({lib}). QGIS's own PROJ_DATA wins, "
                    "so this should be harmless." + fix)
    return Line("Map projection data", OK,
                "no foreign PROJ_LIB / PROJ_DATA" + (f" (PROJ_DATA={data})" if data else ""))


def probe_dll_clash(results, problem=""):
    """Lines from the subprocess: QGIS GDAL vs rasterio GDAL, PROJ, EPSG lookups."""
    if results is None:
        return [Line("GDAL / PROJ clash test", FAIL, problem or "the test did not run",
                     REINSTALL)]
    lines = []
    g = results.get("gdal_qgis", {})
    if g.get("ok"):
        lines.append(Line("GDAL in QGIS", OK, g["value"]))
    else:
        lines.append(Line("GDAL in QGIS", WARN, "not available in the test process ("
                          + g.get("value", "no result") + ")"))
    r = results.get("rasterio_gdal", {})
    if r.get("ok"):
        lines.append(Line("GDAL inside rasterio", OK,
                          r["value"] + " (loaded after QGIS's GDAL without a clash)"))
    else:
        lines.append(Line("GDAL inside rasterio", FAIL,
                          "rasterio could not be loaded next to QGIS's GDAL ("
                          + r.get("value", "no result") + ")", REINSTALL))
    p = results.get("pyproj_proj", {})
    lines.append(Line("PROJ in pyproj", OK if p.get("ok") else FAIL, p.get("value", ""),
                      "" if p.get("ok") else COPY_REPORT))
    for key, label in (("epsg_pyproj", "EPSG lookup (pyproj)"),
                       ("epsg_rasterio", "EPSG lookup (rasterio)")):
        e = results.get(key, {})
        if e.get("ok"):
            lines.append(Line(label, OK, f"EPSG:{TEST_EPSG} found: " + e["value"]))
        else:
            why = e.get("value", "no result")
            hint = ("" if why.startswith("ModuleNotFoundError") else
                    " A foreign PROJ_LIB is the usual cause.")
            lines.append(Line(label, FAIL, f"EPSG:{TEST_EPSG} not found ({why})."
                              + hint, REINSTALL if hint == "" else COPY_REPORT))
    return lines


def probe_write_access(folder):
    """Can the plugin write to its deps folder (or create it)?"""
    label = "Write access to the install folder"
    probe_dir = folder
    while probe_dir and not os.path.exists(probe_dir):
        parent = os.path.dirname(probe_dir)
        if parent == probe_dir:
            break
        probe_dir = parent
    if not os.path.isdir(probe_dir):
        return Line(label, FAIL, f"{probe_dir} is a file, not a folder",
                    FROM_FILE)
    try:
        with tempfile.NamedTemporaryFile(dir=probe_dir, prefix=".fs_write_test_"):
            pass
    except OSError as e:
        return Line(label, FAIL, f"cannot write to {probe_dir} ({e.strerror or e}). "
                    "Ask your IT team, or install from the offline pack file.", FROM_FILE)
    note = "" if probe_dir == folder else " (folder will be created on install)"
    return Line(label, OK, folder + note)


# --- the whole check --------------------------------------------------------

def run_health(deps_folder, qgis_version="", python=None, runner=subprocess.run,
               pin_reader=installed_commit, env=None):
    """All probes, each isolated. Returns list[Line]."""
    lines = _guard("Versions", lambda: probe_versions(qgis_version))
    results, problem = None, ""
    try:
        results, problem = run_probe(deps_folder, python, runner)
    except Exception as e:  # noqa: BLE001
        problem = f"{type(e).__name__}: {e}"
    lines += _guard("Packages", lambda: probe_dependencies(results))
    lines += _guard("Library version (fairsample)", lambda: probe_pin(pin_reader))
    lines += _guard("GDAL / PROJ clash test", lambda: probe_dll_clash(results, problem))
    lines += _guard("Map projection data", lambda: probe_proj_env(env))
    lines += _guard("Write access to the install folder",
                    lambda: probe_write_access(deps_folder), FROM_FILE)
    return lines
