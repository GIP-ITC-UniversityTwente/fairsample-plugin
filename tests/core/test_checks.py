# SPDX-License-Identifier: GPL-2.0-or-later
"""core/checks on tests/fixtures/study.yaml (real library).

Run: python tests/core/test_checks.py (or pytest).
"""
import os
import pathlib
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import checks  # noqa: E402

STUDY = str(pathlib.Path(__file__).resolve().parents[1]
            / "fixtures" / "study.yaml")


def test_validate_fixture():
    out = checks.validate(STUDY)
    assert out.ok and out.title


def test_validate_refusal_is_not_ok():
    def load(path):
        raise ValueError("budget.select='coreset' is not a probability design")
    out = checks.validate("x", load=load)
    assert not out.ok and "coreset" in out.text


def test_budget_fixture():
    out = checks.budget(STUDY)
    assert out.ok, out.text
    # 2 bins + zero_label -> 3 groups; 0.15 half-width at 85% -> 22/group
    assert "3 groups" in out.title and "66" in out.title
    assert len(out.lines) >= 3


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v()
    print("ok")
