# SPDX-License-Identifier: GPL-2.0-or-later
"""core/budget_fields: n_total, method, validate-then-save, estimate.

Run: python tests/core/test_budget_fields.py (or pytest).
"""
import os
import random
import sys
import tempfile

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import budget_fields as bf  # noqa: E402
from fairsample_qgis.core import library, new_study  # noqa: E402


def _study():
    folder = os.path.join(tempfile.mkdtemp(), "s")
    res = new_study.create_study("S", folder, "SAM3 roofs",
                                 rng=random.Random(1))
    assert res.ok, res.message
    return res.path


def _load(p):
    with open(p, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _fake(path, f):
    orig = library.load_and_validate
    library.load_and_validate = lambda p: (None, [])
    try:
        return bf.apply_fields(path, f)
    finally:
        library.load_and_validate = orig


def test_methods_from_schema_no_nonprobability():
    allowed = bf.allowed_methods()
    assert {v for v, _ in bf.METHOD_LABELS} <= set(allowed)
    assert "coreset" not in allowed
    with open(bf.__file__, encoding="utf-8") as fh:
        assert "coreset" not in fh.read()


def test_check_fields():
    assert bf.check_fields(bf.BudgetFields()) == ""
    assert bf.check_fields(bf.BudgetFields(n_total=800)) == ""
    for bad in (0, -3, 2.5, "lots", None, True):
        assert bf.check_fields(bf.BudgetFields(n_total=bad)) == bf.NEEDS_N
    assert bf.check_fields(bf.BudgetFields(method="coreset"))


def test_apply_and_read_roundtrip():
    p = _study()
    res = _fake(p, bf.BudgetFields(n_total=800, method="proportional"))
    assert res.ok, res.message
    b = _load(p)["budget"]
    assert (b["n_total"], b["method"]) == (800, "proportional")
    f = bf.read_fields(p)
    assert (f.n_total, f.method) == (800, "proportional")
    assert _fake(p, bf.BudgetFields()).ok
    assert bf.read_fields(p).n_total == "auto"


def test_refused_value_not_saved():
    p = _study()
    before = open(p, encoding="utf-8").read()
    res = bf.apply_fields(p, bf.BudgetFields(n_total=0))
    assert not res.ok and res.message == bf.NEEDS_N
    assert open(p, encoding="utf-8").read() == before


def test_priority_weights_untouched():
    p = _study()
    d = _load(p)
    d["budget"] = {"n_total": "auto", "method": "priority",
                   "priority": {"a": 2}}
    with open(p, "w", encoding="utf-8") as fh:
        yaml.safe_dump(d, fh)
    assert _fake(p, bf.BudgetFields(n_total=50, method="priority")).ok
    assert _load(p)["budget"]["priority"] == {"a": 2}


def test_hours_text():
    assert bf.hours_text(1176, 3) == "about 59 hours (7 team-days)"
    assert bf.hours_text(1, 3).endswith("(1 team-day)")
    assert bf.hours_text("x", 3) == ""
    assert bf.hours_text(0, 3) == ""


def test_estimate_marked_as_estimate():
    class Ctx:
        target_halfwidth = 0.1
    rows = [{"halfwidth": 0.1, "n_per_stratum": 49, "total_labels": 490}]
    # a guessed group count: one note, which says it is an estimate
    out = bf.estimate("x", load=lambda p: (None, []),
                      table=lambda cfg: (10, True, rows, 490, Ctx()))
    assert out.ok and "rough guess" in out.lines[-1]
    assert sum("estimate" in x for x in out.lines) == 1
    # no note from the budget: the general estimate note is added
    out = bf.estimate("x", load=lambda p: (None, []),
                      table=lambda cfg: (10, False, rows, 490, Ctx()))
    assert out.ok and out.lines[-1] == bf.ESTIMATE_NOTE
    bad = bf.estimate("x", load=lambda p: (_ for _ in ()).throw(
        ValueError("boom")))
    assert not bad.ok and bf.ESTIMATE_NOTE not in bad.lines


def test_advanced_defaults_from_schema_and_temp_bounds():
    assert bf.halfwidth_default() == 0.10
    assert bf.accuracy_default() == 0.85
    assert (bf.HALFWIDTH_MIN_PCT, bf.HALFWIDTH_MAX_PCT) == (5, 20)
    assert (bf.ACCURACY_MIN_PCT, bf.ACCURACY_MAX_PCT) == (50, 99)
    with open(bf.__file__, encoding="utf-8") as fh:
        assert fh.read().count("TEMPORARY") >= 2


def test_advanced_written_only_when_not_default():
    p = _study()
    f = bf.read_fields(p)
    assert (f.halfwidth, f.accuracy) == (0.10, 0.85)
    assert _fake(p, bf.BudgetFields(halfwidth=0.15, accuracy=0.7)).ok
    d = _load(p)["design"]
    assert d["target_halfwidth"] == 0.15 and d["assumed_accuracy"] == 0.7
    g = bf.read_fields(p)
    assert (g.halfwidth, g.accuracy) == (0.15, 0.7)
    # back to the default removes the keys; None leaves the file alone
    assert _fake(p, bf.BudgetFields(halfwidth=0.10)).ok
    d = _load(p)["design"]
    assert "target_halfwidth" not in d and d["assumed_accuracy"] == 0.7
    assert _fake(p, bf.BudgetFields(accuracy=0.85)).ok
    assert "assumed_accuracy" not in _load(p)["design"]
    # other design keys survive
    assert _load(p)["design"]["audit_target"] == "SAM3 roofs"


def test_advanced_refused_plainly_file_unchanged():
    p = _study()
    before = open(p, encoding="utf-8").read()
    for bad, msg in ((dict(halfwidth=0.01), bf.NEEDS_HALFWIDTH),
                     (dict(halfwidth=0.5), bf.NEEDS_HALFWIDTH),
                     (dict(halfwidth="x"), bf.NEEDS_HALFWIDTH),
                     (dict(accuracy=0.4), bf.NEEDS_ACCURACY),
                     (dict(accuracy=1.0), bf.NEEDS_ACCURACY),
                     (dict(accuracy=True), bf.NEEDS_ACCURACY)):
        res = bf.apply_fields(p, bf.BudgetFields(**bad))
        assert not res.ok and res.message == msg, bad
    assert open(p, encoding="utf-8").read() == before


def test_hints_are_honest():
    assert "never changes a measured value" in bf.HALFWIDTH_HINT
    assert "do not use it" in bf.ACCURACY_HINT
    assert "same split" in bf.NEYMAN_NOTE


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
