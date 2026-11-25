# SPDX-License-Identifier: GPL-2.0-or-later
"""Product step: what is being checked and why (``design.task``,
``design.purpose``, ``design.tile_size_m``, ``design.seed``). No Qt.

Allowed values for task and purpose are read from the library's own schema
(``fairsample.config.schema()``); the cards only choose among them. Nothing
here offers a non-probability selector (#19): purpose ``validation`` is the
default and the core-set selector is not reachable from the plugin.
``design.audit_target`` is required (#7) and is only touched when a name is
passed (plan mode); in Check mode the map name belongs to Map & reference.
Saved through ``new_study._write_validated`` (UTF-8, library-validated).
"""
from __future__ import annotations

import math
import random
import re
from dataclasses import dataclass

import yaml

from . import map_reference, new_study, study_file
from .i18n import tr_noop

# Card label -> library task value (UI_Design Step 2).
CARDS = ((tr_noop("Buildings"), "instance"), (tr_noop("Land cover"), "semantic"),
         (tr_noop("Damage"), "classification"))
PURPOSES = ((tr_noop("To check accuracy"), "validation"),
            (tr_noop("To collect training data"), "training"))
TILE_SIZES = ((tr_noop("Small"), 100), (tr_noop("Standard"), 250), (tr_noop("Large"), 500))
DEFAULT_TILE = 250
TRAINING_NOTE = (tr_noop("Results from a training sample can't be used to report "
                 "accuracy."))
NEEDS_TILE = tr_noop("Give the size of one place in metres (a number above 0).")


@dataclass
class DesignFields:
    task: str = "instance"
    purpose: str = "validation"
    tile_size_m: float = DEFAULT_TILE
    seed: int | None = None
    audit_target: str | None = None   # None: leave as it is (Check mode)
    # Advanced: what an unlisted map was made from. None leaves the file as
    # it is; [] removes the key.
    target_inputs: list | None = None


INPUTS_HINT = (tr_noop("Only fill this in if your map is not in the list. Say what "
               "it was made from (for example vhr_imagery or "
                       "google_open_buildings_v3). FairSample then warns if a group "
                       "layer was made from the same source. This can only add "
                       "warnings, never remove one."))


def parse_ids(text) -> list:
    """'a, b; c' (or a list) -> ['a', 'b', 'c']; blanks and repeats dropped.
    The library wants a list of non-empty names (``_is_id_list``)."""
    if isinstance(text, (list, tuple)):
        parts = [str(t) for t in text]
    else:
        parts = re.split(r"[,;\n]+", str(text or ""))
    out = []
    for t in parts:
        t = t.strip()
        if t and t not in out:
            out.append(t)
    return out


def allowed(key: str) -> list:
    """Allowed values for a ``design`` key, from the library schema."""
    from fairsample.config import schema
    return list(schema()["design"][key].get("allowed") or [])


def check_fields(f: DesignFields) -> str:
    """Plain-language problem, or '' when fine."""
    if f.task not in allowed("task") or f.task not in {v for _, v in CARDS}:
        return "Choose what the map shows (buildings, land cover or damage)."
    if f.purpose not in allowed("purpose"):
        return "Choose why you are sampling."
    try:
        size = float(f.tile_size_m)
    except (TypeError, ValueError):
        return NEEDS_TILE
    if not (size > 0 and math.isfinite(size)):
        return NEEDS_TILE
    if f.seed is not None and (isinstance(f.seed, bool)
                               or not isinstance(f.seed, int) or f.seed < 0):
        return "The random seed must be a whole number (0 or more)."
    if f.audit_target is not None and not f.audit_target.strip():
        return map_reference.NEEDS_TARGET
    if f.target_inputs is not None and parse_ids(f.target_inputs) != [
            str(t).strip() for t in f.target_inputs]:
        return "Give each source as a short name, one after the other."
    return ""


def new_seed(rng=None) -> int:
    """The dice button: a fresh 4-digit seed."""
    return new_study.new_seed(rng or random)


def _tile_value(size):
    size = float(size)
    return int(size) if size == int(size) else size


def read_fields(study_path) -> DesignFields:
    """Current values from the study file (the plugin's 250 m where the tile
    size is unset)."""
    f = DesignFields()
    text, bad = study_file.read_text(study_path)
    if bad:
        return f
    design = (yaml.safe_load(text) or {}).get("design") or {}
    f.task = design.get("task", f.task)
    f.purpose = design.get("purpose", f.purpose)
    f.tile_size_m = design.get("tile_size_m", f.tile_size_m)
    f.seed = design.get("seed")
    f.audit_target = design.get("audit_target")
    ids = design.get("audit_target_inputs")
    f.target_inputs = [str(t) for t in ids] if isinstance(ids, list) else []
    return f


def apply_fields(study_path, f: DesignFields) -> new_study.Result:
    """Write the fields into ``design``, validate with the library, save."""
    problem = check_fields(f)
    if problem:
        return new_study.Result(message=problem)
    study_path = str(study_path)
    try:
        text, bad = study_file.read_text(study_path)
        if bad:
            return new_study.Result(message=bad)
        data = yaml.safe_load(text) or {}
    except (OSError, yaml.YAMLError) as exc:
        return new_study.Result(
            message="The study settings could not be read: "
            f"{map_reference.plain_problems(exc)}")
    design = dict(data.get("design") or {})
    design["task"] = f.task
    design["purpose"] = f.purpose
    design["tile_size_m"] = _tile_value(f.tile_size_m)
    if f.seed is not None:
        design["seed"] = f.seed
    if f.audit_target is not None:
        design["audit_target"] = f.audit_target.strip()
    if f.target_inputs is not None:
        ids = parse_ids(f.target_inputs)
        if ids:
            design["audit_target_inputs"] = ids
        else:
            design.pop("audit_target_inputs", None)
    if not str(design.get("audit_target") or "").strip():
        return new_study.Result(message=map_reference.NEEDS_TARGET)
    data["design"] = design
    res = new_study._write_validated(study_path, data)
    if res.ok:
        res.message = "Product saved."
    return res
