# SPDX-License-Identifier: GPL-2.0-or-later
"""Check mode, step "Map & reference": write the map, reference and
audit_target fields into the study file and validate it with the library.
No Qt.

Field mapping: map -> ``audit.predicted``,
reference -> ``audit.reference``, report name -> ``design.audit_target``
(required). The optional confidence filter saves a subset of
the map layer under ``inputs/`` next to the study file. Nothing is computed
here; the library validates. The file is rewritten as UTF-8 (comments in
the old file are not kept).
"""
from __future__ import annotations

import os
import shutil
from dataclasses import dataclass, field

from . import library, study_file

NEEDS_TARGET = ("Give the dataset a name (for example 'SAM3 roofs Kigali'). "
                "The report uses it, and FairSample needs it to check "
                "whether the dataset and the groups share the same data.")


@dataclass
class MapReference:
    predicted: str = ""
    reference: str = ""
    audit_target: str = ""
    confidence_field: str = ""
    confidence_min: float | None = None
    #: The reference is made in FairSample on step 6 (labels, or drawn
    #: outlines), not chosen as a file here.
    label_here: bool = False
    #: Land cover and Damage: the map's classes (``map_classes.MapClass``
    #: rows); None leaves the saved ones as they are.
    classes: list | None = None
    #: The map stores its classes as numbers (raster, number field).
    values_needed: bool = False
    #: A vector map's field with the class ('' for a raster).
    class_field: str = ""
    #: Buildings with a reference file: how complete it is
    #: (``reference_coverage.Coverage``); None leaves the saved one.
    coverage: object = None


@dataclass
class ApplyResult:
    ok: bool = False
    message: str = ""
    notes: list = field(default_factory=list)   # library warnings
    path: str = ""
    filtered: tuple | None = None               # (kept, total)


def check_inputs(mr: MapReference) -> str:
    """First missing input in plain words, or '' if complete."""
    if not mr.predicted:
        return "Choose the dataset you want to audit."
    if not mr.reference and not mr.label_here:
        return "Choose your checked reference data."
    files = [("dataset", mr.predicted)]
    if not mr.label_here:
        files.append(("reference", mr.reference))
    for what, p in files:
        if not os.path.exists(p):
            return f"The {what} file could not be found: {p}"
    if mr.coverage is not None and not mr.label_here:
        from . import reference_coverage
        problem = reference_coverage.check(mr.coverage)
        if problem:
            return problem
    if not mr.audit_target.strip():
        return NEEDS_TARGET
    if mr.confidence_field and mr.confidence_min is None:
        return "Enter the lowest confidence to keep, or clear the field."
    if mr.classes is not None:
        from . import map_classes
        if not mr.values_needed and not mr.class_field:
            return "Choose the field with the dataset's class."
        return map_classes.check(mr.classes, mr.values_needed)
    return ""


def _path_for(study_dir, p):
    try:
        return os.path.relpath(p, study_dir).replace("\\", "/")
    except ValueError:  # other drive
        return os.path.abspath(p).replace("\\", "/")


def is_drawn_reference(study_dir, path) -> bool:
    """Is ``path`` the outlines drawn in FairSample (step 6, Buildings)?"""
    from .digitise import REF_REL
    if not path:
        return False
    p = path if os.path.isabs(path) else os.path.join(study_dir, path)
    own = os.path.join(study_dir, *REF_REL.split("/"))
    return os.path.normcase(os.path.normpath(p)) == \
        os.path.normcase(os.path.normpath(own))


def build_fields(data: dict, mr: MapReference, predicted_path=None,
                 study_dir=".") -> dict:
    """Return a copy of the study dict with the three fields set; other
    ``audit:`` keys (classes, thresholds) are kept."""
    out = dict(data or {})
    design = dict(out.get("design") or {})
    design["audit_target"] = mr.audit_target.strip()
    audit = dict(out.get("audit") or {})
    audit["predicted"] = _path_for(study_dir, predicted_path or mr.predicted)
    if not mr.label_here:
        audit["reference"] = _path_for(study_dir, mr.reference)
    elif is_drawn_reference(study_dir, mr.reference):
        # outlines drawn in FairSample: keep them as the reference
        audit["reference"] = _path_for(study_dir, mr.reference)
    else:
        # made at step 6: no file of its own here (Damage and Land cover
        # use audit.labels; Buildings get the drawn outlines at step 6)
        audit.pop("reference", None)
    from . import field_labels, reference_coverage
    if mr.label_here:
        # drawn here or labelled at the places: complete by construction
        audit = reference_coverage.build(audit, None)
    elif mr.coverage is not None:
        audit = reference_coverage.build(
            audit, mr.coverage, study_dir,
            own_labels=os.path.join(study_dir, "inputs",
                                    field_labels.LABELS_NAME))
    if mr.classes is not None:
        from . import map_classes
        audit = map_classes.apply(audit, mr.classes, mr.values_needed)
    out["design"], out["audit"] = design, audit
    return out


