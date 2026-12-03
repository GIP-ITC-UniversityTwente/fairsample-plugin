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
    assert "precision" not in out.text and "Accuracy known" in out.text


def test_budget_uses_last_sample_groups():
    """The library's own guess counts group layers; a drawn sample gives
    the real number of groups, passed to the library's budget."""
    class Ctx:
        target_halfwidth = 0.1
    seen = []

    def table(cfg, n=None):
        seen.append(n)
        return (n or 2, n is None,
                [{"halfwidth": 0.1, "n_per_stratum": 49,
                  "total_labels": 49 * (n or 2)}], 49 * (n or 2), Ctx())
    load = lambda p: (None, [])  # noqa: E731
    out = checks.budget("x", load=load, table=table, last=(9, False))
    assert seen[-1] == 9 and "(9 groups)" in out.title, out.text
    assert "last sample" in out.note and "changed" not in out.note
    out = checks.budget("x", load=load, table=table, last=(9, True))
    assert "changed since" in out.note
    out = checks.budget("x", load=load, table=table, last=None)
    assert seen[-1] is None and "rough guess" in out.note
    # the fixture has a drawn sample: its groups are read from the sidecar
    got = checks.last_sample_groups(STUDY)
    assert got and got[0] > 0, got


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v()
    print("ok")
