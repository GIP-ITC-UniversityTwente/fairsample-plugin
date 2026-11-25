# SPDX-License-Identifier: GPL-2.0-or-later
"""Sample step, Advanced: ``output.exports``, the extra data files the library
writes. No Qt.

Allowed values and the default come from ``fairsample.config.schema()``
(``csv``, ``geojson``; default both; ``[]`` = none). In the library the design
CSV and GeoPackage are ALWAYS written; ``geojson`` adds the sample tiles as a
GeoJSON (EPSG:4326) and, for a report, the per-place results; ``csv`` adds the
per-group results table of a report. Nothing in the plugin depends on those
files: Results "Save a copy..." lists only files that exist
(``exports.available``), and ``sample_summary.existing_design`` /
``archive_existing`` look only at files that are there. Saved through
``new_study._write_validated``; a value equal to the default removes the key.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import yaml

from . import map_reference, new_study, study_file

LABELS = (("csv", "Table (CSV)"), ("geojson", "Map file (GeoJSON)"))
HINT = ("Extra files saved next to the sample, for example to hand to a "
        "field app. The sample itself (map layer and table) is always "
        "saved. The GeoJSON needs the geopandas package, like the rest of "
        "the sample files.")


@dataclass
class ExportFields:
    exports: list = field(default_factory=list)


def _schema() -> dict:
    from fairsample.config import schema
    return schema()["output"]["exports"]


def allowed() -> list:
    return list(_schema().get("allowed") or [])


def default() -> list:
    return list(_schema().get("default") or [])


def check_fields(f: ExportFields) -> str:
    v = f.exports
    if not isinstance(v, (list, tuple)) or any(
            not isinstance(x, str) for x in v):
        return "Choose which extra files to save."
    bad = [x for x in v if x not in allowed()]
    if bad:
        return "These file types are not available: " + ", ".join(bad) + "."
    if len(set(v)) != len(v):
        return "Each file type can be chosen once."
    return ""


def read_fields(study_path) -> ExportFields:
    """Saved choice; the library default when the key is absent or odd."""
    text, bad = study_file.read_text(study_path)
    if bad:
        return ExportFields(default())
    try:
        o = (yaml.safe_load(text) or {}).get("output") or {}
    except yaml.YAMLError:
        return ExportFields(default())
    v = o.get("exports")
    if not isinstance(v, list) or any(x not in allowed() for x in v):
        return ExportFields(default())
    return ExportFields(list(v))


def apply_fields(study_path, f: ExportFields) -> new_study.Result:
    problem = check_fields(f)
    if problem:
        return new_study.Result(message=problem)
    study_path = str(study_path)
    try:
        text, bad = study_file.read_text(study_path)
        if bad:
            return new_study.Result(message=bad)
        data = yaml.safe_load(text) or {}
    except (OSError, yaml.YAMLError) as exc:
        return new_study.Result(
            message="The study settings could not be read: "
            f"{map_reference.plain_problems(exc)}")
    out = dict(data.get("output") or {})
    # canonical order, so the same choice always gives the same file
    chosen = [x for x in allowed() if x in f.exports]
    if chosen == default():
        out.pop("exports", None)
    else:
        out["exports"] = chosen
    data["output"] = out
    res = new_study._write_validated(study_path, data)
    if res.ok:
        res.message = "Extra files saved."
    return res
