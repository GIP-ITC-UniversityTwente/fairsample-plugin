# SPDX-License-Identifier: GPL-2.0-or-later
"""Regenerate the small synthetic fixture.

Run from plugin/: PYTHONPATH=../package python tests/fixtures/make_fixture.py
Writes aoi.geojson, ref.gpkg, pred.gpkg, study.yaml and runs fairsample once
(stage="run") into out/. Needs fairsample with the [geo,report] extras.
"""
import pathlib

import geopandas as gpd
import numpy as np
from shapely.geometry import box

from fairsample.config import load_config, run, validate_config

HERE = pathlib.Path(__file__).resolve().parent
LOCAL = ("+proj=laea +lat_0=-1.95 +lon_0=30.06 +x_0=0 +y_0=0 "
         "+datum=WGS84 +units=m +no_defs")

gpd.GeoDataFrame(geometry=[box(-1500, -1500, 1500, 1500)], crs=LOCAL) \
    .to_crs(4326).to_file(HERE / "aoi.geojson", driver="GeoJSON")
pts = np.random.default_rng(3).uniform(-1400, 1400, size=(600, 2))
gpd.GeoDataFrame(geometry=[box(x - 4, y - 4, x + 4, y + 4) for x, y in pts],
                 crs=LOCAL).to_file(HERE / "ref.gpkg", driver="GPKG")
gpd.GeoDataFrame(geometry=[box(x - 3, y - 3, x + 5, y + 5)
                           for x, y in pts[:450]],
                 crs=LOCAL).to_file(HERE / "pred.gpkg", driver="GPKG")

(HERE / "study.yaml").write_text("""aoi:
  path: aoi.geojson
  name: Testburg
design:
  task: instance
  tile_size_m: 250
  seed: 2026
  audit_target: test_predictions
  target_halfwidth: 0.15
strata:
  from_counts:
    source: reference
    bins: 2
    labels: [low, high]
    zero_label: empty
budget:
  n_total: 30
  method: equal
  select: lpm
audit:
  predicted: pred.gpkg
  reference: ref.gpkg
output:
  dir: out
  name: testburg
  report_axes: [stratum]
""", encoding="utf-8")

cfg = load_config(HERE / "study.yaml")
print(validate_config(cfg))
run(cfg, stage="run", log=print)
