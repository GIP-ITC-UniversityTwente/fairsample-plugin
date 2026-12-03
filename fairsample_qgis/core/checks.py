# SPDX-License-Identifier: GPL-2.0-or-later
"""Validate and Budget as plain Python: call the library, word the result
for a GIS specialist. No Qt, no statistics of our own.

Validation notes come from ``validate_config``. There is deliberately no
option to override a refusal (a non-probability design is refused, #19).
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field

from . import library

_LAST = object()   # budget(): look the last sample up
from .run_job import plain_error


@dataclass
class CheckOutcome:
    ok: bool = False
    title: str = ""
    lines: list = field(default_factory=list)
    note: str = ""      # budget: where the number of groups comes from

    @property
    def text(self):
        return "\n".join([self.title] + [f"- {x}" for x in self.lines])


def validate(path, load=None) -> CheckOutcome:
    """Load and validate the study file; ``ok`` only when nothing is refused."""
    load = load or library.load_and_validate
    try:
        _cfg, notes = load(path)
    except Exception as exc:  # noqa: BLE001 - the library's refusal text is plain
        return CheckOutcome(False, "The settings were refused.",
                            [plain_error(exc, "validation")])
    if not notes:
        return CheckOutcome(True, "The settings look fine. Nothing to fix.")
    return CheckOutcome(True, f"The settings can be used, with {len(notes)} "
                        f"thing{'s' if len(notes) != 1 else ''} to look at.",
                        list(notes))


def _pct(x) -> str:
    return f"{float(x) * 100:.3g}%"


def last_sample_groups(path):
    """``(n_groups, changed)`` of the study's last drawn sample (its sidecar
    lists the groups), or None when there is none. Reads files only."""
    from . import sample_summary
    ex = sample_summary.existing_design(path)
    if not ex.exists:
        return None
    try:
        with open(os.path.join(ex.folder, f"{ex.name}_design.json"),
                  encoding="utf-8") as fh:
            strata = json.load(fh).get("strata") or []
    except (OSError, ValueError, AttributeError):
        return None
    return (len(strata), ex.changed) if strata else None


def budget(path, load=None, table=None, last=_LAST) -> CheckOutcome:
    """How many places must be labelled, at several accuracy targets. The
    library works the numbers out; when a sample was drawn already, it is
    given that sample's real number of groups (the library's own guess
    counts group layers, not groups)."""
    load = load or library.load_and_validate
    table = table or library.budget_table
    if last is _LAST:
        last = last_sample_groups(path)
    try:
        cfg, _notes = load(path)
        n, assumed, rows, total, ctx = (table(cfg, last[0]) if last
                                        else table(cfg))
    except Exception as exc:  # noqa: BLE001
        return CheckOutcome(False, "The budget could not be worked out.",
                            [plain_error(exc, "budget")])
    lines = []
    for r in rows:
        lines.append(f"Accuracy known to within ±{_pct(r['halfwidth'])}: "
                     f"{int(r['n_per_stratum']):,} places per group, "
                     f"{int(r['total_labels']):,} in all")
    title = (f"To know the accuracy to within "
             f"±{_pct(ctx.target_halfwidth)}, plan on {total:,} places to "
             f"label ({n} groups).")
    note = ""
    if last and not assumed:
        note = (f"These numbers are an estimate based on the {n} groups of "
                "your last sample.")
        if last[1]:
            note += (" The settings changed since, so the numbers may change "
                     "when you draw the sample again.")
    elif assumed:
        note = (f"These numbers are an estimate: the number of groups ({n}) "
                "is a rough guess until the sample is drawn. It is often "
                "higher, because groups from different layers are combined.")
    if note:
        lines.append(note)
    return CheckOutcome(True, title, lines, note)
