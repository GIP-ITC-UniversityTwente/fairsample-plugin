# SPDX-License-Identifier: GPL-2.0-or-later
"""Step 5 (Sample): what is set in the study file and what is still missing,
in plain words. No Qt; reads the settings file only (no library call, no
statistics). Whether the library accepts the file is decided by Validate and
by the run itself; nothing here overrides a refusal (#19).
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field

import yaml

from . import groups, study_file

AUTO = "auto"
METHOD_TEXT = {"equal": "same number per group",
               "proportional": "in proportion to group size",
               "neyman": "optimal allocation",
               "priority": "some groups get more"}


@dataclass
class Item:
    label: str          # "Area", "Product", "Groups", "Size"
    ok: bool
    text: str           # what is set, or what is missing
    step: str = ""      # the step that fixes it


@dataclass
class Summary:
    items: list = field(default_factory=list)
    problem: str = ""   # the file itself cannot be read

    @property
    def missing(self) -> list:
        return [i for i in self.items if not i.ok]

    @property
    def ready(self) -> bool:
        return not self.problem and not self.missing

    @property
    def reason(self) -> str:
        """Plain reason the run is not possible yet, '' when ready."""
        if self.problem:
            return self.problem
        if not self.missing:
            return ""
        return "Still missing: " + "; ".join(
            f"{i.label.lower()} (step {i.step})" if i.step else i.label.lower()
            for i in self.missing) + "."


def _area(data) -> Item:
    aoi = data.get("aoi") or {}
    path = aoi.get("path")
    if not path:
        return Item("Area", False, "No area chosen yet.", "1")
    text = os.path.basename(str(path))
    if aoi.get("layer"):
        text += f" (layer {aoi['layer']})"
    if aoi.get("mask"):
        text += ", with places left out"
    return Item("Area", True, text)


def _product(data) -> Item:
    d = data.get("design") or {}
    target = d.get("audit_target")
    if not (isinstance(target, str) and target.strip()):
        return Item("Product", False,
                    "The map you are checking has no name yet.", "2")
    task = {"instance": "buildings", "semantic": "land cover",
            "classification": "damage"}.get(d.get("task"), d.get("task") or "")
    text = target.strip() + (f" ({task})" if task else "")
    if d.get("purpose") == "training":
        text += ", for training data"
    return Item("Product", True, text)


def _groups(data) -> Item:
    layers = (data.get("strata") or {}).get("layers") or {}
    design, report = [], []
    for name, spec in layers.items():
        if not isinstance(spec, dict):
            continue
        try:
            title = groups.entry(name).title
        except Exception:  # noqa: BLE001 - library missing or own layer
            title = str(name)
        (report if spec.get("role") == "report" else design).append(title)
    if not design:
        return Item("Groups", False,
                    "No way to split the area into groups yet.", "3")
    text = " x ".join(design)
    if report:
        text += f" (for results only: {', '.join(report)})"
    return Item("Groups", True, text)


def _size(data) -> Item:
    b = data.get("budget") or {}
    n = b.get("n_total", AUTO)
    if isinstance(n, float) and n == int(n):
        n = int(n)
    if n != AUTO and (isinstance(n, bool) or not isinstance(n, int)
                      or n <= 0):
        return Item("Size", False,
                    "The number of places is not a whole number above 0.", "4")
    how = METHOD_TEXT.get(b.get("method", "equal"), "")
    head = ("number of places worked out for you" if n == AUTO
            else f"{n:,} places")
    return Item("Size", True, head + (f", {how}" if how else ""))


def summarise(study_path) -> Summary:
    """The four settings, read from the study file."""
    if not study_path:
        return Summary(problem="Create or open a study first.")
    try:
        text, bad = study_file.read_text(study_path)
        if bad:
            return Summary(problem=bad)
        data = yaml.safe_load(text) or {}
        if not isinstance(data, dict):
            raise yaml.YAMLError("not a settings file")
    except (OSError, yaml.YAMLError):
        return Summary(problem="The study settings could not be read. "
                       "Open the settings file and check it.")
    return Summary(items=[_area(data), _product(data), _groups(data),
                          _size(data)])
