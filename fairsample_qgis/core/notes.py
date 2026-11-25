# SPDX-License-Identifier: GPL-2.0-or-later
"""Notes on groups and places (ADR-17 route 4, UR-14). No Qt.

A note is free text attached to a group (a stratum label from the design
sidecar) or to a place (a ``unit_id`` from the design CSV). Notes are kept
in ``inputs/notes.json`` and never enter a computation: nothing here touches
the design, the sample or any number (invariant #18). A note cannot add or
edit a place; a place note is refused unless that place is already in the
design.
"""
from __future__ import annotations

import dataclasses
import json
import os
import pathlib

from . import results

GROUP = "group"
PLACE = "place"
KINDS = (GROUP, PLACE)


class NotesError(Exception):
    """A note was refused, or the notes file cannot be read or written."""


@dataclasses.dataclass(frozen=True)
class Note:
    kind: str
    key: str
    text: str


def notes_path(results_folder) -> pathlib.Path:
    """``<study>/inputs/notes.json`` for a study's ``outputs`` folder.

    A results folder that is not called ``outputs`` keeps its notes in its own
    ``inputs`` subfolder.
    """
    folder = pathlib.Path(results_folder)
    base = folder.parent if folder.name == "outputs" else folder
    return base / "inputs" / "notes.json"


def read(path) -> list[Note]:
    """All notes in the file; no file means no notes."""
    path = pathlib.Path(path)
    if not path.is_file():
        return []
    try:
        with open(path, encoding="utf-8-sig") as fh:
            rows = json.load(fh)
    except (OSError, ValueError) as exc:
        raise NotesError(f"Cannot read {path.name}: {exc}") from exc
    if not isinstance(rows, list):
        raise NotesError(f"{path.name} is not a list of notes")
    out = []
    for row in rows:
        try:
            out.append(Note(row["kind"], str(row["key"]), str(row["text"])))
        except (KeyError, TypeError) as exc:
            raise NotesError(f"{path.name} has a note without "
                             "kind, key or text") from exc
    return out


def write(path, notes) -> None:
    """Save notes as UTF-8 JSON (write to a temp file, then replace)."""
    path = pathlib.Path(path)
    rows = [dataclasses.asdict(n) for n in notes]
    tmp = path.with_name(path.name + ".tmp")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(rows, fh, indent=2, ensure_ascii=False)
        os.replace(tmp, path)
    except OSError as exc:
        raise NotesError(f"Could not save the notes: {exc}") from exc


def groups(res: results.Results) -> list[str]:
    """Group (stratum) labels of the design, in sidecar order."""
    side = results.read_design(res)
    return [str(s["stratum"]) for s in side.get("strata", [])
            if "stratum" in s]


def places(res: results.Results) -> list[int]:
    """``unit_id`` of every place in the design CSV."""
    return [row["unit_id"] for row in results.read_design_csv(res)
            if row.get("unit_id") not in (None, "")]


def check(res: results.Results, kind: str, key, text) -> Note:
    """A valid note, or ``NotesError`` in plain words."""
    if kind not in KINDS:
        raise NotesError("Choose whether the note is on a group or a place.")
    key = "" if key is None else str(key).strip()
    text = "" if text is None else str(text).strip()
    if not key:
        raise NotesError("Say which group." if kind == GROUP
                         else "Say which place (its unit_id).")
    if not text:
        raise NotesError("Write the note first.")
    if kind == GROUP:
        known = groups(res)
        if key not in known:
            raise NotesError(
                f"'{key}' is not a group of this design. "
                f"Groups: {', '.join(known) or 'none'}.")
        return Note(GROUP, key, text)
    try:
        unit = int(float(key))
    except ValueError:
        raise NotesError(f"'{key}' is not a place number (unit_id).") \
            from None
    if unit not in set(places(res)):
        raise NotesError(
            f"Place {unit} is not in this design. Notes cannot add places.")
    return Note(PLACE, str(unit), text)


def add(path, res: results.Results, kind: str, key, text) -> Note:
    """Check and save a note; one note per group or place (it is replaced)."""
    note = check(res, kind, key, text)
    kept = [n for n in read(path)
            if (n.kind, n.key) != (note.kind, note.key)]
    write(path, kept + [note])
    return note


def remove(path, kind: str, key) -> bool:
    """Delete the note on a group or place; False if there was none."""
    key = str(key)
    old = read(path)
    kept = [n for n in old if (n.kind, n.key) != (kind, key)]
    if len(kept) == len(old):
        return False
    write(path, kept)
    return True
