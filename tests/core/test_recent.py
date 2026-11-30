# SPDX-License-Identifier: GPL-2.0-or-later
"""core/recent (the start screen's recent studies) and new_study.study_name
(the name shown for an opened study).
Run: python tests/core/test_recent.py
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import new_study, recent  # noqa: E402


def test_newest_first_no_duplicates_at_most_five():
    items = []
    for i in range(7):
        items = recent.add(items, f"C:/s{i}/study.yaml", "plan", f"S{i}")
    assert [it["name"] for it in items] == ["S6", "S5", "S4", "S3", "S2"]
    items = recent.add(items, "c:/S4/study.yaml", "check", "S4 again")
    assert [it["name"] for it in items][:2] == ["S4 again", "S6"]
    assert len(items) == 5 and items[0]["mode"] == "check"


def test_round_trip_and_bad_text():
    items = recent.add([], "C:/a/study.yaml", "check", "A")
    assert recent.parse(recent.dump(items)) == items
    for bad in ("", None, "not json", "{}", '[{"path": "x", "mode": "?"}]'):
        assert recent.parse(bad) == []


def test_missing_files_are_not_shown():
    items = recent.add(recent.add([], "C:/gone/study.yaml", "plan", "Gone"),
                       "C:/here/study.yaml", "check", "Here")
    here = recent.existing(items, exists=lambda p: "here" in p)
    assert [it["name"] for it in here] == ["Here"]


def test_study_name_from_the_file_then_the_folder():
    d = tempfile.mkdtemp()
    res = new_study.create_study("Kigali 2027", os.path.join(d, "kigali_2027"),
                                 "SAM3")
    assert res.ok and new_study.study_name(res.path) == "Kigali 2027"
    folder = os.path.join(d, "juba")
    os.makedirs(folder)
    p = os.path.join(folder, "study.yaml")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("design: {task: instance}\n")
    assert new_study.study_name(p) == "juba"
    q = os.path.join(d, "kampala.yaml")
    with open(q, "w", encoding="utf-8") as fh:
        fh.write(": not yaml : [")
    assert new_study.study_name(q) == "kampala"
    assert new_study.study_name(os.path.join(d, "missing.yaml")) == "missing"


if __name__ == "__main__":
    n = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            n += 1
            print(f"ok {name}")
    print(f"{n} checks passed")
