# SPDX-License-Identifier: GPL-2.0-or-later
"""Labelling the sampled places one by one (M4). No Qt.

Only what the library consumes as a per-place class is handled here: the
Damage (``classification``) task reads ONE reference class per place from a
labels file. Buildings (``instance``) needs digitised building outlines and
Land cover (``semantic``) needs per-class area shares per place, so a one
class button list is the wrong model for them (UI_Design, "Field labelling").

Rules kept here:
* The visiting order is fixed: the design CSV sorted by ``unit_id``. Never
  random, never ordered by a result.
* Places cannot be added (#18): an unknown ``unit_id`` is refused.
* The class list is the study's own (``audit.classes``); never free text.
* "Can't tell" is not a class. The place is recorded as not labelled with the
  reason "can't tell", left out of the export and counted as 'skipped'. How
  the estimators treat such places waits on decision D5 / library PR-9.
* The map's own prediction is never read or shown here (blind labelling).
"""
from __future__ import annotations

import csv
import json
import os
from dataclasses import dataclass

import yaml

from . import audit_fields, study_file

SUPPORTED_TASK = "classification"
SKIP_REASON = "can't tell"
FILE_NAME = "labelling.json"
VERSION = 1


_translator = None


def set_translator(fn):
    """The GUI hands in its translate function (this module stays free of
    any GUI import); without one the English text is used."""
    global _translator
    _translator = fn


def tr(text):
    """English base string, translated when a translator is set."""
    return _translator(text) if _translator else text


class FieldLabelError(ValueError):
    """A refusal, worded for the person at the screen."""


@dataclass
class Counts:
    done: int
    skipped: int
    remaining: int
    total: int


# ---- what the study allows ------------------------------------------------
def unsupported_reason(task) -> str:
    """Plain reason this task has no one-class-per-place list, else ''."""
    if task == SUPPORTED_TASK:
        return ""
    if task == "instance":
        return tr("For Buildings the checked reference is the outlines of "
                  "the buildings you draw in each place, not a class. "
                  "Place-by-place class labels do not apply.")
    if task == "semantic":
        return tr("For Land cover you give a class to each of the points "
                  "in every place (the point grid), not one class per "
                  "place. Place-by-place class buttons do not apply.")
    return tr("This kind of check has no place-by-place labels.")


def study_classes(study_path) -> list:
    """The fixed class list: ``audit.classes``, else the keys of
    ``audit.class_values``. Empty when the study gives neither."""
    text, bad = study_file.read_text(study_path)
    if bad:
        return []
    try:
        audit = (yaml.safe_load(text) or {}).get("audit") or {}
    except yaml.YAMLError:
        return []
    classes = audit.get("classes")
    if not (isinstance(classes, list) and classes):
        cv = audit.get("class_values")
        classes = list(cv) if isinstance(cv, dict) else []
    out = []
    for c in classes:
        s = str(c).strip()
        if s and s not in out:
            out.append(s)
    return out


def labelling_path(study_path) -> str:
    return os.path.join(os.path.dirname(os.path.abspath(study_path)),
                        "inputs", FILE_NAME)


# ---- the fixed visiting order ---------------------------------------------
def _sort_key(uid: str):
    try:
        return (0, int(uid), "")
    except ValueError:
        return (1, 0, uid)


