# SPDX-License-Identifier: GPL-2.0-or-later
"""Check mode, Map & reference, Advanced: ``audit.iou_threshold``,
``audit.map_label_col`` / ``audit.ref_label_col`` and ``audit.read_extent``.
No Qt.

Library facts (read 2026-11-25, see docs/UI_Design.md 10.5):

* ``iou_threshold`` is used by the buildings (``instance``) task only. It is
  the PRIMARY threshold: the headline FNR / FDR / NOC and so the traffic lights
  come from it. The sensitivity table (25 / 50 / 75 %) is always in the report
  (``iou_thresholds`` None -> default sweep, and the primary is added to it),
  so changing the primary does not change those rows.
* The label columns are used by the ``classification`` (Damage) task only. They
  name columns of the LABELLED sample, i.e. of the labels file rejoined by
  ``io.load_labels`` (step 6), not columns of the map or reference layers.
  ``validate_config`` does not check them; the report builder refuses late with
  a plain ValueError. :func:`missing_label_columns` lets the plugin say so
  before that.
* ``read_extent`` is ``aoi`` | ``sample`` | ``all``; ``all`` is not offered.

Saved through ``new_study._write_validated``; a value equal to the library
default removes the key.
"""
from __future__ import annotations

from dataclasses import dataclass

import yaml

from . import map_reference, new_study, study_file
from .i18n import tr_noop

# TEMPORARY until library PR (m) gives audit.iou_threshold a range: the three
# levels the library's own sensitivity sweep uses (invariant #5).
IOU_CHOICES = (0.25, 0.5, 0.75)
IOU_HINT = (tr_noop("How much a drawn shape must overlap the checked shape to count "
            "as the same building. A looser overlap (25 %) counts more "
                    "buildings as found, so both missed and invented buildings go "
                    "down and some lights can look better. A stricter overlap "
                    "(75 %) does the opposite. The report always also shows 25, 50 "
                    "and 75 %, so you can see how much this matters."))
LABEL_HINT = (tr_noop("Names of the two columns in your labels file that hold "
                      "the map's class and the checked class of each place. "
                      "Change them only if your file does not use the "
                      "standard names (map_label, ref_label)."))
EXTENT_HINT = (tr_noop("Choose 'around the sample' if the PC runs out of memory: "
               "only the parts of the map and the reference near the "
                       "sampled places are read."))
EXTENT_LABELS = {"aoi": tr_noop("Around the whole area"),
                 "sample": tr_noop("Around the sample only")}
TASK_INSTANCE = "instance"
TASK_CLASSIFICATION = "classification"


@dataclass
class AuditFields:
    iou: float = 0.5
    map_col: str = "map_label"
    ref_col: str = "ref_label"
    read_extent: str = "aoi"


def _schema() -> dict:
    from fairsample.config import schema
    return schema()["audit"]


def iou_default() -> float:
    return float(_schema()["iou_threshold"]["default"])


def col_defaults() -> tuple:
    s = _schema()
    return s["map_label_col"]["default"], s["ref_label_col"]["default"]


def extent_values() -> list:
    """Allowed ``read_extent`` values from the schema, without ``all``."""
    return [v for v in (_schema()["read_extent"].get("allowed") or [])
            if v != "all"]


def extent_default() -> str:
    return _schema()["read_extent"]["default"]


def defaults() -> AuditFields:
    m, r = col_defaults()
    return AuditFields(iou_default(), m, r, extent_default())


def shows_iou(task) -> bool:
    return task == TASK_INSTANCE


def shows_label_cols(task) -> bool:
    return task == TASK_CLASSIFICATION


def _load(study_path) -> dict:
    text, bad = study_file.read_text(study_path)
    if bad:
        return {}
    try:
        return yaml.safe_load(text) or {}
    except yaml.YAMLError:
        return {}


def read_task(study_path) -> str:
    return str((_load(study_path).get("design") or {}).get("task")
               or TASK_INSTANCE)


def read_fields(study_path) -> AuditFields:
    """Saved choices; the library defaults for absent or odd values."""
    f = defaults()
    a = _load(study_path).get("audit") or {}
    v = a.get("iou_threshold")
    if isinstance(v, (int, float)) and not isinstance(v, bool) \
            and float(v) in IOU_CHOICES:
        f.iou = float(v)
    for key, attr in (("map_label_col", "map_col"),
                      ("ref_label_col", "ref_col")):
        v = a.get(key)
        if isinstance(v, str) and v.strip():
            setattr(f, attr, v.strip())
    if a.get("read_extent") in extent_values():
        f.read_extent = a["read_extent"]
    return f


def check_fields(f: AuditFields, task=None) -> str:
    """First problem in plain words, or ''. Only what applies to ``task``
    is checked (all of it when ``task`` is None)."""
    if (task is None or shows_iou(task)) and (
            isinstance(f.iou, bool) or not isinstance(f.iou, (int, float))
            or float(f.iou) not in IOU_CHOICES):
        return "Choose 25 %, 50 % or 75 % for how much overlap counts."
    if task is None or shows_label_cols(task):
        for col, what in ((f.map_col, "map's"), (f.ref_col, "checked")):
            if not isinstance(col, str) or not col.strip():
                return f"Give the name of the column with the {what} class."
        if f.map_col.strip() == f.ref_col.strip():
            return ("The map's column and the checked column must be two "
                    "different columns.")
    if f.read_extent not in extent_values():
        return "Choose where to read the map and the reference."
    return ""


def missing_label_columns(columns, map_col, ref_col) -> str:
    """Plain message when the labels table lacks a configured column, else
    ''. ``columns`` is the column names of the rejoined labels."""
    cols = set(columns)
    miss = [c for c in (map_col, ref_col) if c not in cols]
    if not miss:
        return ""
    names = " and ".join(f"'{c}'" for c in miss)
    return (f"The labels file has no column {names}. Rename the column in "
            "your file, or change the column names under Advanced in "
            "'Map and reference'.")


def apply_fields(study_path, f: AuditFields, task=None) -> new_study.Result:
    """Write the settings that apply to the study's task; validate; save.
    The file is unchanged on any refusal."""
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
    if task is None:
        task = str((data.get("design") or {}).get("task") or TASK_INSTANCE)
    problem = check_fields(f, task)
    if problem:
        return new_study.Result(message=problem)
    audit = dict(data.get("audit") or {})
    d = defaults()

    def put(key, value, default):
        if value == default:
            audit.pop(key, None)
        else:
            audit[key] = value

    if shows_iou(task):
        put("iou_threshold", float(f.iou), d.iou)
    if shows_label_cols(task):
        put("map_label_col", f.map_col.strip(), d.map_col)
        put("ref_label_col", f.ref_col.strip(), d.ref_col)
    put("read_extent", f.read_extent, d.read_extent)
    data["audit"] = audit
    res = new_study._write_validated(study_path, data)
    if res.ok:
        res.message = "Advanced settings saved."
    return res
