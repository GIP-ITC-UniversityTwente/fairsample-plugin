# SPDX-License-Identifier: GPL-2.0-or-later
"""Traffic lights and plain-language sentences from ``report.json``.

No Qt. The library decides every verdict (``headline.by_axis``); this module
only maps a verdict to a light and fills fixed sentence templates with the
library's numbers. Nothing is recomputed.

- One light per group *and* per metric; there is no combined light, score or
  ranking across metrics.
- Omission and commission are handled the same way, in the library's order,
  with neither promoted.
- UNINFORMATIVE is its own state, never amber.
"""
from __future__ import annotations

import dataclasses
from . import groups
from .i18n import tr, tr_noop

GREEN = "green"
AMBER = "amber"
RED = "red"
UNINFORMATIVE = "uninformative"
UNKNOWN = "unknown"  # a verdict this plugin version does not know

_STATE = {
    "no_clear_gap": GREEN,
    "possible_gap": AMBER,
    "clear_gap": RED,
    "uninformative": UNINFORMATIVE,
}

SHORT = {
    GREEN: tr_noop("no clear gap"),
    AMBER: tr_noop("possible gap"),
    RED: tr_noop("clear gap"),
    UNINFORMATIVE: tr_noop("not enough data"),
    UNKNOWN: tr_noop("see technical report"),
}


_LEGEND = (
    (GREEN, tr_noop("No clear gap: within {pp} points of the best group, "
                    "or the difference cannot be told apart from chance.")),
    (AMBER, tr_noop("Possible gap: {pp} points or more worse than the best "
                    "group, but not certain. More samples would tell.")),
    (RED, tr_noop("Clear gap: worse than the best group, and the 95 % "
                  "interval on the difference excludes zero.")),
    (UNINFORMATIVE, tr_noop("Not enough data: too few places to tell. "
                            "This is not the same as low accuracy.")),
)


def legend(materiality: float = 0.05) -> list[tuple[str, str]]:
    """The "What do the colours mean?" tip: (state, explanation)."""
    pp = _pp(materiality)
    return [(state, tr(text).format(pp=pp)) for state, text in _LEGEND]


@dataclasses.dataclass
class Light:
    axis: str
    metric: str          # metric id, e.g. "omission"
    label: str           # library label, e.g. "missed (omission)"
    group: str
    state: str
    verdict: str
    n: int | None
    value: float | None
    halfwidth: float | None
    best_group: str | None
    best_value: float | None
    gap: float | None

    def cell_text(self) -> str:
        """Short text for a table cell, e.g. "27 % ±4"."""
        if self.state == UNINFORMATIVE or self.value is None:
            return SHORT[UNINFORMATIVE] if self.state == UNINFORMATIVE \
                else SHORT[UNKNOWN]
        text = f"{_pct(self.value)} %"
        if self.halfwidth is not None:
            text += f" ±{_pp(self.halfwidth)}"
        return text


def metrics(report: dict) -> list[dict]:
    """Headline metrics in the library's order (id, label, overall, ...)."""
    return list(report.get("headline", {}).get("metrics", []))


def axes(report: dict) -> list[str]:
    return list(report.get("headline", {}).get("by_axis", {}))


def materiality(report: dict) -> float:
    return float(report.get("headline", {}).get("materiality", 0.05))


def lights(report: dict, axis: str) -> list[Light]:
    """Every light on one axis: one per group and per metric."""
    by_axis = report.get("headline", {}).get("by_axis", {})
    if axis not in by_axis:
        raise KeyError(f"No results by '{axis}' in this report")
    out = []
    for m in metrics(report):
        rows = by_axis[axis].get(m["id"], [])
        values = {r["group"]: r.get("value") for r in rows}
        for r in rows:
            verdict = r.get("verdict", "")
            best = r.get("best_group")
            out.append(Light(
                axis=axis, metric=m["id"], label=m.get("label", m["id"]),
                group=str(r["group"]), state=_STATE.get(verdict, UNKNOWN),
                verdict=verdict, n=r.get("n"), value=r.get("value"),
                halfwidth=r.get("halfwidth"), best_group=best,
                best_value=values.get(best), gap=r.get("gap")))
    return out


