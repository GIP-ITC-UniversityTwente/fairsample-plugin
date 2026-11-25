# SPDX-License-Identifier: GPL-2.0-or-later
"""core/notes against the fixture design.

Run: python tests/core/test_notes.py (or pytest).
"""
import json
import os
import pathlib
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import notes, results  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "fixtures" / "out"
RES = results.locate(OUT)


def _refused(*args):
    try:
        notes.check(RES, *args)
    except notes.NotesError as exc:
        return str(exc)
    raise AssertionError("not refused")


def _path():
    return pathlib.Path(tempfile.mkdtemp()) / "inputs" / "notes.json"


def test_path_follows_outputs_folder():
    p = notes.notes_path(pathlib.Path("study") / "outputs")
    assert p.parts == ("study", "inputs", "notes.json")


def test_refusals():
    assert "Say which group" in _refused("group", "  ", "x")
    assert "Say which place" in _refused("place", "", "x")
    assert "Write the note" in _refused("group", "low", "  ")
    assert "not a group" in _refused("group", "nope", "x")
    assert "not in this design" in _refused("place", "999999", "x")
    assert "not a place number" in _refused("place", "abc", "x")
    assert "group or a place" in _refused("other", "low", "x")


def test_add_replace_remove_roundtrip():
    p = _path()
    uid = notes.places(RES)[0]
    notes.add(p, RES, "group", "low", " flooded in 2023 ")
    notes.add(p, RES, "place", str(uid), "gate locked")
    notes.add(p, RES, "group", "low", "second thoughts")
    got = notes.read(p)
    assert got == [notes.Note("place", str(uid), "gate locked"),
                   notes.Note("group", "low", "second thoughts")]
    assert json.loads(p.read_text(encoding="utf-8"))[0]["kind"] == "place"
    assert notes.remove(p, "group", "low")
    assert not notes.remove(p, "group", "low")
    assert len(notes.read(p)) == 1


def test_missing_and_bad_file():
    p = _path()
    assert notes.read(p) == []
    p.parent.mkdir(parents=True)
    p.write_text("{not json", encoding="utf-8")
    try:
        notes.read(p)
    except notes.NotesError:
        pass
    else:
        raise AssertionError("bad file accepted")


def test_notes_do_not_touch_the_design():
    before = (OUT / "testburg_design.csv").read_bytes()
    notes.add(_path(), RES, "group", "high", "x")
    assert (OUT / "testburg_design.csv").read_bytes() == before


if __name__ == "__main__":
    for _name, _fn in list(globals().items()):
        if _name.startswith("test_"):
            _fn()
    print("OK")
