# SPDX-License-Identifier: GPL-2.0-or-later
"""Step 5 (Sample): what is set in the study file and what is still missing,
in plain words. No Qt; reads the settings file only (no library call, no
statistics). Whether the library accepts the file is decided by Validate and
by the run itself; nothing here overrides a refusal.
"""
from __future__ import annotations

import json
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
        text += ", only inside the areas to keep"
    return Item("Area", True, text)


def _product(data) -> Item:
    d = data.get("design") or {}
    target = d.get("audit_target")
    if not (isinstance(target, str) and target.strip()):
        return Item("Product", False,
                    "The dataset you are auditing has no name yet.", "2")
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
        if spec.get("backend") == groups.OWN_BACKEND:
            title = f"your layer '{name}' by {spec.get('field', '?')}"
            (report if spec.get("role") == "report" else design).append(
                title)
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


# --- an existing sample for this study ------------------------------------
# Files the library writes for a design (config.run: gpkg, csv, sidecar json,
# and the GeoJSON when output.exports has it).
DESIGN_SUFFIXES = ("gpkg", "csv", "json", "geojson", "settings.json")
# The plugin's own record (``<name>_design.settings.json``, written after a
# run) of the study settings that decide which places are drawn. Settings
# that do not change the draw (aoi.name, design.audit_target and
# design.purpose, audit, output) are left out, so editing them is no reason
# to warn that the sample would change.
SETTINGS_TAIL = "design.settings.json"
# Written next to the design when it has reserve places (library PR-10):
# <name>_reserves.csv. Kept together with the design files.
EXTRA_TAILS = ("reserves.csv",)
_NOT_DRAW = {"aoi": ("name",), "design": ("audit_target", "purpose")}
# Fallback for a sample drawn before that record existed: the design keys the
# library writes to the sidecar's ``context``.
_CONTEXT_KEYS = ("tile_size_m", "task", "seed", "edge_rule",
                 "min_units_per_stratum", "assumed_accuracy",
                 "target_halfwidth")
# Files the library writes for the report of that design (report builder:
# <name>_report.json|html, plus the exports <name>_report_groups.csv and
# <name>_report_tiles.geojson). The user's own label files are not listed.
REPORT_TAILS = ("report.json", "report.html", "report_groups.csv",
                "report_tiles.geojson")
REPLACE_WARNING = ("The settings changed since this sample was drawn. "
                   "Drawing again makes a new sample; places already "
                   "labelled will not match it.")


class ArchiveError(Exception):
    """Plain message; nothing was renamed."""


@dataclass
class Existing:
    exists: bool = False
    changed: bool = False   # study.yaml is newer than the design
    name: str = ""
    folder: str = ""
    files: list = field(default_factory=list)   # design files found
    report_files: list = field(default_factory=list)   # report files found

    @property
    def needs_warning(self) -> bool:
        return self.exists and self.changed


def _output(study_path):
    try:
        text, bad = study_file.read_text(study_path)
        if bad:
            return None, None
        out = (yaml.safe_load(text) or {}).get("output") or {}
        name, folder = out.get("name"), out.get("dir", "outputs")
    except (OSError, yaml.YAMLError, AttributeError):
        return None, None
    if not (isinstance(name, str) and name.strip()):
        return None, None
    base = os.path.dirname(os.path.abspath(study_path))
    return name.strip(), os.path.normpath(os.path.join(base, str(folder)))


def existing_design(study_path) -> Existing:
    """Does ``<output.dir>/<name>_design.json`` and ``.gpkg`` exist, and is it
    older than the study file?  Reads files only."""
    if not study_path:
        return Existing()
    name, folder = _output(study_path)
    if not name:
        return Existing()
    files = [os.path.join(folder, f"{name}_design.{x}")
             for x in DESIGN_SUFFIXES]
    files += [os.path.join(folder, f"{name}_{t}") for t in EXTRA_TAILS]
    files = [f for f in files if os.path.isfile(f)]
    reports = [os.path.join(folder, f"{name}_{t}") for t in REPORT_TAILS]
    reports = [f for f in reports if os.path.isfile(f)]
    core = [os.path.join(folder, f"{name}_design.{x}") for x in ("json", "gpkg")]
    if not all(f in files for f in core):
        return Existing(name=name, folder=folder, files=files,
                        report_files=reports)
    try:
        newer = (os.path.getmtime(study_path)
                 > min(os.path.getmtime(f) for f in core))
    except OSError:
        newer = True
    changed = newer and _draw_changed(study_path, folder, name)
    return Existing(True, changed, name, folder, files, reports)


DRAW_CHANGED = ("The settings that decide which places are drawn changed "
                "since the sample was drawn, so the audit would use other "
                "places than the ones labelled. Change them back, or open "
                "the study in Plan mode, draw the new sample (Run design) "
                "and label it.")


def draw_guard(study_path) -> str:
    """Before Run check: '' when the check may run, else why not. The
    library draws the sample again from the settings; when they changed
    since the sample was drawn, it would draw other places than the ones
    labelled. Refuses only with the plugin's own record of the draw
    settings (exact); the sidecar fallback is a guess and only warns.
    Reads files only."""
    if not study_path:
        return ""
    ex = existing_design(study_path)
    record = os.path.join(ex.folder, f"{ex.name}_{SETTINGS_TAIL}")
    if not (ex.exists and os.path.isfile(record)):
        return ""
    return DRAW_CHANGED if ex.changed else ""