def table(report: dict, axis: str) -> list[tuple[str, dict[str, Light]]]:
    """Rows of (group, {metric id: Light}) in the library's group order."""
    rows: dict[str, dict[str, Light]] = {}
    for light in lights(report, axis):
        rows.setdefault(light.group, {})[light.metric] = light
    return list(rows.items())


# ---------------------------------------------------------------- sentences
# Fixed templates only; every number comes from the report.

_NOUN = {"instance": "buildings"}
# The headline per metric: what is too high in a red group.
_TOO_MANY = {"omission": "too many missed {noun}",
             "commission": "too many extra {noun}"}


def _g(group) -> str:
    """A group as the user reads it (``groups.plain_stratum``)."""
    return groups.plain_stratum(group)


def _noun(report: dict) -> str:
    return _NOUN.get(report.get("headline", {}).get("task"), "objects")


# "Overall" line: the level, before the lights compare the groups.
_OVERALL = {
    "omission": "the dataset misses about {v} % of the {noun}",
    "commission": "about {v} % of the {noun} in the dataset are extra",
}
# "too few places to tell ..." per metric.
_TELL = {"omission": "how many {noun} the dataset misses",
         "commission": "how many {noun} in the dataset are extra"}


def overall(report: dict) -> str:
    """One line with the overall level of every metric, as the report
    states it (headline ``overall``); '' when it has none. The lights then
    compare the groups with the best group: green is no gap, not good."""
    noun = _noun(report)
    parts = []
    for m in metrics(report):
        v = m.get("overall")
        if not isinstance(v, (int, float)):
            continue
        tpl = _OVERALL.get(m["id"], "{label} is {v} %")
        parts.append(tpl.format(v=_pct(v), noun=noun,
                                label=m.get("label", m["id"])))
    if not parts:
        return ""
    return "Overall, " + " and ".join(parts) + "."


_WHAT = {
    "omission": "the dataset misses about {v} % of the {noun} (±{hw})",
    "commission": "about {v} % of the {noun} in the dataset are extra (±{hw})",
}


def _pct(x: float) -> int:
    """A rate as whole percent, or a difference as whole points."""
    return int(round(100 * x))


_pp = _pct


def _what(light: Light, noun: str) -> str:
    tpl = _WHAT.get(light.metric, "{label} is {v} % (±{hw})")
    hw = "?" if light.halfwidth is None else _pp(light.halfwidth)
    return tpl.format(v=_pct(light.value), hw=hw, noun=noun,
                      label=light.label)


def _best(light: Light) -> str:
    if light.best_value is None:
        return f"in {_g(light.best_group)}"
    return f"in {_g(light.best_group)} ({_pct(light.best_value)} %)"


def _all_thin(report: dict, axis: str) -> bool:
    """Every light on this axis is "not enough data": nothing to compare."""
    ls = lights(report, axis)
    return bool(ls) and all(g.state == UNINFORMATIVE for g in ls)


def headline(report: dict, axis: str) -> str:
    """Answer to "Does the map work equally well for every group?", per
    metric."""
    parts = []
    noun = _noun(report)
    for m in metrics(report):
        reds = [_g(g.group) for g in lights(report, axis)
                if g.metric == m["id"] and g.state == RED]
        if reds:
            what = _TOO_MANY.get(m["id"], "{label} worse").format(
                noun=noun, label=m.get("label", m["id"]))
            parts.append(f"{what} in {', '.join(reds)}")
    if parts:
        text = "; ".join(parts)
        return f"Not everywhere: {text}."
    if _all_thin(report, axis):
        return ("Cannot tell yet: every group has too few places to "
                "compare.")
    if any(g.state in (AMBER, UNINFORMATIVE, UNKNOWN)
           for g in lights(report, axis)):
        return ("No clear gap found, but some groups need more data "
                "before you can be sure.")
    return "No clear gap between groups on any metric."


