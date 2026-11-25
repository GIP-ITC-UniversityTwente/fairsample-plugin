# SPDX-License-Identifier: GPL-2.0-or-later
"""Build the plugin zip: dist/fairsample_qgis-<version>.zip (M5).

    plugin/venv/Scripts/python scripts/make_plugin_zip.py [--out DIR] [--allow-dirty]

The zip has one top-level folder ``fairsample_qgis/`` and holds only git-tracked files
of that folder plus LICENSE (copied from plugin/LICENSE). No Qt or QGIS needed.
Refuses to build if the folder has uncommitted changes (unless --allow-dirty) or if
plugin/LICENSE or required metadata is missing. Placeholders in metadata only warn.
"""
import argparse
import configparser
import os
import subprocess
import sys
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = "fairsample_qgis"
REQUIRED = ("name", "qgisMinimumVersion", "description", "about", "version",
            "author", "email", "repository", "tracker", "supportsQt6")
BAD_PARTS = {"tests", "data", "venv", ".venv", "dist", "build", "__pycache__", ".git",
             "deps", "wheels", "offline"}
BAD_SUFFIXES = (".pyc", ".pyo", ".whl", ".zip", ".gpkg", ".tif")
PLACEHOLDER_TOKENS = ("todo", "changeme", "placeholder", "example.com", "your-", "<")
# The metadata URLs currently point at the library repo; the plugin has no repo yet.
LIBRARY_REPO = "github.com/robertohuru/fairsample"


def git(*args):
    r = subprocess.run(["git", "-C", ROOT] + list(args), capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("git %s failed: %s" % (" ".join(args), r.stderr.strip()))
    return r.stdout


def read_metadata(path):
    cp = configparser.ConfigParser(interpolation=None)
    with open(path, encoding="utf-8") as f:
        cp.read_file(f)
    return dict(cp["general"])


def validate_metadata(meta):
    """Return (errors, warnings). Keys are matched case-insensitively."""
    errors, warnings = [], []
    for key in REQUIRED:
        if not meta.get(key.lower(), "").strip():
            errors.append("metadata.txt: missing required key '%s'" % key)
    if meta.get("supportsqt6", "").strip().lower() != "true":
        errors.append("metadata.txt: supportsQt6 must be True")
    minv = meta.get("qgisminimumversion", "").strip()
    if minv and not minv.startswith("4"):
        errors.append("metadata.txt: qgisMinimumVersion should be 4.x")
    for key, value in meta.items():
        low = value.lower()
        if any(t in low for t in PLACEHOLDER_TOKENS):
            warnings.append("metadata.txt: '%s' looks like a placeholder: %s" % (key, value))
    for key in ("repository", "tracker", "homepage"):
        if LIBRARY_REPO in meta.get(key, ""):
            warnings.append("metadata.txt: '%s' points at the library repo, not a plugin repo" % key)
    icon = meta.get("icon", "").strip()
    if icon and not os.path.exists(os.path.join(ROOT, PKG, icon)):
        errors.append("metadata.txt: icon '%s' not found" % icon)
    elif not icon:
        warnings.append("metadata.txt: no icon set (the plugin repository shows a default)")
    return errors, warnings


def wanted(rel):
    parts = rel.split("/")
    if any(p in BAD_PARTS for p in parts[1:]):
        return False
    return not rel.lower().endswith(BAD_SUFFIXES)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=os.path.join(ROOT, "dist"))
    ap.add_argument("--allow-dirty", action="store_true",
                    help="build even if %s/ has uncommitted changes" % PKG)
    args = ap.parse_args(argv)

    license_path = os.path.join(ROOT, "LICENSE")
    if not os.path.isfile(license_path):
        print("Cannot build: plugin/LICENSE is missing. Add the official GPL-2.0 text from gnu.org.")
        return 1
    meta = read_metadata(os.path.join(ROOT, PKG, "metadata.txt"))
    errors, warnings = validate_metadata(meta)
    for w in warnings:
        print("Warning: " + w)
    if errors:
        print("Cannot build:\n  " + "\n  ".join(errors))
        return 1

    dirty = git("status", "--porcelain", "--", PKG).strip()
    if dirty and not args.allow_dirty:
        print("Cannot build: uncommitted changes under %s/ (commit them, or use --allow-dirty):" % PKG)
        print(dirty)
        return 1

    files = [f for f in git("ls-files", "--", PKG).splitlines() if f and wanted(f)]
    files = [f for f in files if os.path.isfile(os.path.join(ROOT, f))]
    if PKG + "/metadata.txt" not in files:
        print("Cannot build: metadata.txt is not tracked by git.")
        return 1

    os.makedirs(args.out, exist_ok=True)
    out = os.path.join(args.out, "%s-%s.zip" % (PKG, meta["version"].strip()))
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(files):
            z.write(os.path.join(ROOT, f), f)
        z.write(license_path, PKG + "/LICENSE")
    print("Built %s (%d files, %d bytes)" % (out, len(files) + 1, os.path.getsize(out)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