def visiting_order(design_csv) -> list:
    """``unit_id`` values (as text) of the design CSV, sorted by unit_id."""
    try:
        with open(design_csv, newline="", encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
    except FileNotFoundError:
        raise FieldLabelError(tr("The sample file was not found. Run the "
                                 "design first.")) from None
    except PermissionError:
        raise FieldLabelError(tr("The sample file is open in another "
                                 "program (often Excel). Close it and try "
                                 "again.")) from None
    ids = [(r.get("unit_id") or "").strip() for r in rows]
    if not ids or "" in ids:
        raise FieldLabelError(tr("The sample file has no usable 'unit_id' "
                                 "column."))
    if len(set(ids)) != len(ids):
        raise FieldLabelError(tr("The sample file lists a place more than "
                                 "once."))
    return sorted(ids, key=_sort_key)


# ---- progress --------------------------------------------------------------
class FieldLabels:
    def __init__(self, order, classes, path=None):
        self.order = list(order)
        self.classes = list(classes)
        self.path = path
        self.labels: dict = {}
        self.skipped: dict = {}
        self._known = set(self.order)

    # -- reading
    def _check_known(self, uid) -> str:
        uid = str(uid).strip()
        if uid not in self._known:
            raise FieldLabelError(tr(
                "Place %1 is not in the sample. Places cannot be added "
                "after the draw.").replace("%1", uid))
        return uid

    def status(self, uid) -> str:
        """'done', 'skipped' or 'open'."""
        uid = self._check_known(uid)
        if uid in self.labels:
            return "done"
        return "skipped" if uid in self.skipped else "open"

    def counts(self) -> Counts:
        d, s, n = len(self.labels), len(self.skipped), len(self.order)
        return Counts(d, s, n - d - s, n)

    def places_marked(self, status="skipped") -> str:
        """Place numbers (as in 'Place n of N') with this status, e.g.
        '3, 19'."""
        return ", ".join(str(i + 1) for i, u in enumerate(self.order)
                         if self.status(u) == status)

    def first_open(self, start=0):
        """Index of the first open place at or after ``start``, wrapping;
        None when nothing is open."""
        n = len(self.order)
        for k in range(n):
            i = (start + k) % n
            if self.order[i] not in self.labels \
                    and self.order[i] not in self.skipped:
                return i
        return None

    # -- changing (a place can be re-labelled, never added)
    def label(self, uid, cls):
        uid = self._check_known(uid)
        if cls not in self.classes:
            raise FieldLabelError(tr("'%1' is not one of this study's "
                                     "classes.").replace("%1", str(cls)))
        self.skipped.pop(uid, None)
        self.labels[uid] = cls

    def skip(self, uid, reason=SKIP_REASON):
        uid = self._check_known(uid)
        self.labels.pop(uid, None)
        self.skipped[uid] = reason

    def clear(self, uid):
        uid = self._check_known(uid)
        self.labels.pop(uid, None)
        self.skipped.pop(uid, None)

    # -- storage
    def save(self):
        if not self.path:
            raise FieldLabelError(tr("No place to save the labelling."))
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        data = {"version": VERSION, "labels": self.labels,
                "skipped": self.skipped}
        tmp = self.path + ".tmp"
        try:
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(data, fh, ensure_ascii=False, indent=1,
                          sort_keys=True)
            os.replace(tmp, self.path)
        except PermissionError:
            raise FieldLabelError(tr("The labelling file is open in another "
                                     "program. Close it and try again.")) \
                from None

    def load(self):
        if not self.path or not os.path.exists(self.path):
            return
        try:
            with open(self.path, encoding="utf-8") as fh:
                data = json.load(fh)
            labels = {str(k): str(v) for k, v in data["labels"].items()}
            skipped = {str(k): str(v) for k, v in data["skipped"].items()}
        except (OSError, ValueError, KeyError, AttributeError):
            raise FieldLabelError(tr(
                "The saved labelling could not be read. Move "
                "inputs/labelling.json out of the study folder to start "
                "again.")) from None
        unknown = (set(labels) | set(skipped)) - self._known
        if unknown:
            raise FieldLabelError(tr(
                "The saved labelling has places that are not in this "
                "sample (the design was probably drawn again). Move "
                "inputs/labelling.json out of the study folder to start "
                "again."))
        self.labels, self.skipped = labels, skipped


def open_session(study_path, design_csv) -> FieldLabels:
    """Build the session for a study: the fixed order, the study's classes,
    and any saved progress. Raises FieldLabelError with plain words."""
    task = audit_fields.read_task(study_path)
    why = unsupported_reason(task)
    if why:
        raise FieldLabelError(why)
    classes = study_classes(study_path)
    if len(classes) < 2:
        raise FieldLabelError(tr(
            "Give the list of classes first (at least two) under "
            "'Map and reference', then come back to label."))
    fl = FieldLabels(visiting_order(design_csv), classes,
                     labelling_path(study_path))
    fl.load()
    stale = sorted({c for c in fl.labels.values() if c not in classes})
    if stale:
        raise FieldLabelError(tr(
            "Some saved labels use classes that are no longer in the "
            "study's list: %1.").replace("%1", ", ".join(stale)))
    return fl


# ---- the completeness rule for Run check -----------------------------------
def check_ready(study_path) -> str:
    """'' when a Damage check may run, else the plain reason it may not.

    The check reads the labels file the study points at (``audit.labels``,
    set when the labels are saved on step 6 or loaded from elsewhere). When
    the places were labelled in FairSample, unfinished and "Can't tell"
    places are named first; the library itself also refuses any sampled
    place without both classes."""
    if audit_fields.read_task(study_path) != SUPPORTED_TASK:
        return ""
    text, bad = study_file.read_text(study_path)
    try:
        audit = {} if bad else (
            (yaml.safe_load(text) or {}).get("audit") or {})
    except yaml.YAMLError:
        audit = {}
    msgs = []
    from . import digitise
    csv_path, _side = digitise.design_paths(study_path)
    if csv_path and os.path.exists(csv_path) \
            and os.path.exists(labelling_path(study_path)):
        try:
            sess = open_session(study_path, csv_path)
            k = sess.counts()
        except FieldLabelError as exc:
            msgs.append(str(exc))
        else:
            if k.done and k.remaining:
                msgs.append(tr("%1 places have no class yet. Give every "
                               "place a class on the Label step.")
                            .replace("%1", str(k.remaining)))
            if k.done and k.skipped:
                msgs.append(tr(
                    "%1 places are marked \"Can't tell\" (place %2). How "
                    "they are treated waits on the method decision (D5), "
                    "so the check cannot run yet. Give them a class on the "
                    "Label step if you can now.")
                    .replace("%1", str(k.skipped))
                    .replace("%2", sess.places_marked()))
    labels = str(audit.get("labels") or "").strip()
    if not labels:
        msgs.append(tr("Save the labels file on the Label step (or load labels "
                       "made elsewhere) first. The check reads the classes "
                       "from it."))
    else:
        base = os.path.dirname(os.path.abspath(str(study_path)))
        if not os.path.exists(os.path.join(base, labels)):
            msgs.append(tr("The labels file could not be found: %1. Save "
                           "the labels on the Label step again.")
                        .replace("%1", labels))
    return " ".join(msgs)


# ---- export in the schema io.load_labels reads ----------------------------
def export_csv(fl: FieldLabels, study_path, out_path, map_labels=None) -> int:
    """Write ``unit_id`` plus the study's reference column, one row per
    labelled place (skipped places are left out), UTF-8. When ``map_labels``
    ({unit_id: class}) is given the map's column is written too; the map is
    never read here. Returns the number of rows."""
    cols = audit_fields.read_fields(study_path)
    ref_col, map_col = cols.ref_col, cols.map_col
    bad = [c for c in fl.labels.values() if c not in fl.classes]
    if bad:
        raise FieldLabelError(tr("Some labels are not in the class list."))
    rows = [(u, fl.labels[u]) for u in fl.order if u in fl.labels]
    if not rows:
        raise FieldLabelError(tr("Nothing is labelled yet."))
    header = ["unit_id", ref_col]
    if map_labels is not None:
        norm = {str(k): v for k, v in map_labels.items()}
        miss = [u for u, _ in rows if u not in norm]
        if miss:
            raise FieldLabelError(tr(
                "%1 labelled places have no map class: the map has nothing "
                "there (a map of building outlines, for example, leaves most "
                "ground empty). Choose what 'Ground the map leaves empty "
                "counts as', then save again.")
                .replace("%1", str(len(miss))))
        header.append(map_col)
    try:
        with open(out_path, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(header)
            for u, c in rows:
                w.writerow([u, c] + ([norm[u]] if map_labels is not None
                                     else []))
    except PermissionError:
        raise FieldLabelError(tr(
            "The labels file is open in another program (often Excel). "
            "Close it and save again.")) from None
    return len(rows)
