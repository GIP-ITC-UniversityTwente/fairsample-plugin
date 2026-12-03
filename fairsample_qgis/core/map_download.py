# SPDX-License-Identifier: GPL-2.0-or-later
"""Check mode, step 2: download the map being checked for the study's area.
No Qt.

Wraps ``fairsample.strata.products`` (library PR (s)): ``plan_map_download``
says which tiles are needed and how big they are, ``fetch_map`` streams them
and keeps the buildings touching the area. The map is written to
``inputs/<product>.gpkg`` next to the study file, with the library's
``<product>.source.json`` beside it (release, tiles, licence; the report
reads it). The product id becomes ``design.audit_target`` so the
circularity check runs (invariant #7). Nothing is computed here.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field

from . import new_study

# Which map types (study tasks) each kind of product can be checked as.
_KIND_TASKS = {"buildings": ("instance",)}

NEEDS_AREA = ("Save the area on step 1 (Area) first: FairSample downloads "
              "the map only for your area.")
OFFLINE = ("FairSample could not reach the download server. Check the "
           "internet connection and try again, or choose your own map file.")


class Cancelled(Exception):
    """Raised from the progress callback when the user presses Cancel."""


@dataclass
class PlanResult:
    ok: bool = False
    message: str = ""
    product: str = ""
    title: str = ""
    release: str = ""
    n_tiles: int = 0
    size: str = ""                  # plain text, e.g. "117 MB"
    licence: str = ""
    attribution: str = ""
    warnings: list = field(default_factory=list)
    plan: dict | None = None        # handed back to fetch_map


@dataclass
class FetchResult:
    ok: bool = False
    cancelled: bool = False
    message: str = ""
    path: str = ""
    product: str = ""
    n_buildings: int = 0
    notes: list = field(default_factory=list)


def products_for(task) -> list:
    """``[(id, title)]`` of the downloadable products that fit the map type
    ``task``; empty when none does (the button is then hidden)."""
    try:
        from fairsample.strata.products import (MAP_PRODUCTS,
                                                downloadable_products)
    except ImportError:          # library missing or older than PR (s)
        return []
    out = []
    for pid in downloadable_products():
        spec = MAP_PRODUCTS.get(pid) or {}
        if task in _KIND_TASKS.get(spec.get("kind"), ()):
            out.append((pid, spec.get("title") or pid))
    return out


def fmt_size(nbytes) -> str:
    if nbytes is None:
        return "size unknown"
    size = float(nbytes)
    for unit in ("bytes", "KB", "MB", "GB"):
        if size < 1000 or unit == "GB":
            return (f"{size:.0f} {unit}" if unit in ("bytes", "KB")
                    or size >= 100 else f"{size:.1f} {unit}")
        size /= 1000.0
    return ""


def map_path(study_path, product) -> str:
    """Where the downloaded map goes: ``inputs/<product>.gpkg``."""
    d = os.path.dirname(os.path.abspath(os.fspath(study_path)))
    return os.path.join(d, "inputs", f"{product}.gpkg")


def _aoi(study_path):
    """The saved area as something ``fetch_map`` accepts (a path, or the
    layer read into a GeoDataFrame); None when no area is saved."""
    path, layer = new_study.read_area(study_path)
    if not path or not os.path.exists(path):
        return None
    if layer:
        import geopandas as gpd
        return gpd.read_file(path, layer=layer)
    return path


def _plain(exc) -> str:
    if isinstance(exc, ConnectionError):
        text = str(exc)
        return text if "Use your own" in text or "Try again" in text \
            else OFFLINE
    if isinstance(exc, KeyError):
        return ("This map cannot be downloaded by FairSample. Choose your "
                "own map file.")
    return str(exc)


def plan(study_path, product, log=None) -> PlanResult:
    """Which tiles the download needs and how big it is (needs the
    internet, downloads no buildings). Never raises."""
    try:
        aoi = _aoi(study_path)
        if aoi is None:
            return PlanResult(message=NEEDS_AREA, product=product)
        from fairsample.strata.products import plan_map_download
        p = plan_map_download(product, aoi, log=log or (lambda *_: None))
    except (KeyError, ValueError, ConnectionError, OSError) as exc:
        return PlanResult(message=_plain(exc), product=product)
    return PlanResult(
        ok=True, product=product, title=p.get("title") or product,
        release=str(p.get("release") or "unknown"),
        n_tiles=len(p.get("tiles") or []), size=fmt_size(p.get("total_bytes")),
        licence=p.get("licence") or "", attribution=p.get("attribution") or "",
        warnings=list(p.get("warnings") or []), plan=p)


def fetch(study_path, product, plan_dict=None, progress=None,
          is_canceled=None, log=None) -> FetchResult:
    """Download the map into ``inputs/<product>.gpkg``. ``progress(f)``
    gets 0..1; ``is_canceled()`` is polled as the tiles stream in, and on
    Cancel nothing is written. Never raises."""
    def on_progress(frac, _msg=""):
        if is_canceled and is_canceled():
            raise Cancelled()
        if progress:
            progress(frac)

    out = map_path(study_path, product)
    try:
        aoi = _aoi(study_path)
        if aoi is None:
            return FetchResult(message=NEEDS_AREA, product=product)
        from fairsample.strata.products import fetch_map
        info = fetch_map(product, aoi, out=out, plan=plan_dict,
                         log=log or (lambda *_: None), progress=on_progress)
    except Cancelled:
        return FetchResult(cancelled=True, product=product,
                           message="Download cancelled. Nothing was saved.")
    except (KeyError, ValueError, ConnectionError, OSError) as exc:
        return FetchResult(message=_plain(exc), product=product)
    n = int(info.get("n_buildings") or 0)
    return FetchResult(
        ok=True, product=product, path=str(info.get("path") or out),
        n_buildings=n, notes=list(info.get("notes") or []),
        message=f"Downloaded {n:,} buildings of {info.get('title') or product}"
                f" for your area. The map file and the name are filled in; "
                f"press Check and save.")
