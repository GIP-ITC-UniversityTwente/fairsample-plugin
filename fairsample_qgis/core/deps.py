# SPDX-License-Identifier: GPL-2.0-or-later
"""Dependency check and installer (ADR-03, ADR-18). No Qt, no qgis.

QGIS 4.0 ships numpy, scipy, pandas, PyYAML, matplotlib, shapely, pyproj and
geopandas (M0.2). Only rasterio (+ small pure-Python dependencies) and the
fairsample library itself are missing. They are installed with QGIS's own
python and ``pip install --no-deps --target <deps folder>``, so QGIS's copies
are never shadowed. The deps folder is *appended* to ``sys.path``: anything
QGIS ships takes precedence.
"""
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import sysconfig
import tempfile
import zipfile
from dataclasses import dataclass

from .version import FAIRSAMPLE_REQUIRED, FAIRSAMPLE_URL, PLUGIN_VERSION

DEPS_FOLDER_NAME = "fairsample_deps"
PACK_MANIFEST = "pack.json"
PIN_MARKER = "fairsample_pin.json"

# Importable module -> pip name, for everything the library needs at run time.
REQUIRED_MODULES = {
    "numpy": "numpy",
    "scipy": "scipy",
    "pandas": "pandas",
    "yaml": "pyyaml",
    "matplotlib": "matplotlib",
    "shapely": "shapely",
    "pyproj": "pyproj",
    "geopandas": "geopandas",
    "rasterio": "rasterio",
    "fairsample": "fairsample",
}

# What the plugin installs, all with --no-deps (M0.2 install plan).
RASTERIO_PACKAGES = ["rasterio", "affine", "attrs", "certifi", "click",
                     "click-plugins", "cligj", "pyparsing"]
INSTALLABLE = {"rasterio": RASTERIO_PACKAGES, "fairsample": [FAIRSAMPLE_URL]}


@dataclass
class DepStatus:
    module: str
    pip_name: str
    found: bool
    location: str = ""


def deps_dir(profile_dir):
    """``<profile>/python/fairsample_deps`` (profile from QgsApplication)."""
    return os.path.normpath(os.path.join(profile_dir, "python", DEPS_FOLDER_NAME))


def add_to_path(folder):
    """Append the deps folder to sys.path (after QGIS's own packages)."""
    folder = os.path.abspath(folder)
    if os.path.isdir(folder) and folder not in sys.path:
        sys.path.append(folder)
        importlib.invalidate_caches()


def check():
    """Return a DepStatus per required module. Uses find_spec: no imports."""
    out = []
    for module, pip_name in REQUIRED_MODULES.items():
        try:
            spec = importlib.util.find_spec(module)
        except (ImportError, ValueError):
            spec = None
        out.append(DepStatus(module, pip_name, spec is not None,
                             (spec.origin or "") if spec else ""))
    return out


def missing(statuses=None):
    return [s for s in (statuses if statuses is not None else check()) if not s.found]


def install_plan(statuses=None):
    """pip arguments for what is missing, or raise if it isn't ours to install.

    Packages QGIS should ship (geopandas, pyproj, ...) are not installed by the
    plugin: a missing one means an unusual QGIS build, and the user is told.
    """
    gone = [s.module for s in missing(statuses)]
    not_ours = [m for m in gone if m not in INSTALLABLE]
    if not_ours:
        raise RuntimeError(
            "These packages should come with QGIS but are missing: "
            + ", ".join(not_ours) + ". Install a full QGIS 4 build.")
    plan = []
    for module in gone:
        plan.extend(INSTALLABLE[module])
    return plan


def full_plan():
    """pip arguments to (re)install everything the plugin installs itself."""
    plan = []
    for packages in INSTALLABLE.values():
        plan.extend(packages)
    return plan


def python_executable():
    """The real python for pip. Inside QGIS, sys.executable is qgis-bin.exe."""
    candidates = [os.path.join(sys.prefix, "python.exe"),
                  os.path.join(sys.prefix, "python3.exe"),
                  os.path.join(sys.prefix, "bin", "python3"),
                  sys.executable]
    for c in candidates:
        name = os.path.basename(c).lower()
        if os.path.isfile(c) and name.startswith("python"):
            return c
    raise RuntimeError("Could not find QGIS's python executable next to "
                       + sys.prefix)