def draw_settings(study_path):
    """The study settings that decide which places are drawn (aoi, design,
    strata, budget, without the keys in ``_NOT_DRAW``), or None when the
    file cannot be read."""
    try:
        text, bad = study_file.read_text(study_path)
        data = None if bad else (yaml.safe_load(text) or {})
    except (OSError, yaml.YAMLError):
        return None
    if not isinstance(data, dict):
        return None
    out = {}
    for key in ("aoi", "design", "strata", "budget"):
        part = data.get(key)
        if isinstance(part, dict):
            part = {k: v for k, v in part.items()
                    if k not in _NOT_DRAW.get(key, ())}
        out[key] = part
    return out


def save_draw_settings(study_path, folder, name) -> bool:
    """After a run: record ``draw_settings`` next to the design as
    ``<name>_design.settings.json``. False (nothing written) on failure."""
    settings = draw_settings(study_path)
    if settings is None or not (folder and name):
        return False
    try:
        with open(os.path.join(folder, f"{name}_{SETTINGS_TAIL}"), "w",
                  encoding="utf-8") as fh:
            json.dump(settings, fh, indent=1, sort_keys=True, default=str)
    except OSError:
        return False
    return True


def _draw_changed(study_path, folder, name) -> bool:
    """Would drawing again give other places? Compares with the record saved
    after the run; without one, with what the library wrote to the sidecar.
    True when neither can be read (the safe answer: ask first)."""
    now = draw_settings(study_path)
    if now is None:
        return True
    try:
        with open(os.path.join(folder, f"{name}_{SETTINGS_TAIL}"),
                  encoding="utf-8") as fh:
            saved = json.load(fh)
        return json.loads(json.dumps(now, sort_keys=True, default=str)) \
            != saved
    except (OSError, ValueError):
        pass
    try:
        with open(os.path.join(folder, f"{name}_design.json"),
                  encoding="utf-8") as fh:
            side = json.load(fh)
        ctx = side["context"]
        design = now.get("design") or {}
        budget = now.get("budget") or {}
        layers = ((now.get("strata") or {}).get("layers") or {})
        if any(k in design and design[k] != ctx.get(k)
               for k in _CONTEXT_KEYS):
            return True
        n = budget.get("n_total")
        if isinstance(n, int) and n != side.get("n_total"):
            return True
        reserve = budget.get("reserve") or 0
        if reserve != ((side.get("reserve") or {}).get("share") or 0):
            return True
        # with reserve places the library draws each group in a random
        # order whatever ``select`` says; the sidecar method is then "srs"
        if not reserve and budget.get("select") \
                and budget["select"] != side.get("method"):
            return True
        versions = side.get("layer_versions") or {}
        if isinstance(layers, dict) and versions and \
                set(layers) != set(versions):
            return True
        return False
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return True


def existing_text(study_path) -> str:
    """One plain line about a sample already drawn for this study ('' when
    there is none): its name, groups and places (from the sidecar), and what
    Run design will do. Reads files only."""
    ex = existing_design(study_path)
    if not ex.exists:
        return ""
    sizes = ""
    try:
        with open(os.path.join(ex.folder, f"{ex.name}_design.json"),
                  encoding="utf-8") as fh:
            side = json.load(fh)
        strata = side.get("strata") or []
        n = side.get("n_total")
        if not isinstance(n, int) or isinstance(n, bool):
            n = sum(int(s.get("n_h", 0)) for s in strata)
        if strata and n:
            sizes = (f": {len(strata)} group{'s' if len(strata) != 1 else ''}"
                     f", {n:,} places")
            r = (side.get("reserve") or {}).get("n_reserves")
            if isinstance(r, int) and r > 0:
                sizes += f", {r:,} reserve places"
    except (OSError, ValueError, AttributeError, TypeError):
        pass
    text = f"A sample already exists ({ex.name}{sizes})."
    if ex.changed:
        return text + (" The settings changed since; Run design will ask "
                       "before replacing it.")
    return text + " Run design replaces it."


def archive_existing(study_path) -> str:
    """Rename every design and report file of the study to
    ``<name>_vN_design.<ext>`` / ``<name>_vN_report*.<ext>`` with the next N
    that is free for all of them (never overwrites). Returns the archive name
    ``<name>_vN``. All-or-nothing: on failure the renames done are undone and
    ArchiveError says why."""
    ex = existing_design(study_path)
    if not ex.files:
        raise ArchiveError("There is no existing sample to keep.")
    n = 1
    tails = ([f"design.{x}" for x in DESIGN_SUFFIXES] + list(EXTRA_TAILS)
             + list(REPORT_TAILS))
    while any(os.path.exists(os.path.join(ex.folder, f"{ex.name}_v{n}_{t}"))
              for t in tails):
        n += 1
    new = f"{ex.name}_v{n}"
    done = []
    try:
        for src in ex.files + ex.report_files:
            tail = os.path.basename(src)[len(ex.name) + 1:]
            dst = os.path.join(ex.folder, f"{new}_{tail}")
            os.rename(src, dst)
            done.append((src, dst))
    except OSError as exc:
        for src, dst in reversed(done):
            try:
                os.rename(dst, src)
            except OSError:
                pass
        what = os.path.basename(getattr(exc, "filename", "") or "")
        raise ArchiveError(
            "The old sample could not be kept"
            + (f" ({what} may be open in Excel or another program)"
               if isinstance(exc, PermissionError) and what else "")
            + ". Close it and try again. Nothing was changed.") from exc
    return new
