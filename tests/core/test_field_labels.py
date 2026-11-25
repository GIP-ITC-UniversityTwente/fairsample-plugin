# SPDX-License-Identifier: GPL-2.0-or-later
"""core/field_labels: order, progress, refusals, export reloaded by the real
library through core/labels.load. Run: python tests/core/test_field_labels.py
"""
import os
import pathlib
import sys
import tempfile
import warnings

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import field_labels as fl  # noqa: E402
from fairsample_qgis.core import labels  # noqa: E402

SAMPLE = (pathlib.Path(__file__).resolve().parents[1]
          / "fixtures" / "out" / "testburg_design.csv")


def _study(task="classification", extra="classes: [none, minor, major]"):
    d = tempfile.mkdtemp()
    p = os.path.join(d, "study.yaml")
    with open(p, "w", encoding="utf-8") as f:
        f.write(f"design: {{task: {task}}}\naudit: {{{extra}}}\n")
    return p


def _raises(fn, *a):
    try:
        fn(*a)
    except fl.FieldLabelError as exc:
        return str(exc)
    raise AssertionError("no refusal")


def test_order_is_sorted_by_unit_id():
    order = fl.visiting_order(SAMPLE)
    assert order == sorted(order, key=int) and len(order) > 3


def test_unsupported_tasks_refuse_in_plain_words():
    for task in ("instance", "semantic"):
        msg = _raises(fl.open_session, _study(task), SAMPLE)
        assert "do not apply" in msg
    assert "at least two" in _raises(fl.open_session,
                                     _study(extra="x: 1"), SAMPLE)


def test_classes_from_class_values():
    s = _study(extra="class_values: {a: 1, b: 2}")
    assert fl.study_classes(s) == ["a", "b"]


def test_progress_counts_relabel_unknown_and_persist():
    s = _study()
    f = fl.open_session(s, SAMPLE)
    o = f.order
    assert f.counts() == fl.Counts(0, 0, len(o), len(o))
    f.label(o[0], "minor")
    f.skip(o[1])
    c = f.counts()
    assert (c.done, c.skipped, c.remaining) == (1, 1, len(o) - 2)
    f.label(o[1], "none")                    # skipped place re-labelled
    f.label(o[0], "major")                   # re-label
    assert f.counts().done == 2 and f.counts().skipped == 0
    assert "not in the sample" in _raises(f.label, "999999", "none")
    assert "classes" in _raises(f.label, o[2], "free text")
    assert f.first_open() == 2
    f.skip(o[2])
    f.save()
    g = fl.open_session(s, SAMPLE)
    assert g.labels == {o[0]: "major", o[1]: "none"}
    assert g.skipped == {o[2]: fl.SKIP_REASON}


def test_export_reloads_without_warnings():
    s = _study()
    f = fl.open_session(s, SAMPLE)
    o = f.order
    f.label(o[0], "minor")
    f.label(o[1], "major")
    f.skip(o[2])
    out = os.path.join(tempfile.mkdtemp(), "labels.csv")
    assert fl.export_csv(f, s, out, map_labels={u: "none" for u in o}) == 2
    with open(out, encoding="utf-8") as fh:
        text = fh.read()
    assert text.splitlines()[0] == "unit_id,ref_label,map_label"
    assert o[2] not in [r.split(",")[0] for r in text.splitlines()[1:]]
    r = labels.load(out, SAMPLE, label_cols=("map_label", "ref_label"))
    assert r.ok, r.message
    # tiles not labelled yet are the library's normal 'no label yet' note
    assert all("no label yet" in w for w in r.warnings), r.warnings
    assert not any("no column" in w for w in r.warnings)
    # every tile labelled: no warning at all
    for u in o:
        f.label(u, "none")
    fl.export_csv(f, s, out, map_labels={u: "none" for u in o})
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        r = labels.load(out, SAMPLE, label_cols=("map_label", "ref_label"))
    assert r.ok and r.warnings == [], r.warnings


def test_export_without_map_column_and_empty():
    s = _study()
    f = fl.open_session(s, SAMPLE)
    out = os.path.join(tempfile.mkdtemp(), "l.csv")
    assert "Nothing" in _raises(fl.export_csv, f, s, out)
    f.label(f.order[0], "none")
    fl.export_csv(f, s, out)
    assert open(out, encoding="utf-8").readline().strip() == \
        "unit_id,ref_label"
    assert "no map class" in _raises(fl.export_csv, f, s, out, {})


def test_stale_progress_refused():
    s = _study()
    f = fl.open_session(s, SAMPLE)
    f.label(f.order[0], "minor")
    f.save()
    with open(s, "w", encoding="utf-8") as fh:
        fh.write("design: {task: classification}\n"
                 "audit: {classes: [x, y]}\n")
    assert "no longer" in _raises(fl.open_session, s, SAMPLE)


if __name__ == "__main__":
    n = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            n += 1
            print("ok", name)
    print(f"ALL {n} PASSED")
