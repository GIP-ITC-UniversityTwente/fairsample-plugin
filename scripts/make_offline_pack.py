# SPDX-License-Identifier: GPL-2.0-or-later
"""Build the offline pack: fairsample-deps-win64-<plugin version>-<short sha>.zip (ADR-18, UR-30).

Needs internet and (for the pinned fairsample) git, once, on the build PC. The zip
holds rasterio + its small dependencies (Windows, Python 3.12 wheels, what QGIS 4
uses) and the pinned fairsample wheel. On the target PC: Settings -> Check
installation -> "Install from file...".

    plugin\venv\Scripts\python scripts\make_offline_pack.py [--out DIR]

Run it from any Python 3.9+ with pip; it does not touch that Python's packages.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))

from fairsample_qgis.core import deps_install as deps  # noqa: E402
from fairsample_qgis.core.deps_install import FAIRSAMPLE_URL  # noqa: E402
from fairsample_qgis.core.version import (FAIRSAMPLE_REPO, FAIRSAMPLE_REQUIRED,  # noqa: E402
                                          PLUGIN_VERSION)

PY_VERSION = "3.12"
PLATFORM = "win_amd64"


def run(cmd):
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.path.join(HERE, "..", "dist"),
                    help="folder for the zip (default plugin/dist)")
    args = ap.parse_args()
    out = os.path.abspath(args.out)
    os.makedirs(out, exist_ok=True)
    zip_path = os.path.join(
        out, f"fairsample-deps-win64-{PLUGIN_VERSION}-{FAIRSAMPLE_REQUIRED[:7]}.zip")

    with tempfile.TemporaryDirectory(prefix="fairsample_wheels_") as wheels:
        pip = [sys.executable, "-m", "pip"]
        run(pip + ["download", "--no-deps", "--only-binary=:all:",
                   "--platform", PLATFORM, "--python-version", PY_VERSION,
                   "--implementation", "cp", "--abi", "cp" + PY_VERSION.replace(".", ""),
                   "-d", wheels, *di.RASTERIO_PACKAGES])
        # pure-Python wheel built from the pinned commit (git needed here, not on the target)
        run(pip + ["wheel", "--no-deps", "-w", wheels, FAIRSAMPLE_URL])
        found = sorted(f for f in os.listdir(wheels) if f.endswith(".whl"))
        have = {di.parse_wheel(f)[0] for f in found}
        gone = sorted(di.required_dists() - have)
        if gone:
            sys.exit("Pack incomplete, missing: " + ", ".join(gone))
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for f in found:
                zf.write(os.path.join(wheels, f), f)
            zf.writestr(di.PACK_MANIFEST, json.dumps({
                "plugin_version": PLUGIN_VERSION,
                "fairsample_repo": FAIRSAMPLE_REPO,
                "fairsample_commit": FAIRSAMPLE_REQUIRED,
                "python": "cp" + PY_VERSION.replace(".", ""),
                "platform": PLATFORM,
                "wheels": found,
            }, indent=2))
    print(f"Built {zip_path} ({len(found)} wheels, "
          f"{os.path.getsize(zip_path) // 1024} KB)")


if __name__ == "__main__":
    main()
