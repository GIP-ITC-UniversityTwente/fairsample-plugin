# SPDX-License-Identifier: GPL-2.0-or-later
"""Validate and Budget as plain Python: call the library, word the result
for a GIS specialist. No Qt, no statistics of our own.

Validation notes come from ``validate_config``. There is deliberately no
option to override a refusal (a non-probability design is refused, #19).
"""
from __future__ import annotations

from dataclasses import dataclass, field

from . import library
from .run_job import plain_error


@dataclass
class CheckOutcome:
    ok: bool = False
    title: str = ""
    lines: list = field(default_factory=list)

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


def budget(path, load=None, table=None) -> CheckOutcome:
    """How many places must be labelled, at several precision targets."""
    load = load or library.load_and_validate
    table = table or library.budget_table
    try:
        cfg, _notes = load(path)
        n, assumed, rows, total, ctx = table(cfg)
    except Exception as exc:  # noqa: BLE001
        return CheckOutcome(False, "The budget could not be worked out.",
                            [plain_error(exc, "budget")])
    lines = []
    for r in rows:
        lines.append(f"+/-{r['halfwidth']:.1%} precision: "
                     f"{int(r['n_per_stratum']):,} places per group, "
                     f"{int(r['total_labels']):,} in all")
    title = (f"At your target of +/-{ctx.target_halfwidth:.0%}, plan on "
             f"{total:,} places to label ({n} groups).")
    if assumed:
        lines.append(f"The number of groups ({n}) is an estimate from the "
                     "settings; the real count is known once the sample "
                     "is drawn.")
    return CheckOutcome(True, title, lines)
