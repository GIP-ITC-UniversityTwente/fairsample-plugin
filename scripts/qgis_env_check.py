"""FairSample - QGIS Python environment check (milestone M0.2).

Run INSIDE QGIS 4 (Plugins > Python Console > Show Editor > Open this file > Run),
or paste into the console:

    exec(open(r"B:\\Projects\\FairSample\\plugin\\scripts\\qgis_env_check.py", encoding="utf-8").read())

It answers the questions behind ADR-03 / risks R1 and R5 (docs/Architecture.md):
  1. Which Python, Qt and GDAL/PROJ does this QGIS ship?
  2. Which of fairsample's dependencies are already importable?
  3. Does a foreign PROJ_LIB / PROJ_DATA (e.g. from PostGIS) leak into QGIS?
  4. Optional (INSTALL_TEST = True): can pip install the missing packages into a
     throw-away folder, and do rasterio/pyproj then work next to QGIS's own GDAL?
     This runs in a SUBPROCESS with QGIS's interpreter, so a DLL clash cannot
     crash QGIS. Nothing is installed into QGIS itself.

It changes nothing in QGIS. It writes qgis_env_report.txt and .json next to this script
(or to REPORT_DIR below). Send the .txt back.
"""
import importlib
import importlib.util
import json
import os
import platform
import subprocess
import sys
import tempfile
import textwrap

INSTALL_TEST = False      # set True for step 4 (needs internet; about a minute)
REPORT_DIR = r"B:\Projects\FairSample\plugin\scripts"

MODULES = ["numpy", "scipy", "pandas", "yaml", "matplotlib",
           "shapely", "pyproj", "pyogrio", "fiona", "geopandas", "rasterio"]
# pip package name and the pure-Python dependencies it needs that QGIS may not ship.
# Installed with --no-deps so nothing QGIS already has (numpy, pandas, shapely, pyproj, ...)
# is shadowed by a second copy. Only what step 3 reports MISSING is installed.
PIP_FOR = {
    "rasterio": ["rasterio", "affine", "attrs", "certifi", "click", "cligj", "click-plugins", "pyparsing"],
    "geopandas": ["geopandas"], "shapely": ["shapely"], "pyproj": ["pyproj"], "pyogrio": ["pyogrio"],
    "scipy": ["scipy"], "pandas": ["pandas"], "yaml": ["pyyaml"], "matplotlib": ["matplotlib"],
}

report = {"sections": {}}
lines = []


def out(text=""):
    print(text)
    lines.append(text)


def section(title):
    out("")
    out("=" * 70)
    out(title)
    out("=" * 70)


# --- 1. QGIS, Qt, Python --------------------------------------------------------
section("1. QGIS / Qt / Python")
info = {}
try:
    from qgis.core import Qgis
    info["qgis"] = Qgis.version()
except Exception as exc:  # running outside QGIS
    info["qgis"] = f"not available ({exc})"
try:
    from qgis.PyQt.QtCore import PYQT_VERSION_STR, QT_VERSION_STR
    info["qt"] = QT_VERSION_STR
    info["pyqt"] = PYQT_VERSION_STR
except Exception as exc:
    info["qt"] = f"not available ({exc})"
info["python"] = sys.version.replace("\n", " ")
info["sys.executable"] = sys.executable
info["sys.prefix"] = sys.prefix
info["platform"] = platform.platform()

# The real interpreter (inside QGIS on Windows, sys.executable is qgis-bin.exe)
candidates = [os.path.join(sys.prefix, "python.exe"), os.path.join(sys.prefix, "python3.exe"),
              os.path.join(sys.prefix, "bin", "python3"), sys.executable]
python_exe = next((c for c in candidates if os.path.isfile(c) and "qgis" not in os.path.basename(c).lower()), None)
info["python_exe_for_pip"] = python_exe or "NOT FOUND"
for k, v in info.items():
    out(f"{k:22} {v}")
report["sections"]["qgis"] = info

# --- 2. GDAL / PROJ as QGIS loads them ----------------------------------------------
section("2. GDAL / PROJ (QGIS's own)")
geo = {}
try:
    from osgeo import gdal, osr
    geo["gdal"] = gdal.__version__
    geo["proj"] = ".".join(str(getattr(osr, f"GetPROJVersion{p}")()) for p in ("Major", "Minor", "Micro"))
    srs = osr.SpatialReference()
    geo["epsg_3035_lookup"] = "OK" if srs.ImportFromEPSG(3035) == 0 else "FAILED"
    try:
        geo["proj_search_paths"] = osr.GetPROJSearchPaths()
    except Exception:
        pass
except Exception as exc:
    geo["error"] = repr(exc)
for v in ("PROJ_LIB", "PROJ_DATA", "GDAL_DATA", "PYTHONHOME", "PYTHONPATH"):
    geo[f"env:{v}"] = os.environ.get(v, "")
# QGIS install root: e.g. C:\Program Files\QGIS 4.0 or C:\OSGeo4W (sys.prefix is <root>\apps\Python3xx)
qgis_root = os.path.normcase(os.path.dirname(os.path.dirname(sys.prefix)))
foreign = [f"{v}={os.environ[v]}" for v in ("PROJ_LIB", "PROJ_DATA")
           if os.environ.get(v) and not os.path.normcase(os.environ[v]).startswith(qgis_root)]
geo["foreign_proj_env (R5)"] = foreign or "none detected"
for k, v in geo.items():
    out(f"{k:24} {v}")
report["sections"]["gdal_proj"] = geo

