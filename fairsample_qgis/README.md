# FairSample (QGIS plugin)

Audit whether a dataset (for example building footprints from AI) works equally well for different
socio-economic or geographic areas, or plan where to collect reference samples so every area is covered fairly.
Wraps the `fairsample` library (NWO Impact Explorer, ITC / University of Twente; 510 / Netherlands Red Cross).

- Needs QGIS 4 (Qt6), plus `rasterio` and `fairsample`, which are not part of QGIS. The cog in the FairSample
  panel (Settings: check installation) shows what is missing and how to add it (see the user guide, Install
  section).
- Licence: GPL-2.0-or-later (see LICENSE).
