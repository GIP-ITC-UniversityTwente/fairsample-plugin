# SPDX-License-Identifier: GPL-2.0-or-later
"""What the MAP says at each sampled place, read by the library. No Qt.

The labelled sample needs the map's value beside the labeller's:

* Damage (``classification``): one class per place, column ``map_label`` (or
  ``audit.map_label_col``), from ``fairsample.map_labels.map_labels``.
* Land cover (``semantic``): the map's class share per place, columns
  ``map_<class>`` in ``audit.classes`` order, rows summing to 1, from
  ``fairsample.map_labels.map_shares``.

The plugin never computes these numbers itself; it only gathers the inputs:
the sample (design CSV), the design's CRS and tile size (sidecar
``context``), the map file (``audit.predicted``), the class list, and how the
map holds its classes. A vector map needs the name of its class field (a
number field also needs ``audit.class_values``); a raster map needs
``audit.class_values`` (the pixel value of each class).

The library has no config key for the map's class field, so the plugin keeps
it, with the Damage rule (``centroid`` / ``majority``) and the class for
ground the map leaves empty (``outside``), in ``inputs/map_classes.json``.

The map is read only at export time, after the labelling: the labeller never
sees the map's answer (blind labelling).
"""
from __future__ import annotations

import json
import os
import re
import warnings
from dataclasses import asdict, dataclass

import yaml

from . import digitise, field_labels, study_file
from .field_labels import FieldLabelError, tr

FILE_REL = "inputs/map_classes.json"
RASTER_SUFFIXES = (".tif", ".tiff", ".vrt", ".img", ".jp2")
ASSIGN_RULES = ("centroid", "majority")


@dataclass
class MapSource:
    """How the map holds its classes. ``field`` is the class field of a
    vector map ('' for a raster). ``assign`` (Damage only): the class at the
    tile centre or the class covering most of the tile. ``outside``: the
    class for ground the map leaves empty ('' = refuse / leave empty)."""
    field: str = ""
    assign: str = "centroid"
    outside: str = ""


def source_path(study_path) -> str:
    return os.path.join(os.path.dirname(os.path.abspath(study_path)),
                        *FILE_REL.split("/"))


def read_source(study_path) -> MapSource:
    """The saved settings, or the defaults when none are saved."""
    try:
        with open(source_path(study_path), encoding="utf-8") as fh:
            d = json.load(fh) or {}
    except (OSError, ValueError):
        return MapSource()
    s = MapSource(field=str(d.get("field") or ""),
                  assign=str(d.get("assign") or "centroid"),
                  outside=str(d.get("outside") or ""))
    if s.assign not in ASSIGN_RULES:
        s.assign = "centroid"
    return s


