# SPDX-License-Identifier: GPL-2.0-or-later
"""New study and the Area step: write the study folder and settings file,
then validate with the library. No Qt.

Defaults (design, budget) are read from the library's own template
(``fairsample.config.EXAMPLE``, what ``fairsample init`` prints), not copied
here. Only what the plugin asks for is written on top: the study name, the
map name (``design.audit_target``, required, invariant #7), a random seed and
the area. Strata and audit are left to the library defaults / later steps.

Local knowledge goes in before the draw as ``aoi.mask`` (the library KEEPS only
places inside it; several rows = inside any of them) with a required
reason (#18); nothing here adds tiles after the draw. The settings file is
rewritten as UTF-8 only after the library accepts it.
"""
from __future__ import annotations

import json
import os
import random
import re
import shutil
from dataclasses import dataclass, field

from . import library, map_reference, study_file

STUDY_FILE = "study.yaml"
NEEDS_NAME = "Give the study a name."
NEEDS_FOLDER = "Choose a folder for the study."
NEEDS_AOI = "Choose the area (a layer or a file) first."
NEEDS_REASON = ("Say why you only check this area (for example "
                "'built-up area 2020' or 'project districts'). The report "
                "lists it.")
_SIDECARS = (".shx", ".dbf", ".prj", ".cpg", ".qpj", ".sbn", ".sbx")


@dataclass
class Result:
    ok: bool = False
    message: str = ""
    notes: list = field(default_factory=list)   # library warnings
    path: str = ""                               # study.yaml
    validated: bool = False


def slug(name: str) -> str:
    s = re.sub(r"[^0-9a-z]+", "_", name.lower()).strip("_")
    return s or "study"


def default_folder(name: str, documents: str) -> str:
    return os.path.join(documents, "FairSample", slug(name))


def library_defaults() -> dict:
    """``design`` and ``budget`` sections of the library's own template."""
    import yaml
    from fairsample.config import EXAMPLE
    tpl = yaml.safe_load(EXAMPLE)
    return {k: dict(tpl[k]) for k in ("design", "budget") if k in tpl}


def new_seed(rng=None) -> int:
    return (rng or random).randint(1000, 9999)


def build_study(name: str, audit_target: str, rng=None, defaults=None) -> dict:
    data = dict(defaults if defaults is not None else library_defaults())
    design = dict(data.get("design") or {})
    design["audit_target"] = audit_target.strip()
    design["seed"] = new_seed(rng)
    out = {"aoi": {"name": name.strip()}, "design": design}
    if "budget" in data:
        out["budget"] = data["budget"]
    out["output"] = {"dir": "outputs", "name": slug(name)}
    return out


def _only_strata_missing(exc) -> bool:
    """True when the library's only complaint is that no groups (strata) are
    chosen yet. The Groups step (3) sets them, so that is not a fault of the
    area. (A library option to validate without strata would be cleaner.)"""
    probs = getattr(exc, "problems", None) or []
    return bool(probs) and all(
        p.key == "strata.layers" and p.severity == "error" for p in probs)


def _write_validated(study_path, data) -> Result:
    """Dump ``data`` as UTF-8, validate, move into place (only if accepted)."""
    import yaml
    study_dir = os.path.dirname(os.path.abspath(study_path))
    tmp = os.path.join(study_dir, ".fairsample_new.yaml")
    try:
        with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
            yaml.safe_dump(data, fh, sort_keys=False, allow_unicode=True)
        validated, notes = True, []
        try:
            _cfg, notes = library.load_and_validate(tmp)
        except Exception as exc:  # noqa: BLE001
            if not _only_strata_missing(exc):
                return Result(message="FairSample cannot use these "
                              f"settings: {map_reference.plain_problems(exc)}")
            validated = False   # groups come at step 3
        shutil.move(tmp, study_path)
    except PermissionError:
        return Result(message="The study file is open in another program. "
                      "Close it and try again.")
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return Result(ok=True, notes=list(notes), path=os.fspath(study_path),
                  validated=validated)