def sentences(report: dict, axis: str, noun: str | None = None) -> list[str]:
    """ "In plain words": one sentence per amber or red light, and one per
    group that has too little data."""
    noun = noun or _noun(report)
    if _all_thin(report, axis):
        return ["Every group had too few places to tell. This is not the "
                "same as low accuracy."]
    out, thin = [], {}
    for light in lights(report, axis):
        if light.state == RED and light.value is not None:
            out.append(f"In {_g(light.group)} {_what(light, noun)}. That is "
                       f"clearly more than {_best(light)}.")
        elif light.state == AMBER and light.value is not None:
            out.append(f"In {_g(light.group)} {_what(light, noun)}. That may "
                       "be "
                       f"more than {_best(light)}; more samples would tell.")
        elif light.state == UNINFORMATIVE:
            thin.setdefault(light.group, []).append(
                _TELL.get(light.metric, "{label}").format(
                    noun=noun, label=light.label))
        elif light.state == UNKNOWN:
            out.append(f"For {_g(light.group)} ({light.label}) see the "
                       "technical report.")
    n_metrics = len(metrics(report))
    for group, labels in thin.items():
        if len(labels) == n_metrics:
            out.append(f"For {_g(group)} there were too few places to "
                       "tell.")
        else:
            out.append(f"For {_g(group)} there were too few places to tell "
                       f"{' or '.join(labels)}.")
    if not out:
        out.append("No group differs clearly from the best group.")
    return out


def response_lines(report: dict, axis: str) -> list[str]:
    """ "Places that could not be interpreted" or reached: from the
    library's ``response`` block (places marked "Can't tell", places that
    could not be reached and the reserve places used for them, PR-10).
    Empty when every place was answered. Counts only; the library did the
    estimating."""
    resp = report.get("response") or {}
    k, n = resp.get("n_cant_tell") or 0, resp.get("n_sampled") or 0
    i, used = resp.get("n_inaccessible") or 0, resp.get("n_reserves_used") or 0
    if not (k or i):
        return []
    out = []
    if k:
        out.append(f"{k} of {n} places could not be interpreted (\"Can't "
                   "tell\") and are left out. The results assume they are "
                   "like the answered places in the same group. If they are "
                   "not, for example when cloud covers one kind of area "
                   "more, the results for that group are less reliable.")
    if i:
        if used == 1:
            reserves = ("1 reserve place of the same group was labelled "
                        "instead, strictly in its drawn order. ")
        elif used:
            reserves = (f"{used} reserve places of the same groups were "
                        "labelled instead, strictly in their drawn order. ")
        else:
            reserves = "No reserve place was used. "
        out.append(f"{i} of {n} places could not be reached. " + reserves
                   + "The results assume the places that could not be "
                   "reached are like the reachable ones in the same group.")
    gone = resp.get("strata_without_answers") or []
    if gone:
        out.append("No place could be interpreted in "
                   f"{', '.join(_g(g) for g in gone)}, so the results do not "
                   "cover it. Label more places there, with other imagery if "
                   "needed.")
    rows = (resp.get("by_stratum") if axis == "stratum"
            else (resp.get("by_axis") or {}).get(axis)) or []
    for r in rows:
        if (r.get("n_cant_tell") or r.get("n_inaccessible")) \
                and r.get("n_answered"):
            extra = ""
            if r.get("n_inaccessible"):
                extra = (f" (not reached {r['n_inaccessible']}, reserve "
                         f"places used {r.get('n_reserves_used') or 0})")
            out.append(f"{_g(r['group'])}: {r['n_answered']} of "
                       f"{r['n_sampled']} places answered{extra}.")
    return out


def next_steps(report: dict, axis: str) -> list[str]:
    """ "What to do next", one line per group, from fixed templates."""
    if _all_thin(report, axis):
        return ["To compare the groups, add more sample places to every "
                "group (Plan mode, step Size)."]
    worst: dict[str, str] = {}
    rank = {RED: 3, AMBER: 2, UNINFORMATIVE: 1}
    for light in lights(report, axis):
        if rank.get(light.state, 0) > rank.get(worst.get(light.group), 0):
            worst[light.group] = light.state
    out = []
    for group, state in worst.items():
        if state == RED:
            out.append(f"Before relying on this dataset in {_g(group)}, check it "
                       "there by hand or add reference data.")
        elif state == AMBER:
            out.append(f"To find out whether the gap in {_g(group)} is real, "
                       "add more sample places there.")
        elif state == UNINFORMATIVE:
            out.append(f"To learn about {_g(group)}, add more sample places "
                       "there.")
    if not out:
        out.append("No action needed for these groups. Read the notes for "
                   "what this check does not cover.")
    return out
