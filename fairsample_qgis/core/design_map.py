# SPDX-License-Identifier: GPL-2.0-or-later
"""What to put on the map for a design. No Qt, stdlib only.

Builds a plain description of the two design layers -- where they are, which
CRS the file stores, and the stratum categories with fixed colours -- that the
QGIS adapter (``gui/design_layers.py``) turns into styled layers.

The CRS always comes from the GeoPackage. A layer without a
stored CRS is refused, never given a guessed one; QGIS reprojects for display
only.
"""
from __future__ import annotations

import dataclasses
import sqlite3

from . import groups
from .results import GPKG_LAYERS, RESERVE_LAYER, Results, ResultsError, \
    gpkg_layers, read_design

# Qualitative colours for strata. Deliberately free of the traffic-light
# green/amber/red/grey so a stratum is never read as a verdict.
PALETTE = ("#1f78b4", "#a6cee3", "#6a3d9a", "#cab2d6", "#b15928",
           "#ffff99", "#01665e", "#80cdc1", "#8c510a", "#dfc27d")
OTHER_COLOUR = "#bdbdbd"  # strata beyond the palette
# The sample is full colour with a dark outline; the frame is the same colours
# but pale and thin-lined, so the two read apart by lightness and outline, not
# by hue (colour-blind safe). Never red: red belongs to the traffic lights.
FRAME_OPACITY = 0.35
FRAME_OUTLINE = "#ffffff"
FRAME_OUTLINE_WIDTH = 0.1
SAMPLE_OPACITY = 1.0
SAMPLE_OUTLINE = "#1a1a1a"
SAMPLE_OUTLINE_WIDTH = 0.6
# Reserve places: no fill and a dashed outline, so they never read as
# sampled; labelled with their order in the group ("R1", "R2"...).
RESERVE_OUTLINE = "#1a1a1a"
RESERVE_OUTLINE_WIDTH = 0.5
RESERVE_TITLE = "Reserve places (use only in order)"


@dataclasses.dataclass
class Category:
    value: str
    label: str
    colour: str


@dataclasses.dataclass
class LayerSpec:
    name: str            # table name in the GeoPackage
    title: str           # layer name shown in the Layers panel
    uri: str             # OGR source: "<path>|layername=<table>"
    crs_wkt: str
    crs_auth: str | None
    feature_count: int


@dataclasses.dataclass
class LayerStyle:
    opacity: float
    outline_colour: str
    outline_width: float  # millimetres


@dataclasses.dataclass
class DesignMap:
    group: str
    frame: LayerSpec
    sample: LayerSpec
    field: str
    categories: list[Category]
    frame_style: LayerStyle = dataclasses.field(
        default_factory=lambda: LayerStyle(
            FRAME_OPACITY, FRAME_OUTLINE, FRAME_OUTLINE_WIDTH))
    sample_style: LayerStyle = dataclasses.field(
        default_factory=lambda: LayerStyle(
            SAMPLE_OPACITY, SAMPLE_OUTLINE, SAMPLE_OUTLINE_WIDTH))
    #: the reserve places (library PR-10), None when the design has none
    reserves: LayerSpec | None = None


def _count(n) -> str:
    """A count with thousands separators (2,537); anything else as is."""
    if isinstance(n, int) and not isinstance(n, bool):
        return f"{n:,}"
    return str(n)


def _strata_from_gpkg(res: Results) -> list[str]:
    con = sqlite3.connect(f"file:{res.design_gpkg.as_posix()}?mode=ro",
                          uri=True)
    try:
        rows = con.execute('SELECT DISTINCT stratum FROM "frame_tiles" '
                           "ORDER BY stratum").fetchall()
    except sqlite3.Error as exc:
        raise ResultsError(
            f"{res.design_gpkg.name}: no stratum column ({exc})") from exc
    finally:
        con.close()
    return [str(r[0]) for r in rows if r[0] is not None]


def _sidecar_strata(res: Results) -> list[dict]:
    try:
        return list(read_design(res).get("strata") or [])
    except ResultsError:
        return []


def categories(res: Results) -> list[Category]:
    """Strata in sidecar order (else as found in the file), with colours.

    Labels carry the library's own counts (frame N_h, sample n_h); nothing
    is recomputed.
    """
    side = {str(s.get("stratum")): s for s in _sidecar_strata(res)}
    values = list(side) + [v for v in _strata_from_gpkg(res)
                           if v not in side]
    out = []
    for i, v in enumerate(values):
        s = side.get(v, {})
        if "N_h" in s and "n_h" in s:
            label = (f"{groups.plain_stratum(v)} ({_count(s['n_h'])} of "
                     f"{_count(s['N_h'])} places sampled)")
        else:
            label = groups.plain_stratum(v)
        colour = PALETTE[i] if i < len(PALETTE) else OTHER_COLOUR
        out.append(Category(v, label, colour))
    return out


def _spec(res: Results, info, title: str) -> LayerSpec:
    if info.crs_wkt is None and info.crs_auth is None:
        raise ResultsError(
            f"{res.design_gpkg.name}: layer {info.name} has no CRS stored; "
            "refusing to guess one")
    return LayerSpec(
        name=info.name, title=title,
        uri=f"{res.design_gpkg.as_posix()}|layername={info.name}",
        crs_wkt=info.crs_wkt or "", crs_auth=info.crs_auth,
        feature_count=info.feature_count)


def design_map(res: Results) -> DesignMap:
    """Everything the canvas needs for this run's design GeoPackage."""
    layers = gpkg_layers(res)
    frame_t, sample_t = GPKG_LAYERS
    return DesignMap(
        group=f"FairSample: {res.name}",
        frame=_spec(res, layers[frame_t], "All places (by group)"),
        sample=_spec(res, layers[sample_t], "Sampled places"),
        field="stratum",
        categories=categories(res),
        reserves=(_spec(res, layers[RESERVE_LAYER], RESERVE_TITLE)
                  if RESERVE_LAYER in layers else None))