def find_git():
    """Path to git, or None. QGIS's launcher replaces PATH on Windows, so a
    git that works in a terminal is often not on QGIS's PATH: look in the
    usual install folders too. FAIRSAMPLE_GIT (path to git.exe) overrides."""
    override = os.environ.get("FAIRSAMPLE_GIT")
    if override and os.path.isfile(override):
        return override
    found = shutil.which("git")
    if found:
        return found
    roots = [os.environ.get(k) for k in ("ProgramFiles", "ProgramW6432",
                                         "ProgramFiles(x86)", "LOCALAPPDATA")]
    for root in filter(None, roots):
        for sub in (("Git", "cmd"), ("Git", "bin"), ("Programs", "Git", "cmd")):
            exe = os.path.join(root, *sub, "git.exe")
            if os.path.isfile(exe):
                return exe
    return None


def _pip_env(packages, log):
    """Environment for pip; puts git's folder on PATH for git+ URLs."""
    env = os.environ.copy()
    if any(p.startswith("git+") for p in packages):
        git = find_git()
        if git is None:
            raise RuntimeError(
                "Installing fairsample needs git, which QGIS cannot find. Install Git "
                "for Windows, or set FAIRSAMPLE_GIT to the full path of git.exe.")
        log("Using git: " + git)
        env["PATH"] = os.path.dirname(git) + os.pathsep + env.get("PATH", "")
    return env


def _run_pip(cmd, env, log):
    """Run pip, streaming its lines to ``log``. Returns the exit code."""
    log("Running: " + " ".join(cmd))
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, creationflags=flags, env=env)
    for line in proc.stdout:
        line = line.rstrip()
        if line:
            log(line)
    return proc.wait()


def install(target, packages, log=print, python=None, runner=None):
    """``pip install --upgrade --no-deps --target <target> <packages>``.

    Blocking; run from a background task. Streams pip's output lines to ``log``.
    Returns pip's exit code. ``runner(cmd, env, log) -> code`` replaces pip (tests).
    """
    if not packages:
        return 0
    env = _pip_env(packages, log)
    os.makedirs(target, exist_ok=True)
    cmd = [python or python_executable(), "-m", "pip", "install",
           "--upgrade", "--no-deps", "--disable-pip-version-check",
           "--target", target, *packages]
    code = (runner or _run_pip)(cmd, env, log)
    if code == 0:
        try:  # pip's own direct_url.json records the pin now
            os.remove(os.path.join(target, PIN_MARKER))
        except OSError:
            pass
        add_to_path(target)
    return code


# -- offline pack (ADR-18, UR-30): a folder or .zip of wheels, no internet needed

class PackError(RuntimeError):
    """A problem with the offline pack, worded for the user."""


def _norm(name):
    return re.sub(r"[-_.]+", "_", name).lower()


def required_dists():
    """Normalised distribution names the pack must contain (from full_plan)."""
    names = [p for p in full_plan() if not p.startswith("git+") and "://" not in p]
    return {_norm(n) for n in names} | {"fairsample"}


def parse_wheel(filename):
    """(dist, version, python tags, abi tags, platform tags) or None if not a wheel name."""
    if not filename.lower().endswith(".whl"):
        return None
    parts = filename[:-4].split("-")
    if len(parts) < 5:
        return None
    dist, version = parts[0], parts[1]
    py, abi, plat = parts[-3:]
    return (_norm(dist), version, py.split("."), abi.split("."), plat.split("."))


def _platform_tag():
    return sysconfig.get_platform().replace("-", "_").replace(".", "_")


def wheel_fits(filename, py_minor=None, platform=None):
    """True if the wheel can be used by this python (default: the running one)."""
    info = parse_wheel(filename)
    if info is None:
        return False
    py_minor = sys.version_info.minor if py_minor is None else py_minor
    platform = platform or _platform_tag()
    _, _, pys, abis, plats = info
    if not any(pl == "any" or pl == platform or (pl.startswith("manylinux")
                                                 and "linux" in platform)
               for pl in plats):
        return False
    for py in pys:
        if py in ("py3", "py2.py3") or py == f"py3{py_minor}":
            return True
        if py == f"cp3{py_minor}":
            return True
        m = re.fullmatch(r"cp3(\d+)", py)
        if m and "abi3" in abis and int(m.group(1)) <= py_minor:
            return True
    return False


