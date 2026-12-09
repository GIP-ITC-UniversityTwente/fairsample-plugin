# SPDX-License-Identifier: GPL-2.0-or-later
"""Dependency check (read-only). No Qt, no qgis.

QGIS 4.0 ships numpy, scipy, pandas, PyYAML, matplotlib, shapely, pyproj and
geopandas. Only rasterio (+ small pure-Python dependencies) and the
fairsample library itself are missing. The plugin zip carries the library at
the pinned commit in ``ext/`` (``bundle_dir``), which goes FIRST on ``sys.path``,
so QGIS always runs the library the plugin was tested with. rasterio is installed
with QGIS's own python by a separate installer module that the official build
leaves out. The deps folder is *appended* to ``sys.path``: anything QGIS ships
takes precedence. A source tree has no ``ext/``; a developer's own install is used.
"""
import importlib
import importlib.util
import os
import sys
from dataclasses import dataclass

DEPS_FOLDER_NAME = "fairsample_deps"
PIN_MARKER = "fairsample_pin.json"

# Importable module -> package name, for everything the library needs at run time.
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

BUNDLE_FOLDER = "ext"

# Modules the plugin's installer can supply (the rest should come with QGIS).
INSTALLABLE_MODULES = ("rasterio", "fairsample")


@dataclass
class DepStatus:
    module: str
    pip_name: str
    found: bool
    location: str = ""


def deps_dir(profile_dir):
    """``<profile>/python/fairsample_deps`` (profile from QgsApplication)."""
    return os.path.normpath(os.path.join(profile_dir, "python", DEPS_FOLDER_NAME))


def bundle_dir():
    """``fairsample_qgis/ext``: the library copied in by the zip build."""
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        BUNDLE_FOLDER)


def bundled(folder=None):
    """True when this build carries the library (a zip, not the source tree)."""
    return os.path.isfile(os.path.join(folder or bundle_dir(), "fairsample", "__init__.py"))


def add_bundle(folder=None):
    """Put the bundled library FIRST on sys.path (before any installed copy)."""
    folder = os.path.abspath(folder or bundle_dir())
    if bundled(folder) and folder not in sys.path:
        sys.path.insert(0, folder)
        importlib.invalidate_caches()


def from_bundle(origin, folder=None):
    """True when a module file ``origin`` lies in the bundle folder."""
    if not origin:
        return False
    root = os.path.normcase(os.path.abspath(folder or bundle_dir())) + os.sep
    return os.path.normcase(os.path.abspath(origin)).startswith(root)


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


def python_executable():
    """The real python (to run local probes). Inside QGIS, sys.executable is qgis-bin.exe."""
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


def install_available():
    """True when the installer module is part of this build (field build, source tree).

    The official build leaves the installer module out, so this is False there and the
    GUI shows instructions instead of install buttons.
    """
    try:
        importlib.import_module(__package__ + ".deps_install")
    except ImportError:
        return False
    return True
