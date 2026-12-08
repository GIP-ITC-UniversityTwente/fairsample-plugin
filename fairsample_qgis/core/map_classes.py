# SPDX-License-Identifier: GPL-2.0-or-later
"""The map's classes, for Land cover and Damage (step 2, "Classes"). No Qt.

A Land cover or Damage check needs the class list (``audit.classes``) and,
when the map stores its classes as numbers (a raster, or a number field of a
vector map), the map's value of each class (``audit.class_values``). Both
are read from the map here so nobody has to type them: one class per pixel
value of a raster, or per value of the vector map's class field. ESA
WorldCover codes get their class names. Nothing is computed from the map
beyond listing the values it holds.
"""
from __future__ import annotations

import math
import os
from dataclasses import dataclass

import yaml

from . import map_values as mv
from . import study_file
from .field_labels import FieldLabelError, tr

#: ESA WorldCover 10 m (2020, 2021) pixel values and short class names.
WORLDCOVER = {10: "tree", 20: "shrub", 30: "grass", 40: "crop", 50: "built",
              60: "bare", 70: "snow", 80: "water", 90: "wetland",
              95: "mangrove", 100: "moss"}
MAX_CLASSES = 50


@dataclass
class MapClass:
    name: str
    #: The map's value of the class: a number (raster, number field), or
    #: None when the map holds the class name itself (a text field).
    value: object = None


def _number(v):
    """An int when the value is whole (10.0 -> 10), else the float."""
    f = float(v)
    return int(f) if f.is_integer() else f


def _names_for(values) -> list:
    if values and all(v in WORLDCOVER for v in values):
        return [WORLDCOVER[v] for v in values]
    return [f"class {v:g}" if isinstance(v, float) else f"class {v}"
            for v in values]


def _raster_values(path) -> list:
    import numpy as np
    import rasterio
    seen = set()
    with rasterio.open(path) as src:
        nod = src.nodata
        for _ij, win in src.block_windows(1):
            a = src.read(1, window=win)
            vals = np.unique(a)
            if nod is not None:
                vals = vals[vals != nod]
            if vals.dtype.kind == "f":
                vals = vals[~np.isnan(vals)]
            seen.update(vals.tolist())
            if len(seen) > MAX_CLASSES:
                raise FieldLabelError(tr(
                    "The dataset has more than %1 different values, so it does "
                    "not look like a dataset of classes.")
                    .replace("%1", str(MAX_CLASSES)))
    return sorted(_number(v) for v in seen)


def field_is_number(path, field) -> bool:
    try:
        import pyogrio
        info = pyogrio.read_info(path)
        dtypes = dict(zip(info["fields"], info["dtypes"]))
    except Exception:  # noqa: BLE001 - OGR raises many types
        return False
    return str(dtypes.get(field, "")).startswith(("int", "float", "uint"))


def needs_values(path, field="") -> bool:
    """Does the map store its classes as numbers (so each class needs the
    map's value)? Rasters always; a vector map when its field is a number."""
    if not path:
        return False
    if mv.is_raster(path):
        return True
    return bool(field) and field_is_number(path, field)


def read_from_map(path, field="") -> list:
    """The classes the map holds, as ``MapClass`` rows, names suggested."""
    if not path or not os.path.exists(path):
        raise FieldLabelError(tr("Choose the dataset you want to audit first."))
    try:
        if mv.is_raster(path):
            values = _raster_values(path)
            return [MapClass(n, v) for n, v in
                    zip(_names_for(values), values)]
        if not field:
            raise FieldLabelError(tr("Choose the field with the dataset's "
                                     "class first."))
        import pyogrio
        df = pyogrio.read_dataframe(path, columns=[field],
                                    read_geometry=False)
        col = df[field].dropna()
        if field_is_number(path, field):
            values = sorted({_number(v) for v in col.tolist()
                             if not (isinstance(v, float) and math.isnan(v))})
            if len(values) > MAX_CLASSES:
                raise FieldLabelError(tr(
                    "The field has more than %1 different values, so it "
                    "does not look like a class field.")
                    .replace("%1", str(MAX_CLASSES)))
            return [MapClass(n, v) for n, v in
                    zip(_names_for(values), values)]
        names = sorted({str(v).strip() for v in col.tolist()} - {""})
        if len(names) > MAX_CLASSES:
            raise FieldLabelError(tr(
                "The field has more than %1 different values, so it does "
                "not look like a class field.")
                .replace("%1", str(MAX_CLASSES)))
        return [MapClass(n) for n in names]
    except FieldLabelError:
        raise
    except Exception as exc:  # noqa: BLE001 - shown plainly
        raise FieldLabelError(tr("The dataset's classes could not be read: %1")
                              .replace("%1", str(exc).strip())) from None


