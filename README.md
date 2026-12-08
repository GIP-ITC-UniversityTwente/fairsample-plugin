# FairSample QGIS plugin

QGIS 4 (Qt6) plugin that is the front end for the [`fairsample`](https://github.com/robertohuru/fairsample)
library: fairness-aware sampling design and bias auditing for GeoAI. The plugin wraps the library and never
re-implements its statistics.


- `requirements.txt`: the pinned library (fork `robertohuru/fairsample`, commit on `main`)
- `scripts/qgis_env_check.py`: checks QGIS's Python, GDAL/PROJ and dependencies (run inside QGIS)
- `scripts/main.py`: early spike that drives `fairsample.config.run`
