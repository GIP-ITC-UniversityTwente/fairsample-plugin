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
    assert text.splitlines()[0] == "unit_id,ref_label,map_label,status"
    # the "Can't tell" place is written with no class and status cant_tell
    rows = {r.split(",")[0]: r.split(",") for r in text.splitlines()[1:]}
    assert rows[o[2]][1] == "" and rows[o[2]][3] == "cant_tell"
    assert rows[o[0]][3] == "done"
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
        "unit_id,ref_label,status"
    assert "no dataset class" in _raises(fl.export_csv, f, s, out, {})


def test_stale_progress_refused():
    s = _study()
    f = fl.open_session(s, SAMPLE)
    f.label(f.order[0], "minor")
    f.save()
    with open(s, "w", encoding="utf-8") as fh:
        fh.write("design: {task: classification}\n"
                 "audit: {classes: [x, y]}\n")
    assert "no longer" in _raises(fl.open_session, s, SAMPLE)


def _ready_study(labels_line=""):
    """A Damage study whose design is the testburg fixture."""
    d = tempfile.mkdtemp()
    p = os.path.join(d, "study.yaml")
    out = os.path.dirname(SAMPLE).replace("\\", "/")
    with open(p, "w", encoding="utf-8") as f:
        f.write("design: {task: classification}\n"
                f"output: {{dir: '{out}', name: testburg}}\n"
                "audit: {classes: [none, minor, major]%s}\n" % labels_line)
    return d, p


def test_check_ready_needs_labelling_or_a_file():
    d, p = _ready_study()
    why = fl.check_ready(p)
    assert "Label the sampled places on the Label step" in why, why
    # labels made elsewhere: that file must exist; the progress is not read
    d, p = _ready_study(", labels: field.csv")
    why = fl.check_ready(p)
    assert "could not be found" in why and "made elsewhere" in why, why
    open(os.path.join(d, "field.csv"), "w").close()
    assert fl.check_ready(p) == ""
    assert fl.write_for_check(p, map_labels=_no_map) == ""
    assert not os.path.exists(fl.labels_path(p))


def test_check_ready_names_unfinished_and_lets_cant_tell_through():
    d, p = _ready_study(", labels: inputs/labels.csv")
    s = fl.open_session(p, SAMPLE)
    s.label(s.order[0], "minor")
    s.skip(s.order[1])
    s.save()
    assert not fl.labels_finished(p)
    why = fl.check_ready(p)
    assert "Places with no class yet:" in why, why
    assert "Can't tell" not in why, why
    assert s.places_marked() == "2"
    assert s.places_marked(("open", "skipped")).startswith("2, 3")
    assert s.next_unfinished(0) == 1 and s.next_unfinished(1) == 2
    # every other place labelled; place 2 stays "Can't tell": may run
    for u in s.order[2:]:
        s.label(u, "none")
    s.save()
    assert fl.check_ready(p) == "" and fl.labels_finished(p)
    # every place "Can't tell": nothing to check
    for u in s.order:
        s.skip(u)
    s.save()
    assert "nothing to check" in fl.check_ready(p)
    assert not fl.labels_finished(p)


def _no_map(study, classes):
    raise fl.FieldLabelError("no map here")


def test_run_check_writes_the_labels_file_from_the_progress():
    d, p = _ready_study(", labels: inputs/labels.csv")
    s = fl.open_session(p, SAMPLE)
    for u in s.order:
        s.label(u, "none")
    s.save()

    def maps(study, classes):
        return {u: "minor" for u in s.order}, []
    assert fl.write_for_check(p, map_labels=maps) == ""
    with open(fl.labels_path(p), encoding="utf-8") as fh:
        rows = fh.read().splitlines()
    assert rows[0] == "unit_id,ref_label,map_label,status", rows[0]
    assert len(rows) == len(s.order) + 1
    # labelled again after that: the next Run check writes the new class
    s.label(s.order[0], "major")
    s.save()
    assert fl.write_for_check(p, map_labels=maps) == ""
    with open(fl.labels_path(p), encoding="utf-8") as fh:
        assert f"{s.order[0]},major,minor,done" in fh.read()
    # the map cannot be read: refused in plain words, never run on old data
    assert fl.write_for_check(p, map_labels=_no_map) == "no map here"

    def broken(study, classes):
        raise RuntimeError("disk")
    why = fl.write_for_check(p, map_labels=broken)
    assert "could not be read: disk" in why, why


def test_check_ready_ignores_other_tasks():
    p = _study(task="semantic")
    assert fl.check_ready(p) == ""


if __name__ == "__main__":
    n = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            n += 1
            print("ok", name)
    print(f"ALL {n} PASSED")
