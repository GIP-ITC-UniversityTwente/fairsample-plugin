# SPDX-License-Identifier: GPL-2.0-or-later
"""Size step: how many places the team can check (``budget.n_total``) and how
they are shared between groups (``budget.method``). No Qt.

Allowed methods are read from ``fairsample.config.schema()``; the schema has
no non-probability choice here (#19) and none is added. ``budget.priority``
(the per-group weights table) is not edited by the plugin yet: a study that
already uses method ``priority`` keeps it and its weights untouched.
The expected numbers come from ``core.checks.budget`` (the library), marked as
an estimate. Saved through ``new_study._write_validated``.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import yaml

from . import checks, map_reference, new_study, study_file

AUTO = "auto"
# Method value -> plain label (UI_Design Step 4). Only values the schema
# allows are offered; "priority" is shown only when the file already has it.
METHOD_LABELS = (("equal", "Same number for every group"),
                 ("proportional", "In proportion to their size"),
                 ("neyman", "Optimal allocation (Neyman)"))
MAIN_METHODS = ("equal", "proportional")
ESTIMATE_NOTE = ("These numbers are an estimate from your settings. The "
                 "exact figures come from the library once the sample is "
                 "drawn.")
NEEDS_N = ("Give the number of places as a whole number above 0, or choose "
           "Recommended.")


@dataclass
class BudgetFields:
    n_total: object = AUTO      # "auto" or a positive int
    method: str = "equal"


def allowed_methods() -> list:
    """Allowed ``budget.method`` values, from the library schema."""
    from fairsample.config import schema
    return list(schema()["budget"]["method"].get("allowed") or [])


def check_fields(f: BudgetFields) -> str:
    """Plain-language problem, or '' when fine."""
    if f.method not in allowed_methods():
        return "Choose how places are shared between groups."
    n = f.n_total
    if n == AUTO:
        return ""
    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
        return NEEDS_N
    return ""


def read_fields(study_path) -> BudgetFields:
    f = BudgetFields()
    text, bad = study_file.read_text(study_path)
    if bad:
        return f
    b = (yaml.safe_load(text) or {}).get("budget") or {}
    n = b.get("n_total", AUTO)
    if isinstance(n, float) and n == int(n):
        n = int(n)
    f.n_total = n if (n == AUTO or isinstance(n, int)) else AUTO
    f.method = b.get("method", f.method)
    return f


def apply_fields(study_path, f: BudgetFields) -> new_study.Result:
    """Write ``budget.n_total`` and ``budget.method``; validate; save."""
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
    budget = dict(data.get("budget") or {})
    budget["n_total"] = f.n_total
    budget["method"] = f.method
    data["budget"] = budget
    res = new_study._write_validated(study_path, data)
    if res.ok:
        res.message = "Size saved."
    return res


def hours_text(n, minutes) -> str:
    """'about 59 hours (7 team-days)' for n places at ``minutes`` each.
    Plain arithmetic on the team's own estimate, not a statistic."""
    try:
        hours = int(n) * float(minutes) / 60.0
    except (TypeError, ValueError):
        return ""
    if not (hours > 0 and math.isfinite(hours)):
        return ""
    days = max(1, round(hours / 8))
    return (f"about {round(hours):,} hours "
            f"({days} team-day{'s' if days != 1 else ''})")


def estimate(path, load=None, table=None) -> checks.CheckOutcome:
    """The library's budget table, with the 'this is an estimate' note."""
    out = checks.budget(path, load=load, table=table)
    if out.ok:
        out.lines.append(ESTIMATE_NOTE)
    return out
