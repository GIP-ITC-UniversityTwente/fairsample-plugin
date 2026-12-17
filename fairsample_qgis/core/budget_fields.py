# SPDX-License-Identifier: GPL-2.0-or-later
"""Size step: how many places the team can check (``budget.n_total``) and how
they are shared between groups (``budget.method``). No Qt.

Allowed methods are read from ``fairsample.config.schema()``; the schema has
no non-probability choice and none is added. ``budget.priority``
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
from .i18n import tr_noop

AUTO = "auto"
# Method value -> plain label. Only values the schema
# allows are offered; "priority" is shown only when the file already has it.
METHOD_LABELS = (("equal", tr_noop("Same number for every group")),
                 ("proportional", tr_noop("In proportion to their size")),
                 ("neyman", tr_noop("Optimal allocation (Neyman)")))
MAIN_METHODS = ("equal", "proportional")
ESTIMATE_NOTE = (tr_noop("These numbers are an estimate from your settings. The "
                 "exact figures come from the library once the sample is "
                         "drawn."))
NEEDS_N = (tr_noop("Give the number of places as a whole number above 0, or choose "
           "Recommended."))


# Advanced: design.target_halfwidth, design.assumed_accuracy.
# The library schema gives no range for either (the only library rule is
# 0 < halfwidth < 1; assumed_accuracy is checked in DesignContext at run
# time, not by validate_config). These bounds are the plugin's own choice.
# TEMPORARY until the library puts min/max in config.schema().
HALFWIDTH_MIN_PCT, HALFWIDTH_MAX_PCT = 5, 20      # TEMPORARY
ACCURACY_MIN_PCT, ACCURACY_MAX_PCT = 50, 99       # TEMPORARY
HALFWIDTH_HINT = (tr_noop("How narrow the margin of error should be for each group. "
                  "It sets how many places the Recommended size asks for. "
                          "It also decides when the results call a group 'too few "
                          "places to say' (grey, not a verdict): the narrower you "
                          "ask, the more groups end up grey. It never changes a "
                          "measured value."))
ACCURACY_HINT = (tr_noop("A guess, used only to work out how many places to check. "
                 "The intervals in the results are measured from your "
                         "checked places and do not use it."))
NEYMAN_NOTE = (tr_noop("With one guess for every group, 'Optimal allocation "
               "(Neyman)' gives the same split as 'In proportion to their "
                       "size'; this guess does not make it better. The guess still "
                       "sets the Recommended number of places."))
NEEDS_HALFWIDTH = (f"Choose a precision between {HALFWIDTH_MIN_PCT} and "
                   f"{HALFWIDTH_MAX_PCT} %.")
NEEDS_ACCURACY = (f"Choose an expected accuracy between {ACCURACY_MIN_PCT} "
                  f"and {ACCURACY_MAX_PCT} %.")


@dataclass
class BudgetFields:
    n_total: object = AUTO      # "auto" or a positive int
    method: str = "equal"
    # fractions (0.10 = 10 %); None = leave whatever the file has
    halfwidth: object = None
    accuracy: object = None
    # reserve places per group, a share of its sample (0.2 = 20 %; 0 =
    # none); None = leave whatever the file has. Library PR-10.
    reserve: object = None


RESERVE_MAX_PCT = 100
RESERVE_STEP_PCT = 5
NEEDS_RESERVE = tr_noop("Reserve places are a share of each group's sample "
                        "between 0 and 100 %.")
RESERVE_NOTE = tr_noop("With reserve places, each group's places are drawn "
                       "in a random order instead of being spread out over "
                       "the area. Use them when field teams may not reach "
                       "some places (unsafe, private, flooded). A place that "
                       "cannot be reached is then replaced by the next "
                       "reserve place of its group, strictly in order. 0 % "
                       "means no reserve places.")


def _design_schema(key) -> dict:
    from fairsample.config import schema
    return schema()["design"][key]


def halfwidth_default() -> float:
    return float(_design_schema("target_halfwidth")["default"])


def accuracy_default() -> float:
    return float(_design_schema("assumed_accuracy")["default"])


def _pct_ok(v, lo, hi) -> bool:
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return False
    return lo - 1e-9 <= v * 100 <= hi + 1e-9


def _same(a, b) -> bool:
    return abs(float(a) - float(b)) < 1e-9


def _num(v, default):
    """A number from the file, else the library default."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return default
    return float(v)


def allowed_methods() -> list:
    """Allowed ``budget.method`` values, from the library schema."""
    from fairsample.config import schema
    return list(schema()["budget"]["method"].get("allowed") or [])


def check_fields(f: BudgetFields) -> str:
    """Plain-language problem, or '' when fine."""
    if f.method not in allowed_methods():
        return "Choose how places are shared between groups."
    if f.halfwidth is not None and not _pct_ok(
            f.halfwidth, HALFWIDTH_MIN_PCT, HALFWIDTH_MAX_PCT):
        return NEEDS_HALFWIDTH
    if f.accuracy is not None and not _pct_ok(
            f.accuracy, ACCURACY_MIN_PCT, ACCURACY_MAX_PCT):
        return NEEDS_ACCURACY
    if f.reserve is not None and not _pct_ok(f.reserve, 0, RESERVE_MAX_PCT):
        return NEEDS_RESERVE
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
    f.reserve = _num(b.get("reserve"), 0.0)
    d = (yaml.safe_load(text) or {}).get("design") or {}
    f.halfwidth = _num(d.get("target_halfwidth"), halfwidth_default())
    f.accuracy = _num(d.get("assumed_accuracy"), accuracy_default())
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
    if f.reserve is not None:
        if f.reserve <= 1e-9:
            budget.pop("reserve", None)
        else:
            budget["reserve"] = round(float(f.reserve), 4)
    data["budget"] = budget
    # Advanced numbers: a key is written only when it differs from the
    # library default; a value equal to the default removes it.
    design = dict(data.get("design") or {})
    for key, val, dflt in (("target_halfwidth", f.halfwidth, halfwidth_default),
                           ("assumed_accuracy", f.accuracy, accuracy_default)):
        if val is None:
            continue
        if _same(val, dflt()):
            design.pop(key, None)
        else:
            design[key] = round(float(val), 4)
    if design or "design" in data:
        data["design"] = design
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
    """The library's budget table, with one 'this is an estimate' note
    (the budget's own note says so already when it has one)."""
    out = checks.budget(path, load=load, table=table)
    if out.ok and not out.note:
        out.lines.append(ESTIMATE_NOTE)
    return out