def read_saved(study_path) -> MapReference:
    """What the study file already holds: ``audit.predicted`` and
    ``audit.reference`` (as full paths, resolved against the study folder)
    and ``design.audit_target``. Empty fields when the file cannot be read.
    The confidence filter is not stored (its result is the saved map)."""
    import yaml
    try:
        text, bad = study_file.read_text(study_path)
        data = None if bad else (yaml.safe_load(text) or {})
    except (OSError, yaml.YAMLError):
        data = None
    if not isinstance(data, dict):
        return MapReference()
    design = data.get("design") if isinstance(data.get("design"), dict) \
        else {}
    audit = data.get("audit") if isinstance(data.get("audit"), dict) else {}
    base = os.path.dirname(os.path.abspath(os.fspath(study_path)))

    def full(p):
        if not isinstance(p, str) or not p.strip():
            return ""
        return os.path.normpath(os.path.join(base, p.strip()))

    from . import reference_coverage
    target = design.get("audit_target")
    ref = full(audit.get("reference"))
    return MapReference(full(audit.get("predicted")), ref,
                        target if isinstance(target, str) else "",
                        label_here=not ref or is_drawn_reference(base, ref),
                        coverage=reference_coverage.from_audit(audit, base))


GROUPS_KEY = "strata.layers"
GROUPS_LATER = " Choose the groups (step 3) before running."


def _is_groups_missing(p) -> bool:
    return p.key == GROUPS_KEY and p.severity == "error"


def only_groups_missing(exc) -> bool:
    """True when the library's only complaint is that no groups (strata) are
    chosen yet. The Groups step (3) sets them, so that is not a fault of the
    step being saved. (A library option to validate without strata would be
    cleaner.)"""
    probs = getattr(exc, "problems", None) or []
    return bool(probs) and all(_is_groups_missing(p) for p in probs)


def plain_problems(exc: BaseException, groups_later=False) -> str:
    """The library's problems in one line. ``groups_later``: leave out the
    'no groups yet' problem, which the Groups step (3) solves, so a page
    before step 3 names only its own faults."""
    probs = getattr(exc, "problems", None)
    if probs and groups_later:
        probs = [p for p in probs if not _is_groups_missing(p)] or probs
    if probs:
        parts = []
        for p in probs:
            txt = p.message
            if p.hint:
                txt += f" ({p.hint})"
            parts.append(txt)
        return " ".join(parts)
    if isinstance(exc, FileNotFoundError):
        return f"A file could not be found: {exc.filename or exc}"
    return str(exc).strip() or type(exc).__name__


def apply(study_path, mr: MapReference, filter_fn=None) -> ApplyResult:
    """Validate and, only if the library accepts it, save to ``study_path``.
    Slow for big layers when a confidence filter is set: run in a task."""
    import yaml
    problem = check_inputs(mr)
    if problem:
        return ApplyResult(message=problem)
    study_path = os.fspath(study_path)
    study_dir = os.path.dirname(os.path.abspath(study_path))
    try:
        text, bad = study_file.read_text(study_path)
        if bad:
            return ApplyResult(message=bad)
        data = yaml.safe_load(text) or {}
    except (OSError, yaml.YAMLError) as exc:
        return ApplyResult(message="The study settings could not be read: "
                           f"{plain_problems(exc)}")
    pred, filtered = mr.predicted, None
    if mr.confidence_field:
        filter_fn = filter_fn or library.filter_by_confidence
        stem = os.path.splitext(os.path.basename(mr.predicted))[0]
        dst = os.path.join(study_dir, "inputs",
                           f"{stem}_conf{mr.confidence_min:g}.gpkg")
        try:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            filtered = filter_fn(mr.predicted, dst, mr.confidence_field,
                                 mr.confidence_min)
        except KeyError:
            return ApplyResult(message=f"The dataset has no column called "
                               f"'{mr.confidence_field}'. Check the spelling.")
        except Exception as exc:  # noqa: BLE001
            return ApplyResult(message="The confidence filter failed: "
                               f"{plain_problems(exc)}")
        if not filtered[0]:
            return ApplyResult(message="No predictions have a confidence of "
                               f"{mr.confidence_min:g} or more. Lower the "
                               "limit.")
        pred = dst
    new = build_fields(data, mr, pred, study_dir)
    tmp = os.path.join(study_dir, ".fairsample_check.yaml")
    try:
        with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
            yaml.safe_dump(new, fh, sort_keys=False, allow_unicode=True)
        validated = True
        try:
            _cfg, notes = library.load_and_validate(tmp)
        except Exception as exc:  # noqa: BLE001
            if not only_groups_missing(exc):
                return ApplyResult(message="FairSample cannot use these "
                                   "settings: "
                                   f"{plain_problems(exc, groups_later=True)}")
            validated, notes = False, []    # groups come at step 3
        shutil.move(tmp, study_path)
    except PermissionError:
        return ApplyResult(message="The study file is open in another "
                           "program. Close it and try again.")
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    if mr.classes is not None and mr.class_field:
        from . import map_values as mv
        src = mv.read_source(study_path)
        src.field = mr.class_field
        try:
            mv.save_source(study_path, src)
        except mv.FieldLabelError as exc:
            return ApplyResult(message=str(exc))
    notes = list(notes)
    aoi = str((new.get("aoi") or {}).get("path") or "").strip()
    if mr.classes is not None and aoi:
        # Land cover and Damage: a place outside the map has no map class
        from . import map_classes
        gap = map_classes.coverage_note(
            pred, aoi if os.path.isabs(aoi) else os.path.join(study_dir, aoi))
        if gap:
            notes.insert(0, gap)
    msg = "Dataset and reference saved."
    if not validated:
        msg += GROUPS_LATER
    if filtered:
        msg += (f" Kept {filtered[0]} of {filtered[1]} predictions with "
                f"confidence {mr.confidence_min:g} or more; mention this "
                "when you share the report.")
    return ApplyResult(ok=True, message=msg, notes=notes,
                       path=study_path, filtered=filtered)