def _extract_wheels(zip_path, dest):
    """Copy the .whl files of a zip into ``dest`` (flat). Refuses unsafe names."""
    try:
        zf = zipfile.ZipFile(zip_path)
    except (zipfile.BadZipFile, OSError):
        raise PackError("That file is not a valid .zip. Choose the offline pack "
                        "(fairsample-deps-win64-*.zip) or a folder of wheels.")
    with zf:
        for info in zf.infolist():
            name = info.filename.replace("\\", "/")
            if info.is_dir() or not (name.lower().endswith(".whl")
                                     or name == PACK_MANIFEST):
                continue
            if name.startswith("/") or re.match(r"^[A-Za-z]:", name)                     or ".." in name.split("/"):
                raise PackError("The pack contains an unsafe path (" + info.filename
                                + "). It was not unpacked.")
            out = os.path.join(dest, os.path.basename(name))
            if os.path.commonpath([os.path.abspath(out), os.path.abspath(dest)])                     != os.path.abspath(dest):
                raise PackError("The pack contains an unsafe path. It was not unpacked.")
            with zf.open(info) as src, open(out, "wb") as dst:
                shutil.copyfileobj(src, dst)


def _short(sha):
    return (sha or "unknown")[:7]


def read_manifest(folder):
    """The pack's pack.json as a dict; PackError if missing or unreadable."""
    try:
        with open(os.path.join(folder, PACK_MANIFEST), encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError("not an object")
        return data
    except (OSError, ValueError):
        raise PackError(
            "This file was not made for this plugin version: it has no readable "
            f"{PACK_MANIFEST} saying which fairsample library it carries. Build the "
            "offline pack with this plugin's scripts/make_offline_pack.py, or ask for "
            f"a pack for plugin {PLUGIN_VERSION}.")


def check_manifest(folder):
    """Refuse a pack whose fairsample commit is not the plugin's pin."""
    data = read_manifest(folder)
    commit = str(data.get("fairsample_commit", "")).lower()
    if not (len(commit) >= 7 and FAIRSAMPLE_REQUIRED.lower().startswith(commit)):
        raise PackError(
            f"This pack carries fairsample {_short(commit)}, but this plugin "
            f"({PLUGIN_VERSION}) needs {_short(FAIRSAMPLE_REQUIRED)}. Ask for a pack "
            "made for this plugin version.")
    return data


def check_pack(folder, py_minor=None, platform=None):
    """Wheel files found in ``folder``; raise PackError if the pack can't be used."""
    wheels = sorted(f for f in os.listdir(folder) if parse_wheel(f))
    if not wheels:
        raise PackError("No wheel (.whl) files were found in the pack.")
    fits = [w for w in wheels if wheel_fits(w, py_minor, platform)]
    have = {parse_wheel(w)[0] for w in fits}
    wrong = {parse_wheel(w)[0] for w in wheels} - have
    need = required_dists()
    gone = sorted(need - have)
    if gone:
        tagged = sorted(n for n in gone if n in wrong)
        pyv = f"3.{sys.version_info.minor if py_minor is None else py_minor}"
        msg = ("The pack is missing: " + ", ".join(gone) + ".")
        if tagged:
            msg += (f" For {', '.join(tagged)} the pack has wheels built for another "
                    f"Python or system; QGIS needs Python {pyv} on "
                    f"{(platform or _platform_tag())}. Ask for a pack built for this "
                    "QGIS version.")
        raise PackError(msg)
    return fits


def install_from_pack(target, pack_path, log=print, python=None, runner=None,
                      py_minor=None, platform=None):
    """Install rasterio, its small deps and fairsample from a pack without internet.

    ``pack_path`` is a folder of wheels or a .zip of them. A zip is unpacked to a
    temporary folder (removed afterwards); only ``target`` is written to.
    Returns pip's exit code. Raises PackError for a pack that can't be used.
    """
    pack_path = os.path.abspath(pack_path)
    tmp = None
    try:
        if os.path.isdir(pack_path):
            folder = pack_path
        elif os.path.isfile(pack_path):
            tmp = tempfile.mkdtemp(prefix="fairsample_pack_")
            log("Unpacking " + os.path.basename(pack_path) + " ...")
            _extract_wheels(pack_path, tmp)
            folder = tmp
        else:
            raise PackError("The pack was not found: " + pack_path)
        fits = check_pack(folder, py_minor, platform)
        check_manifest(folder)
        log(f"Pack OK: {len(fits)} wheel(s).")
        os.makedirs(target, exist_ok=True)
        names = sorted(required_dists())
        cmd = [python or python_executable(), "-m", "pip", "install", "--upgrade",
               "--no-index", "--find-links", folder, "--no-deps",
               "--disable-pip-version-check", "--target", target, *names]
        code = (runner or _run_pip)(cmd, os.environ.copy(), log)
        if code == 0:
            with open(os.path.join(target, PIN_MARKER), "w", encoding="utf-8") as f:
                json.dump({"commit": FAIRSAMPLE_REQUIRED, "source": "offline pack"}, f)
            add_to_path(target)
        return code
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
