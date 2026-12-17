# SPDX-License-Identifier: GPL-2.0-or-later
"""Results for a partial reference (library PR-11): no lights. No Qt.

A ``_report.json`` with ``"reference_coverage": "partial"`` has no
``headline`` block, so ``core.lights`` cannot and must not draw lights from
it. This module reads its three parts as the library wrote them and fills
fixed sentences; nothing is recomputed:

1. where the reference is (``representation``): per group, the share of the
   area and the share of the places with the reference;
2. what it shows there (``descriptive``): omission and commission over the
   covered places, every row marked "not representative; not an estimate";
3. what is missing (``gap_plan``): the drawn sample split into places that
   already have the reference and places still to label.

Sentences are English, like the other core sentences (``core.lights``).
"""
from __future__ import annotations

import dataclasses
import math

from . import groups

PARTIAL = "partial"
NOT_AN_ESTIMATE = "not representative; not an estimate"


def is_partial(report) -> bool:
    return isinstance(report, dict) and \
        report.get("reference_coverage") == PARTIAL


def axes(report: dict) -> list[str]:
    return list((report.get("representation") or {}).keys())


def _num(v):
    """A finite number, else None (the library writes NaN for 0/0)."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    return None if math.isnan(v) or math.isinf(v) else v


def pct(v) -> str:
    """A share as whole percent text; '-' when there is none."""
    v = _num(v)
    return "-" if v is None else f"{int(round(100 * v))} %"


@dataclasses.dataclass
class WhereRow:
    group: str
    area_share: float | None     # share of the area's places in the group
    with_reference: int          # places of the group with the reference
    reference_share: float | None  # share of the places with the reference


@dataclasses.dataclass
class ShowsRow:
    group: str
    places: int
    omission: float | None
    commission: float | None
    label: str = NOT_AN_ESTIMATE


@dataclasses.dataclass
class GapRow:
    group: str
    sampled: int
    already_there: int
    to_label: int


def banner(report: dict) -> str:
    cov = report.get("coverage") or {}
    n, total = cov.get("n_covered_tiles", 0), cov.get("n_frame_tiles", 0)
    desc = str(cov.get("description") or "").strip()
    return (f"Not an audit. Your reference covers {n} of {total} places "
            f"({pct(cov.get('area_share'))} of the area)"
            + (f": {desc}" if desc else "")
            + ". It was collected where it was convenient, so it gives no "
            "lights. The numbers below describe those places only.")


def where_rows(report: dict, axis: str) -> list[WhereRow]:
    table = ((report.get("representation") or {}).get(axis) or {}) \
        .get("table") or []
    out = []
    for r in table:
        out.append(WhereRow(groups.plain_stratum(r.get("group")),
                            _num(r.get("pop_share")),
                            int(r.get("observed") or 0),
                            _num(r.get("obs_share"))))
    return out


def where_lines(report: dict, axis: str) -> list[str]:
    """The groups with no place that has the reference, named plainly."""
    summ = ((report.get("representation") or {}).get(axis) or {}) \
        .get("summary") or {}
    empty = [groups.plain_stratum(g) for g in summ.get("empty_strata") or []]
    if not empty:
        worst = summ.get("worst_represented_stratum")
        if worst is None:
            return []
        return ["Every group has some places with the reference. The group "
                "with the least reference for its size is "
                f"{groups.plain_stratum(worst)}."]
    return [f"No place with the reference lies in: {', '.join(empty)}. The "
            "reference says nothing about these groups."]


def shows_rows(report: dict, axis: str) -> list[ShowsRow]:
    desc = report.get("descriptive") or {}
    out = []
    for r in (desc.get("by_axis") or {}).get(axis) or []:
        out.append(ShowsRow(groups.plain_stratum(r.get("group")),
                            int(r.get("tiles") or 0),
                            _num(r.get("omission_FNR")),
                            _num(r.get("commission_FDR")),
                            str(r.get("label") or NOT_AN_ESTIMATE)))
    return out


def gap(report: dict) -> tuple[int, int, int]:
    """(to label, already there, sampled)."""
    g = report.get("gap_plan") or {}
    return (int(g.get("n_to_label") or 0),
            int(g.get("n_reference_already_there") or 0),
            int(g.get("n_sampled") or 0))


def to_label_ids(report: dict) -> list[str]:
    return [str(u) for u in
            (report.get("gap_plan") or {}).get("to_label_unit_ids") or []]


def gap_rows(report: dict, axis: str) -> list[GapRow]:
    rows = ((report.get("gap_plan") or {}).get("by_axis") or {}) \
        .get(axis) or []
    return [GapRow(groups.plain_stratum(r.get("group")),
                   int(r.get("sampled") or 0),
                   int(r.get("reference_already_there") or 0),
                   int(r.get("to_label") or 0)) for r in rows]


def gap_lines(report: dict) -> list[str]:
    todo, there, n = gap(report)
    if not todo:
        return [f"All {n} sampled places already have the reference. Set "
                "'Does your reference cover the whole area?' on the Product "
                "step to 'The whole area' and run the audit again."]
    return [f"{todo} of the {n} sampled places still need the reference "
            f"({there} already have it).",
            "Draw the buildings in those places in FairSample, then run the "
            "audit again. That gives a real audit, with lights per group."]
