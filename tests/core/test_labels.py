# SPDX-License-Identifier: GPL-2.0-or-later
"""core/labels against the real library, tiny fixture data (no heavy run).

Run: python tests/core/test_labels.py (or pytest).
"""
import os
import pathlib
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import labels  # noqa: E402

SAMPLE = (pathlib.Path(__file__).resolve().parents[1]
          / "fixtures" / "out" / "testburg_design.csv")


def _write(text):
    d = tempfile.mkdtemp()
    p = os.path.join(d, "labels.csv")
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)
    return p


def _ids():
    import pandas as pd
    return pd.read_csv(SAMPLE)["unit_id"].tolist()


def test_ok_with_partial_labels():
    ids = _ids()
    p = _write("unit_id,map,reference\n" + f"{ids[0]},a,a\n")
    r = labels.load(p, SAMPLE)
    assert r.ok and r.n_tiles == len(ids) and r.n_missing == len(ids) - 1
    assert r.warnings and "no label yet" in r.warnings[0]


def test_missing_column():
    r = labels.load(_write("id,map\n1,a\n"), SAMPLE)
    assert not r.ok and "no 'unit_id' column" in r.message


def test_duplicates():
    i = _ids()[0]
    r = labels.load(_write(f"unit_id,map\n{i},a\n{i},b\n"), SAMPLE)
    assert not r.ok and "more than once" in r.message


def test_unknown_ids():
    r = labels.load(_write("unit_id,map\n999999,a\n"), SAMPLE)
    assert not r.ok and "do not belong to this sample" in r.message


def test_no_file_and_bad_sample():
    assert "Choose a labels file" in labels.load("", SAMPLE).message
    p = _write("unit_id\n1\n")
    r = labels.load(p, "nope.csv")
    assert not r.ok and "sample file could not be read" in r.message


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
    print("OK")
