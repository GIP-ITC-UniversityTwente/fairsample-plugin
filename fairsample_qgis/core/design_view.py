# SPDX-License-Identifier: GPL-2.0-or-later
"""Strata/allocation table of a design run, from the sidecar. No Qt.

Read from ``<name>_design.json`` (via ``core.results.read_design``); nothing
is recomputed (ADR-15). The sidecar does not carry a design effect, so none
is shown (``DesignSummary.design_effect`` stays ``None``, without a note: it
is nothing the user can act on). If a future library version writes one
(``design_effect`` at the top level), it is passed through as written.
Group names are shown in plain words (``groups.plain_stratum``).
"""
from __future__ import annotations

import dataclasses

import re

from . import groups

COLUMNS = ("Group", "Places (N)", "Sampled (n)", "Chance of selection (π)")
# The library's note on small groups (allocate.py), reworded; its numbers
# are kept as written.
_SMALL = re.compile(
    r"Smallest stratum has n_h=(\d+)\. At n_h=(\d+) a per-stratum accuracy "
    r"near ([\d.]+) carries a 95% CI of about \+/-(\d+) points")
DEFF_NOTE = ("The design effect is not stored with the design, so it is "
             "not shown here.")


@dataclasses.dataclass
class DesignSummary:
    rows: list[tuple]            # (stratum, N_h, n_h, pi_h) as written
    n_total: int | None
    method: str | None
    design_effect: float | None
    notes: list[str]


def _num(v):
    return v if isinstance(v, (int, float)) else None


def summarise(sidecar: dict) -> DesignSummary:
    rows = [(groups.plain_stratum(s.get("stratum")), s.get("N_h"),
             s.get("n_h"), s.get("pi_h"))
            for s in sidecar.get("strata") or []]
    deff = _num(sidecar.get("design_effect"))
    notes = [plain_note(str(n)) for n in sidecar.get("notes") or []]
    return DesignSummary(rows, sidecar.get("n_total"), sidecar.get("method"),
                         deff, notes)


def plain_note(note: str) -> str:
    """A library note in plain words where its wording is known; any other
    note is shown as written."""
    m = _SMALL.match(note)
    if not m:
        return note
    small, enough, acc, pts = m.groups()
    return (f"The smallest group has only {small} sampled places. Even with "
            f"{enough} places, a group's accuracy (near {float(acc):.0%}) is "
            f"only known to within about ±{pts} points, so with fewer it is "
            "not enough to say whether the map is fair to that group. Label "
            "more places, merge groups, or report those groups as \"too few "
            "places to tell\", not as low accuracy.")


def cell(value, col: int) -> str:
    """Plain text for one table cell; col 3 is π, shown as "1 in N" with
    the value itself (two significant digits, never rounded to 0)."""
    if value is None:
        return "-"
    if col == 3:
        if not isinstance(value, (int, float)) or value <= 0:
            return str(value)
        return f"1 in {round(1 / value):,} ({value:.2g})"
    if isinstance(value, int) and not isinstance(value, bool):
        return f"{value:,}"
    return str(value)
