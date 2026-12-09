# FairSample QGIS plugin

FairSample helps you find out whether a geospatial dataset works equally well for different socio-economic or
geographic areas, and plan where to collect reference samples so every area is covered fairly. A typical case
is AI-derived building footprints, damage maps or land cover maps.

It is the QGIS front end for the [`fairsample`](https://github.com/robertohuru/fairsample) Python library
(fairness-aware sampling design and bias auditing for GeoAI). The plugin wraps the library and never
re-implements its statistics: every number it shows comes from the library's estimators, which are tested
against published results.

The plugin is developed at ITC, University of Twente (NWO Impact Explorer project), with 510 / Netherlands Red
Cross as impact partner.

> **Status: experimental (0.1.0).** All three products run end to end in QGIS 4.0. The plugin is not yet in the
> official QGIS plugin repository, and the French, Spanish, Portuguese and Dutch translations are drafts awaiting
> review.

## What it does

The plugin has two modes. Pick one on the start screen. A study can switch between them later.

| Mode | Use it when | Steps |
|---|---|---|
| **Audit an existing dataset** (main use) | You have a dataset and want to know where it works and where it does not, area by area. | Area, Product, Groups, Size, Sample, Label, Results |
| **Plan where to collect samples** | You need a list of places to label so every area is covered fairly. | Area, Product, Groups, Size, Sample, Label |

Three kinds of dataset (products) are supported:

- **Buildings**: building outlines. Compared outline by outline with a reference, or with outlines you draw.
- **Damage**: one damage class per place.
- **Land cover**: a class map, labelled with a 5 x 5 point grid per place.

How it works, in short:

1. **Area**: choose the study area, from a layer in the project or a file. Optionally audit only inside chosen areas, each with a reason.
2. **Product**: say what the dataset shows, choose the dataset and the reference, and list the classes. Building
   footprints from Microsoft or Google Open Buildings can be downloaded for your area.
3. **Groups**: choose how to split the area into groups to compare, for example settlement type or building type
   (GHSL), or your own polygon layer.
4. **Size** and **Sample**: say how many places your team can label. The library draws a probability sample,
   spread fairly over the groups.
5. **Label**: label the sampled places one by one in QGIS, on a background of your choice (OpenStreetMap or your
   own imagery). The dataset's own answer is never shown while you label.
6. **Results** (Audit mode): a traffic light per group *and* per metric, with omission and commission side by
   side, plain-language sentences, and the full report from the library.

Design rules the plugin keeps:

- No single "fairness score": results are always per group and per metric.
- "Not enough data" has its own colour and is never shown as amber.
- No places can be added after the draw. Local knowledge goes in before the draw, as an area or a group.
- No option overrides the library's refusal of a design that is not a probability sample.
- The library works in a local equal-area projection. The plugin reprojects for display only.

## Install

Needs **QGIS 4.0 or later** (Qt6) on Windows. Other platforms are untested.

1. Get the plugin zip from the project team, or build it yourself (see Build below).
2. In QGIS: **Plugins > Manage and Install Plugins > Install from ZIP**, choose the zip, then **Install Plugin**.
3. Open the **FairSample** panel. The `fairsample` library is included in the zip (in `fairsample_qgis/ext/`,
   the pinned commit, unchanged). The plugin also needs `rasterio`, which is not part of QGIS. The cog in the panel (**Settings: check installation**) shows what is missing and how to add it:
   - the **field build** (for ITC and 510 users) has **Reinstall** and **Install from file...** buttons. Install
     from file takes the offline pack, a zip of wheels, so no internet is needed on the target PC;
   - the **official build** downloads nothing: it shows the steps to install the packages by hand.

The user guide (install section, troubleshooting) explains each step.

### Backgrounds for labelling

The Label step offers **OpenStreetMap** and any imagery or web layer already in your project. Satellite imagery is
not built in. To label from imagery, add it yourself as an XYZ layer (**Browser** panel, **XYZ Tiles**,
**New Connection**) and choose it in the **Background** list. Use only imagery whose terms allow your use, and keep
its credit on screenshots or maps you share.

## Data and licences

- The plugin is **GPL-2.0-or-later** (see [LICENSE](LICENSE)). The `fairsample` library is MIT.
- **GHSL** group layers (European Commission, JRC) are downloaded and cached to `%USERPROFILE%\.fairsample\layers`.
  Reuse is free with attribution.
- **LandScan** and the **Meta Relative Wealth Index** are licence-gated. The plugin never bundles them. You download
  them yourself and link the file.
- **OpenStreetMap** tiles: "© OpenStreetMap contributors". Shown as a background only.

## For developers

### Layout

```
fairsample_qgis/        the plugin package (this folder is what the zip ships)
  core/                 Qt-free logic: study file, fields, checks, results, labelling (testable without QGIS)
  bridge/               thin QGIS adapters: layers, background tasks (QgsTask), message log, backgrounds
  gui/                  dock, header, pages (one per step) and dialogs
  i18n/                 translations (.ts sources, .qm compiled)
  metadata.txt          QGIS plugin metadata
scripts/                build and maintenance scripts (see below)
tests/core/             core tests (pytest, no QGIS needed)
tests/gui/              offscreen smoke test, run with QGIS's own Python
requirements.txt        the pinned fairsample library
```

### Rules

- Wrap the `fairsample` library, never recompute its statistics. If the library needs a change, make it there.
- Keep `core/` free of Qt and QGIS imports. GUI text goes through `tr()` (or `tr_noop()` for constants).
- Long library runs go in a `QgsTask`, never on the UI thread.
- Lists that may grow (group layers, products, backgrounds) are kept as data, not hard-coded UI.

### Set up and test

```powershell
python -m venv venv
venv\Scripts\pip install -r requirements.txt pytest flake8
venv\Scripts\python -m pytest -q tests\core          # core tests
tests\gui\run_smoke.ps1                              # offscreen GUI smoke test (QGIS 4.0 at the default path)
venv\Scripts\python -m flake8 --max-line-length=120 fairsample_qgis
```

`run_smoke.ps1` uses `C:/Program Files/QGIS 4.0.0/bin/python-qgis.bat`. It ends with `SMOKE: N passed, M failed`.
Some checks are skipped when `rasterio` is not installed in QGIS's Python.

### Build

| Command | Output |
|---|---|
| `venv\Scripts\python scripts\make_plugin_zip.py` | `dist/fairsample_qgis-<version>.zip`, the official build. The build fails if any code path could download or pip-install. |
| `venv\Scripts\python scripts\make_plugin_zip.py --flavour field` | `dist/fairsample_qgis-<version>-field.zip`, with the installer, for ITC and 510. |
| `venv\Scripts\python scripts\make_plugins_xml.py --base-url <url>` | `plugins.xml` for a self-hosted plugin repository (field build). |
| `venv\Scripts\python scripts\make_offline_pack.py` | `fairsample-deps-win64-<version>-<sha>.zip`: rasterio and the pinned fairsample as wheels. |

The zip is built from git-tracked files only, and the build refuses uncommitted changes unless `--allow-dirty`
is given. Both builds copy the `fairsample` library at the pinned commit (`core/version.py`, same as
`requirements.txt`) from the library clone (`--library-repo`, default `../package`) into `fairsample_qgis/ext/`,
with its MIT licence and a `dist-info` naming the commit. Never edit that copy: change the library and bump the pin.
At start-up the bundled copy goes first on `sys.path`, so the plugin always runs the library it was built with; a
source checkout has no `ext/` and uses your own (editable) install. The official build's scan allows, inside `ext/`
only, the library's data downloads (GHSL layers, building footprints) and its "pip" wording; real pip calls,
wheels, `git+` and binaries stay forbidden everywhere.

### Translations

English is the source language. After changing GUI text:

```powershell
venv\Scripts\python scripts\make_translations.py update    # add new strings to the .ts files
# translate the new entries in fairsample_qgis/i18n/*.ts
venv\Scripts\python scripts\make_translations.py release   # compile .ts to .qm
```

`tests/core/test_translations.py` fails when a string is missing, unfinished, or loses a placeholder.

### Library pin

`requirements.txt` and `fairsample_qgis/core/version.py` pin one commit of the library fork
(`robertohuru/fairsample`). Keep the two in sync. The pin moves to an upstream tag once the changes are merged
into `CGevaert/fairsample`.

## Contact

Issues and questions: [issue tracker](https://github.com/GIP-ITC-UniversityTwente/fairsample-plugin/issues).
