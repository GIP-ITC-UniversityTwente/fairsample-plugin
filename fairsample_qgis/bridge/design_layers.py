# SPDX-License-Identifier: GPL-2.0-or-later
"""Put a run's design GeoPackage on the canvas (M1).

Thin QGIS adapter over ``core.design_map``: the layers keep the CRS stored
in the GeoPackage (invariant #1) -- it is never set or guessed here; QGIS
reprojects on the fly for display only. ``frame_tiles`` is coloured by
stratum (pale), ``sample_tiles`` on top in the same colours at full
strength with a dark outline.
"""
import os

from qgis.core import (QgsCategorizedSymbolRenderer, QgsFillSymbol,
                       QgsProject, QgsRendererCategory, QgsVectorLayer)

from ..core import design_map
from ..core.results import ResultsError


def _renderer(dm, style):
    """Categorized on stratum; same colours for frame and sample."""
    cats = []
    for c in dm.categories:
        sym = QgsFillSymbol.createSimple({
            "color": c.colour, "outline_color": style.outline_colour,
            "outline_width": str(style.outline_width)})
        sym.setOpacity(style.opacity)
        cats.append(QgsRendererCategory(c.value, sym, c.label))
    return QgsCategorizedSymbolRenderer(dm.field, cats)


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
    frame.setRenderer(_renderer(dm, dm.frame_style))
    sample.setRenderer(_renderer(dm, dm.sample_style))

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


def _same(a, b):
    return (os.path.normcase(os.path.abspath(a))
            == os.path.normcase(os.path.abspath(b)))


def release(gpkg, project=None):
    """Remove every layer read from ``gpkg`` so a run can replace the file
    (Windows refuses while QGIS holds it open). Returns how many were
    removed; ``show`` puts the design layers back."""
    if not gpkg:
        return 0
    project = project or QgsProject.instance()
    ids = [lid for lid, layer in project.mapLayers().items()
           if _same(layer.source().split("|")[0], gpkg)]
    if ids:
        project.removeMapLayers(ids)
    return len(ids)