def save_source(study_path, src: MapSource) -> None:
    if src.assign not in ASSIGN_RULES:
        raise FieldLabelError(tr("Choose how the dataset's class of a place is "
                                 "read."))
    p = source_path(study_path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    try:
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(asdict(src), fh, indent=2)
    except PermissionError:
        raise FieldLabelError(tr("The settings file is open in another "
                                 "program. Close it and try again.")) \
            from None


# ---- the study's map --------------------------------------------------------
def _audit(study_path) -> dict:
    text, bad = study_file.read_text(study_path)
    if bad:
        return {}
    try:
        return (yaml.safe_load(text) or {}).get("audit") or {}
    except yaml.YAMLError:
        return {}


def map_path(study_path) -> str:
    """The map file (``audit.predicted``) as an absolute path, or ''."""
    p = str(_audit(study_path).get("predicted") or "").strip()
    if not p:
        return ""
    if not os.path.isabs(p):
        p = os.path.join(os.path.dirname(os.path.abspath(study_path)), p)
    return os.path.normpath(p)


def is_raster(path) -> bool:
    return str(path).lower().endswith(RASTER_SUFFIXES)


def map_fields(path) -> list:
    """The attribute field names of a vector map ([] for a raster or a file
    that cannot be read)."""
    if not path or is_raster(path) or not os.path.exists(path):
        return []
    try:
        import pyogrio
        return [str(f) for f in pyogrio.read_info(path)["fields"]]
    except Exception:  # noqa: BLE001 - OGR raises many types
        return []


def _codes(study_path):
    cv = _audit(study_path).get("class_values")
    return {str(k): v for k, v in cv.items()} if isinstance(cv, dict) \
        else None


def _inputs(study_path, src: MapSource):
    """(sample, ctx, map path, kwargs for the library) or a plain refusal."""
    path = map_path(study_path)
    if not path:
        raise FieldLabelError(tr("Choose the dataset you want to audit first "
                                 "(under 'Dataset and reference')."))
    if not os.path.exists(path):
        raise FieldLabelError(tr("The dataset file could not be found: %1")
                              .replace("%1", path))
    codes = _codes(study_path)
    kw = {"codes": codes}
    if is_raster(path):
        if not codes:
            raise FieldLabelError(tr(
                "The dataset is a raster: give the dataset value of each class "
                "under 'Classes' on the Product step first."))
    else:
        if not src.field:
            raise FieldLabelError(tr("Choose the field with the dataset's "
                                     "class under 'Classes' on the Product "
                                     "step."))
        if src.field not in map_fields(path):
            raise FieldLabelError(tr("The dataset has no field '%1'. Choose the "
                                     "field that holds its class.")
                                  .replace("%1", src.field))
        kw["field"] = src.field
    csv_path, side = digitise.design_paths(study_path)
    if not csv_path or not os.path.exists(csv_path):
        raise FieldLabelError(tr("Run the design first to get the places "
                                 "to label."))
    crs, size = digitise.read_context(side)
    import pandas as pd
    from fairsample.context import DesignContext
    try:
        sample = pd.read_csv(csv_path, encoding="utf-8-sig")
    except (OSError, ValueError):
        raise FieldLabelError(tr("The sample file could not be read. Run "
                                 "the design again.")) from None
    res_csv = field_labels.reserves_csv(csv_path)
    if os.path.isfile(res_csv) and field_labels._sidecar_reserves(csv_path):
        # reserve places may be labelled too
        try:
            res = pd.read_csv(res_csv, encoding="utf-8-sig")
        except (OSError, ValueError):
            raise FieldLabelError(tr("The reserve places file could not be "
                                     "read. Run the design again.")) from None
        cols = [c for c in sample.columns if c in res.columns]
        sample = pd.concat([sample, res[cols]], ignore_index=True)
    sample["unit_id"] = sample["unit_id"].astype(str).str.strip()
    ctx = DesignContext(tile_size_m=size, crs=crs)
    return sample, ctx, path, kw


def _plain(exc) -> str:
    text = str(exc).strip()
    m = re.search(r"(\d+) sampled place\(s\) ha\w* no map pixels"
                  r"(?:, e\.g\. unit_id \[([^\]]*)\])?", text)
    if m:   # the map does not reach these places (library wording)
        ids = (m.group(2) or "").replace("'", "").strip()
        return tr(
            "Places with no value in the dataset: %1 (for example unit_id %2). The dataset "
            "does not reach them. Use a dataset that covers the whole study "
            "area, then run the design again. If the dataset leaves this ground "
            "empty on purpose, choose what 'Ground the dataset leaves empty "
            "counts as' on the Label step.").replace(
                "%1", m.group(1)).replace("%2", ids or "?")
    return tr("The dataset's classes could not be read: %1").replace(
        "%1", text)


def labels_for(study_path, src: MapSource, classes):
    """({unit_id: class}, notes) for every sampled place, from the library's
    ``map_labels``. A place the map leaves empty gets ``src.outside`` or no
    class (a note says how many)."""
    sample, ctx, path, kw = _inputs(study_path, src)
    from fairsample.map_labels import map_labels
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            df = map_labels(sample, path, classes=list(classes),
                            assign=src.assign, ctx=ctx,
                            outside=src.outside or None, **kw)
        except (ValueError, KeyError, OSError) as exc:
            raise FieldLabelError(_plain(exc)) from None
    out = {}
    for u, c in zip(df["unit_id"], df["map_label"]):
        if c is not None and c == c:
            out[str(u)] = str(c)
    notes = [str(w.message) for w in caught
             if issubclass(w.category, UserWarning)]
    return out, notes


def shares_for(study_path, src: MapSource, classes) -> dict:
    """{unit_id: {class: share}} for every sampled place, from the library's
    ``map_shares`` (rows sum to 1)."""
    sample, ctx, path, kw = _inputs(study_path, src)
    from fairsample.map_labels import map_columns, map_shares
    classes = list(classes)
    try:
        df = map_shares(sample, path, classes=classes, ctx=ctx,
                        outside=src.outside or None, **kw)
    except (ValueError, KeyError, OSError) as exc:
        raise FieldLabelError(_plain(exc)) from None
    cols = map_columns(classes)
    return {str(r["unit_id"]): {c: float(r[col])
                                for c, col in zip(classes, cols)}
            for _, r in df.iterrows()}


def study_classes(study_path) -> list:
    return field_labels.study_classes(study_path)
