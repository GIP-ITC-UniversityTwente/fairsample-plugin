# SPDX-License-Identifier: GPL-2.0-or-later
"""core/design_view against the fixture sidecar.

Run: python tests/core/test_design_view.py (or pytest).
"""
import os
import pathlib
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import design_view, results  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "fixtures" / "out"
SIDECAR = results.read_design(results.locate(OUT))


def test_rows_come_from_sidecar():
    s = design_view.summarise(SIDECAR)
    assert s.rows == [(h["stratum"], h["N_h"], h["n_h"], h["pi_h"])
                      for h in SIDECAR["strata"]]
    assert len(s.rows) == 3 and s.rows[0][:3] == ("empty", 18, 10)
    assert s.n_total == 30 and s.method == "lpm"


def test_no_design_effect_is_noted_not_computed():
    s = design_view.summarise(SIDECAR)
    assert s.design_effect is None
    assert design_view.DEFF_NOTE not in s.notes   # nothing to act on


def test_design_effect_passed_through_if_present():
    s = design_view.summarise({**SIDECAR, "design_effect": 1.17})
    assert s.design_effect == 1.17
    assert design_view.DEFF_NOTE not in s.notes


def test_empty_and_cells():
    s = design_view.summarise({})
    assert s.rows == [] and s.n_total is None
    assert design_view.cell(None, 1) == "-"
    assert design_view.cell(0.5556, 3) == "1 in 2 (0.56)"
    assert design_view.cell(0.000295, 3) == "1 in 3,390 (0.0003)"
    assert design_view.cell(18, 1) == "18"
    assert design_view.cell(6785, 1) == "6,785"


def test_small_group_note_in_plain_words():
    lib = SIDECAR["notes"][0]
    assert lib.startswith("Smallest stratum has n_h=10")
    s = design_view.summarise(SIDECAR)
    note = s.notes[0]
    assert note.startswith("The smallest group has only 10 sampled places")
    assert "±16 points" in note and "85%" in note
    assert "n_h" not in note and "stratum" not in note and "CI" not in note
    assert design_view.plain_note("other note") == "other note"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("ok")
