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

from . import groups

COLUMNS = ("Group", "Places (N)", "Sampled (n)", "Chance of selection (π)")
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
    notes = [str(n) for n in sidecar.get("notes") or []]
    return DesignSummary(rows, sidecar.get("n_total"), sidecar.get("method"),
                         deff, notes)


def cell(value, col: int) -> str:
    """Plain text for one table cell; col 3 is π."""
    if value is None:
        return "–"
    if col == 3:
        return f"{value:.3f}"
    return str(value)
