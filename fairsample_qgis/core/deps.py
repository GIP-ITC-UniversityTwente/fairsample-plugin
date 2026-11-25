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
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass

from .version import FAIRSAMPLE_URL

DEPS_FOLDER_NAME = "fairsample_deps"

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


def install(target, packages, log=print, python=None):
    """``pip install --upgrade --no-deps --target <target> <packages>``.

    Blocking; run from a background task. Streams pip's output lines to ``log``.
    Returns pip's exit code.
    """
    if not packages:
        return 0
    env = _pip_env(packages, log)
    os.makedirs(target, exist_ok=True)
    cmd = [python or python_executable(), "-m", "pip", "install",
           "--upgrade", "--no-deps", "--disable-pip-version-check",
           "--target", target, *packages]
    log("Running: " + " ".join(cmd))
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, creationflags=flags, env=env)
    for line in proc.stdout:
        line = line.rstrip()
        if line:
            log(line)
    code = proc.wait()
    if code == 0:
        add_to_path(target)
    return code