# --- 3. Dependencies already importable -------------------------------------------
section("3. fairsample dependencies inside QGIS")
mods = {}
for name in MODULES:
    spec = importlib.util.find_spec(name)
    if spec is None:
        mods[name] = "MISSING"
        continue
    if name in ("rasterio", "fiona", "pyogrio"):
        # Do not import packages with their own GDAL into the QGIS process here:
        # that is exactly the clash we test in step 4, in a subprocess.
        mods[name] = f"present (not imported here) at {spec.origin}"
        continue
    try:
        m = importlib.import_module(name)
        mods[name] = f"{getattr(m, '__version__', '?')}  ({os.path.dirname(spec.origin or '')})"
    except Exception as exc:
        mods[name] = f"IMPORT ERROR {exc!r}"
for k, v in mods.items():
    out(f"{k:12} {v}")
missing = [k for k, v in mods.items() if v == "MISSING" and k not in ("fiona",)]
out("")
out("missing: " + (", ".join(missing) if missing else "none"))
report["sections"]["modules"] = mods

# --- 4. Optional: install into a temp folder and test next to QGIS's GDAL ----------
section("4. Install + clash test (INSTALL_TEST)")
if not INSTALL_TEST:
    out("skipped. Set INSTALL_TEST = True at the top of this file and run again.")
    report["sections"]["install_test"] = "skipped"
elif not python_exe:
    out("cannot run: no python executable found next to QGIS")
    report["sections"]["install_test"] = "no python exe"
else:
    target = os.path.join(tempfile.gettempdir(), "fairsample_deps_test")
    pkgs = sorted({p for m in missing for p in PIP_FOR.get(m, [])})
    if not pkgs:
        pkgs = ["rasterio", "affine", "attrs", "certifi", "click", "cligj", "click-plugins", "pyparsing"]
    out(f"pip install --no-deps --target {target}  ({', '.join(pkgs)})")
    pip = subprocess.run([python_exe, "-m", "pip", "install", "--upgrade", "--no-deps",
                          "--target", target, *pkgs], capture_output=True, text=True)
    out(f"pip exit code: {pip.returncode}")
    if pip.returncode != 0:
        out(textwrap.indent(pip.stdout[-2000:] + pip.stderr[-2000:], "  | "))
    probe = textwrap.dedent(f"""
        import sys, json
        sys.path.append({target!r})   # QGIS's own packages win; only the missing ones come from here
        res = {{}}
        try:
            from osgeo import gdal, osr          # load QGIS's GDAL FIRST, as inside QGIS
            res['qgis_gdal'] = gdal.__version__
        except Exception as e:
            res['qgis_gdal'] = 'ERROR ' + repr(e)
        for step in ('pyproj', 'rasterio', 'geopandas'):
            try:
                __import__(step)
                res[step] = 'import OK'
            except Exception as e:
                res[step] = 'IMPORT ERROR ' + repr(e)
        try:
            import pyproj
            pyproj.CRS.from_epsg(3035)
            res['pyproj_epsg'] = 'OK, PROJ ' + pyproj.proj_version_str
        except Exception as e:
            res['pyproj_epsg'] = 'FAILED ' + repr(e)
        try:
            import numpy as np, rasterio, tempfile, os
            from rasterio.transform import from_origin
            p = os.path.join(tempfile.gettempdir(), 'fairsample_probe.tif')
            with rasterio.open(p, 'w', driver='GTiff', height=2, width=2, count=1, dtype='uint8',
                               crs='EPSG:3035', transform=from_origin(0, 2, 1, 1)) as ds:
                ds.write(np.ones((1, 2, 2), dtype='uint8'))
            res['rasterio_write'] = 'OK, GDAL ' + rasterio.__gdal_version__
        except Exception as e:
            res['rasterio_write'] = 'FAILED ' + repr(e)
        try:
            import geopandas as gpd
            from shapely.geometry import box
            g = gpd.GeoDataFrame({{'a': [1]}}, geometry=[box(0, 0, 1, 1)], crs='EPSG:3035')
            p = os.path.join(tempfile.gettempdir(), 'fairsample_probe.gpkg')
            g.to_file(p, driver='GPKG')
            res['geopandas_write'] = 'OK, read back %d row' % len(gpd.read_file(p))
        except Exception as e:
            res['geopandas_write'] = 'FAILED ' + repr(e)
        print('PROBE_JSON=' + json.dumps(res))
    """)
    run = subprocess.run([python_exe, "-c", probe], capture_output=True, text=True, timeout=600)
    out(f"probe exit code: {run.returncode} (a crash with no output here means a DLL clash, R1)")
    probe_res = {}
    for line in run.stdout.splitlines():
        if line.startswith("PROBE_JSON="):
            probe_res = json.loads(line[len("PROBE_JSON="):])
    for k, v in probe_res.items():
        out(f"{k:18} {v}")
    if not probe_res:
        out(textwrap.indent((run.stdout + run.stderr)[-3000:], "  | "))
    report["sections"]["install_test"] = {"pip_exit": pip.returncode, "probe_exit": run.returncode,
                                          "probe": probe_res, "target": target}

# --- write --------------------------------------------------------------------------
os.makedirs(REPORT_DIR, exist_ok=True)
txt = os.path.join(REPORT_DIR, "qgis_env_report.txt")
with open(txt, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
with open(os.path.join(REPORT_DIR, "qgis_env_report.json"), "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2, default=str)
out("")
out(f"Report written to {txt}")