def check(classes, values_needed) -> str:
    """'' when the class list can be saved, else the plain reason."""
    if not classes:
        return tr("List the dataset's classes (press 'Read classes from the "
                  "dataset').")
    names = [c.name.strip() for c in classes]
    if any(not n for n in names):
        return tr("Every class needs a name.")
    dup = sorted({n for n in names if names.count(n) > 1})
    if dup:
        return tr("Each class name may be used once: %1").replace(
            "%1", ", ".join(dup))
    if values_needed:
        if any(c.value is None for c in classes):
            return tr("Every class needs the dataset's value (a number).")
        vals = [c.value for c in classes]
        dupv = sorted({v for v in vals if vals.count(v) > 1})
        if dupv:
            return tr("Each dataset value may be used once: %1").replace(
                "%1", ", ".join(f"{v:g}" for v in dupv))
    return ""


def apply(audit: dict, classes, values_needed) -> dict:
    """``audit`` with ``classes`` (and ``class_values`` when the map stores
    numbers) set from the rows; a copy."""
    out = dict(audit or {})
    out["classes"] = [c.name.strip() for c in classes]
    if values_needed:
        out["class_values"] = {c.name.strip(): c.value for c in classes}
    else:
        out.pop("class_values", None)
    return out


def read_saved(study_path) -> list:
    """The classes saved in the study (``audit.classes`` with their
    ``audit.class_values``), [] when none."""
    try:
        text, bad = study_file.read_text(study_path)
        data = None if bad else (yaml.safe_load(text) or {})
    except (OSError, yaml.YAMLError):
        return []
    audit = (data or {}).get("audit") if isinstance(data, dict) else None
    if not isinstance(audit, dict):
        return []
    names = audit.get("classes") or []
    values = audit.get("class_values")
    values = values if isinstance(values, dict) else {}
    if not isinstance(names, list):
        return []
    return [MapClass(str(n), values.get(n)) for n in names]


def parse_value(text):
    """The map value typed in a cell: a number, or None when empty or not
    a number."""
    t = str(text or "").strip().replace(",", ".")
    if not t:
        return None
    try:
        return _number(t)
    except ValueError:
        return None


# ---- does the map cover the study area? -----------------------------------------
#: Warn when more of the study area than this lies outside the map.
GAP_WARN = 0.001


def uncovered_share(map_path, aoi_path) -> float:
    """The share (0..1) of the study area outside the map's extent (its
    bounding box, in the map's CRS). A place drawn there has no map pixels
    and the check of a Land cover or Damage map refuses it. Raises on an
    unreadable file."""
    import geopandas as gpd
    from shapely.geometry import box
    if mv.is_raster(map_path):
        import rasterio
        with rasterio.open(map_path) as src:
            crs, ext = src.crs, box(*src.bounds)
    else:
        import pyogrio
        info = pyogrio.read_info(map_path)
        crs, ext = info["crs"], box(*info["total_bounds"])
    aoi = gpd.read_file(aoi_path)
    if crs is not None and aoi.crs is not None:
        aoi = aoi.to_crs(crs)
    area = aoi.union_all() if hasattr(aoi, "union_all") else aoi.unary_union
    if area.is_empty or not area.area:
        return 0.0
    return max(0.0, 1.0 - area.intersection(ext).area / area.area)


def coverage_note(map_path, aoi_path) -> str:
    """A plain warning when part of the study area is outside the map, else
    '' (also when either file cannot be read: the library judges those)."""
    try:
        gap = uncovered_share(map_path, aoi_path)
    except Exception:  # noqa: BLE001 - a convenience check, never blocks
        return ""
    if gap <= GAP_WARN:
        return ""
    pct = f"{gap * 100:.0f}" if gap >= 0.01 else "less than 1"
    return tr("The dataset does not cover the whole study area (%1% of it is "
              "outside the dataset). Places drawn there have no dataset class, so "
              "the audit will refuse them. Use a dataset that covers the whole "
              "study area, or a smaller study area, before you run the "
              "design.").replace("%1", pct)