def create_study(name, folder, audit_target, rng=None, defaults=None) -> Result:
    """Make ``folder`` with ``study.yaml``, ``inputs/`` and ``outputs/``.

    The area comes next (``apply_area``): the library cannot validate a file
    without ``aoi.path``, so the first file is written unvalidated
    (``validated`` False)."""
    if not (name or "").strip():
        return Result(message=NEEDS_NAME)
    if not (folder or "").strip():
        return Result(message=NEEDS_FOLDER)
    if not (audit_target or "").strip():
        return Result(message=map_reference.NEEDS_TARGET)
    path = os.path.join(folder, STUDY_FILE)
    if os.path.exists(path):
        return Result(message=f"There is already a study in {folder}. "
                      "Open it, or choose another folder.")
    try:
        import yaml
        data = build_study(name, audit_target, rng, defaults)
        os.makedirs(os.path.join(folder, "inputs"), exist_ok=True)
        os.makedirs(os.path.join(folder, "outputs"), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            yaml.safe_dump(data, fh, sort_keys=False, allow_unicode=True)
    except OSError as exc:
        return Result(message="The study folder could not be created: "
                      f"{exc.strerror or exc}")
    return Result(ok=True, path=path, message=f"Study created in {folder}.")


def study_name(study_path) -> str:
    """The name shown for a study: ``aoi.name`` (the name given in New
    study), else the folder's name for a ``study.yaml``, else the file's
    name. Never fails: an unreadable file gives the fallback."""
    try:
        import yaml
        text, _bad = study_file.read_text(study_path)
        name = str(((yaml.safe_load(text) or {}).get("aoi") or {})
                   .get("name") or "").strip()
    except Exception:  # noqa: BLE001 - a name is never worth an error
        name = ""
    if name:
        return name
    p = os.path.abspath(str(study_path))
    if os.path.basename(p).lower() == STUDY_FILE:
        return os.path.basename(os.path.dirname(p))
    return os.path.splitext(os.path.basename(p))[0]


def split_source(source: str):
    """``'file.gpkg|layername=x'`` (a QGIS layer source) -> (file, layer)."""
    path, _, rest = (source or "").partition("|")
    layer = None
    for part in rest.split("|"):
        if part.startswith("layername="):
            layer = part[len("layername="):]
    return path, layer


@dataclass
class Mask:
    path: str                      # polygon file
    reason: str = ""               # required, listed in the report
    layer: str | None = None       # layer inside a multi-layer file


MASK_MERGED = "mask_merged.gpkg"   # inputs/: several masks, one file
MASK_SOURCES = "mask_sources.json"  # inputs/: the rows, to show again


@dataclass
class Area:
    aoi: str = ""                  # file path
    aoi_layer: str | None = None   # layer inside a multi-layer file
    mask: str = ""                 # one "only check inside" file (legacy)
    mask_description: str = ""
    masks: list = field(default_factory=list)   # list[Mask], one per reason
    copy: bool = True              # copy files into inputs/ (portable)

    def all_masks(self) -> list:
        out = list(self.masks)
        if self.mask:
            out.insert(0, Mask(self.mask, self.mask_description))
        return out


def check_area(a: Area) -> str:
    if not a.aoi:
        return NEEDS_AOI
    if not os.path.exists(a.aoi):
        return f"The area file could not be found: {a.aoi}"
    for m in a.all_masks():
        if not m.path or not os.path.exists(m.path):
            return ("The file for an area to keep could not be found: "
                    f"{m.path}")
        if not (m.reason or "").strip():
            return NEEDS_REASON
    return ""


def join_reasons(masks) -> str:
    """One description for ``aoi.mask_description`` (distinct, in order)."""
    seen = []
    for m in masks:
        r = " ".join((m.reason or "").split())
        if r and r not in seen:
            seen.append(r)
    return "; ".join(seen)


def read_area(study_path):
    """``(absolute path, layer name or None)`` of the saved area
    (``aoi.path`` / ``aoi.layer``), so the Area page can show it again;
    ``(None, None)`` when no area is saved or the file cannot be read."""
    import yaml
    study_dir = os.path.dirname(os.path.abspath(os.fspath(study_path)))
    try:
        text, bad = study_file.read_text(study_path)
        aoi = ((yaml.safe_load(text) or {}).get("aoi") or {}) if not bad \
            else {}
    except (OSError, yaml.YAMLError, AttributeError):
        return None, None
    p = str(aoi.get("path") or "").strip()
    if not p:
        return None, None
    return (os.path.normpath(os.path.join(study_dir, p)),
            str(aoi["layer"]) if aoi.get("layer") else None)


def read_masks(study_path) -> list:
    """The saved rows (absolute paths) so the Area page can show them again:
    from ``inputs/mask_sources.json`` when present, else the single
    ``aoi.mask`` + ``aoi.mask_description``."""
    import json
    import yaml
    study_path = os.fspath(study_path)
    study_dir = os.path.dirname(os.path.abspath(study_path))
    try:
        with open(os.path.join(study_dir, "inputs", MASK_SOURCES),
                  encoding="utf-8") as fh:
            rows = json.load(fh)
        out = [Mask(os.path.normpath(os.path.join(study_dir, r["path"])),
                    r.get("reason", ""), r.get("layer")) for r in rows]
        if out:
            return out
    except (OSError, ValueError, KeyError, TypeError):
        pass
    try:
        text, bad = study_file.read_text(study_path)
        aoi = (yaml.safe_load(text) or {}).get("aoi") or {} if not bad else {}
    except (OSError, yaml.YAMLError):
        return []
    if aoi.get("mask"):
        return [Mask(os.path.normpath(os.path.join(study_dir, aoi["mask"])),
                     aoi.get("mask_description") or "")]
    return []


def merge_masks(masks, dest) -> None:
    """Write all kept-area polygons to one GeoPackage ``dest`` with a ``reason``
    column per feature (traceable). Plain geometry I/O, no statistics; later
    masks are reprojected to the first one's CRS."""
    import geopandas as gpd
    import pandas as pd
    parts, crs = [], None
    for m in masks:
        gdf = gpd.read_file(m.path, layer=m.layer) if m.layer else (
            gpd.read_file(m.path))
        if gdf.crs is None:
            raise ValueError(f"{os.path.basename(m.path)} has no coordinate "
                             "system, so it cannot be combined.")
        if crs is None:
            crs = gdf.crs
        elif gdf.crs != crs:
            gdf = gdf.to_crs(crs)
        gdf = gdf[["geometry"]].copy()
        gdf["reason"] = " ".join(m.reason.split())
        parts.append(gdf)
    merged = gpd.GeoDataFrame(pd.concat(parts, ignore_index=True), crs=crs)
    if os.path.exists(dest):
        os.remove(dest)
    merged.to_file(dest, layer="mask", driver="GPKG")


def _inside(folder, path) -> bool:
    folder, path = os.path.abspath(folder), os.path.abspath(path)
    try:
        return os.path.commonpath([folder, path]) == folder
    except ValueError:  # other drive
        return False


def bring_in(study_dir, src, copy=True) -> str:
    """Path to write for ``src``, relative to the study: as is when it is in
    the study folder already or ``copy`` is False (link); else copied into
    ``inputs/`` (shapefile sidecars too)."""
    src = os.path.abspath(src)
    if _inside(study_dir, src) or not copy:
        return map_reference._path_for(study_dir, src)
    inputs = os.path.join(study_dir, "inputs")
    os.makedirs(inputs, exist_ok=True)
    dst = os.path.join(inputs, os.path.basename(src))
    shutil.copy2(src, dst)
    stem, ext = os.path.splitext(src)
    if ext.lower() == ".shp":
        for sc in _SIDECARS:
            for cand in (stem + sc, stem + sc.upper()):
                if os.path.exists(cand):
                    shutil.copy2(cand, os.path.join(
                        inputs, os.path.basename(cand)))
    return map_reference._path_for(study_dir, dst)


def _rel(study_dir, p):
    return map_reference._path_for(study_dir, p)


def apply_area(study_path, a: Area) -> Result:
    """Write the area (and optional mask) into the study, validate, save."""
    import yaml
    problem = check_area(a)
    if problem:
        return Result(message=problem)
    study_path = os.fspath(study_path)
    study_dir = os.path.dirname(os.path.abspath(study_path))
    try:
        text, bad = study_file.read_text(study_path)
        if bad:
            return Result(message=bad)
        data = yaml.safe_load(text) or {}
        aoi = dict(data.get("aoi") or {})
        aoi["path"] = bring_in(study_dir, a.aoi, a.copy)
        if a.aoi_layer:
            aoi["layer"] = a.aoi_layer
        else:
            aoi.pop("layer", None)
        masks = a.all_masks()
        inputs = os.path.join(study_dir, "inputs")
        merged = os.path.join(inputs, MASK_MERGED)
        sources = os.path.join(inputs, MASK_SOURCES)
        if masks:
            os.makedirs(inputs, exist_ok=True)
            rows = [{"path": bring_in(study_dir, m.path, a.copy),
                     "reason": " ".join(m.reason.split()), "layer": m.layer}
                    for m in masks]
            if len(masks) == 1 and not masks[0].layer:
                aoi["mask"] = rows[0]["path"]
                if os.path.exists(merged):
                    os.remove(merged)
            else:
                merge_masks(masks, merged)
                aoi["mask"] = _rel(study_dir, merged)
            aoi["mask_description"] = join_reasons(masks)
            with open(sources, "w", encoding="utf-8", newline="\n") as fh:
                json.dump(rows, fh, indent=1, ensure_ascii=False)
        else:
            aoi.pop("mask", None)
            aoi.pop("mask_description", None)
            for f in (merged, sources):
                if os.path.exists(f):
                    os.remove(f)
        data["aoi"] = aoi
    except ValueError as exc:
        return Result(message=str(exc))
    except (OSError, yaml.YAMLError) as exc:
        return Result(message="The study settings could not be read or the "
                      f"area copied: {map_reference.plain_problems(exc)}")
    res = _write_validated(study_path, data)
    if res.ok:
        res.message = "Area saved." if res.validated else (
            "Area saved. Choose the groups (step 3) before running.")
    return res
