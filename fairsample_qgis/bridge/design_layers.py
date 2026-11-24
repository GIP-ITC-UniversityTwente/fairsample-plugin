# SPDX-License-Identifier: GPL-2.0-or-later
"""Put a run's design GeoPackage on the canvas (M1).

Thin QGIS adapter over ``core.design_map``: the layers keep the CRS stored
in the GeoPackage (invariant #1) -- it is never set or guessed here; QGIS
reprojects on the fly for display only. ``frame_tiles`` is coloured by
stratum, ``sample_tiles`` drawn on top with a bold outline.
"""
from qgis.core import (QgsCategorizedSymbolRenderer, QgsFillSymbol,
                       QgsProject, QgsRendererCategory, QgsVectorLayer)

from ..core import design_map
from ..core.results import ResultsError


def _frame_renderer(dm):
    cats = []
    for c in dm.categories:
        sym = QgsFillSymbol.createSimple({
            "color": c.colour, "outline_color": "#ffffff",
            "outline_width": "0.1"})
        sym.setOpacity(0.6)
        cats.append(QgsRendererCategory(c.value, sym, c.label))
    return QgsCategorizedSymbolRenderer(dm.field, cats)


def _sample_symbol():
    return QgsFillSymbol.createSimple({
        "style": "no", "outline_color": design_map.SAMPLE_OUTLINE,
        "outline_width": "0.8"})


def _layer(spec):
    layer = QgsVectorLayer(spec.uri, spec.title, "ogr")
    if not layer.isValid():
        raise ResultsError(f"QGIS cannot open {spec.name} from the design "
                           "GeoPackage")
    if not layer.crs().isValid():
        raise ResultsError(f"{spec.name} has no usable CRS in the file; "
                           "refusing to guess one")
    return layer


def show(res, project=None):
    """Add (or replace) the run's design group. Returns (frame, sample)."""
    project = project or QgsProject.instance()
    dm = design_map.design_map(res)
    frame, sample = _layer(dm.frame), _layer(dm.sample)
    frame.setRenderer(_frame_renderer(dm))
    sample.renderer().setSymbol(_sample_symbol())

    root = project.layerTreeRoot()
    old = root.findGroup(dm.group)
    if old is not None:
        project.removeMapLayers(old.findLayerIds())
        root.removeChildNode(old)
    group = root.insertGroup(0, dm.group)
    for layer in (sample, frame):  # sample on top
        project.addMapLayer(layer, False)
        group.addLayer(layer)
    return frame, sample
