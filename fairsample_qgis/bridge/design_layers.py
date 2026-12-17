# SPDX-License-Identifier: GPL-2.0-or-later
"""Put a run's design GeoPackage on the canvas.

Thin QGIS adapter over ``core.design_map``: the layers keep the CRS stored
in the GeoPackage -- it is never set or guessed here; QGIS
reprojects on the fly for display only. ``frame_tiles`` is coloured by
stratum (pale), ``sample_tiles`` on top in the same colours at full
strength with a dark outline.
"""
import os

from qgis.core import (QgsCategorizedSymbolRenderer, QgsFillSymbol,
                       QgsProject, QgsRendererCategory, QgsVectorLayer)

from ..core import design_map
from ..core.results import ResultsError


PROP = "fairsample/design"
LABEL_OUTLINE = "#ffeb3b"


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


def _reserve_layer(dm):
    """The reserve places: dashed outline, no fill, labelled R1, R2... (the
    order they must be used in, within each group)."""
    from qgis.core import (QgsPalLayerSettings, QgsSingleSymbolRenderer,
                           QgsVectorLayerSimpleLabeling)
    layer = _layer(dm.reserves)
    sym = QgsFillSymbol.createSimple({
        "style": "no", "outline_color": design_map.RESERVE_OUTLINE,
        "outline_style": "dash",
        "outline_width": str(design_map.RESERVE_OUTLINE_WIDTH)})
    layer.setRenderer(QgsSingleSymbolRenderer(sym))
    pal = QgsPalLayerSettings()
    pal.fieldName = "'R' || \"reserve_rank\""
    pal.isExpression = True
    layer.setLabeling(QgsVectorLayerSimpleLabeling(pal))
    layer.setLabelsEnabled(True)
    layer.setCustomProperty(PROP, "reserve")
    return layer


def show(res, project=None):
    """Add (or replace) the run's design group. Returns (frame, sample)."""
    project = project or QgsProject.instance()
    dm = design_map.design_map(res)
    frame, sample = _layer(dm.frame), _layer(dm.sample)
    frame.setRenderer(_renderer(dm, dm.frame_style))
    sample.setRenderer(_renderer(dm, dm.sample_style))
    reserve = _reserve_layer(dm) if dm.reserves is not None else None

    root = project.layerTreeRoot()
    old = root.findGroup(dm.group)
    if old is not None:
        project.removeMapLayers(old.findLayerIds())
        root.removeChildNode(old)
    group = root.insertGroup(0, dm.group)
    frame.setCustomProperty(PROP, "frame")
    sample.setCustomProperty(PROP, "sample")
    for layer in (sample, reserve, frame):  # sample on top
        if layer is None:
            continue
        project.addMapLayer(layer, False)
        group.addLayer(layer)
    return frame, sample


def show_to_label(res, unit_ids, title, project=None):
    """A partial reference: the sampled places still to label, as a thick
    bright outline on top of the design group (shown first). The layer
    reads ``sample_tiles`` with a filter; nothing is written. Returns it."""
    from qgis.core import QgsSingleSymbolRenderer
    project = project or QgsProject.instance()
    show(res, project)
    dm = design_map.design_map(res)
    layer = _layer(dm.sample)
    ids = ",".join(str(int(u)) for u in unit_ids) or "-1"
    layer.setSubsetString(f'"unit_id" IN ({ids})')
    layer.setName(title)
    sym = QgsFillSymbol.createSimple({
        "style": "no", "outline_color": LABEL_OUTLINE,
        "outline_width": "1.2"})
    layer.setRenderer(QgsSingleSymbolRenderer(sym))
    layer.setCustomProperty(PROP, "to_label")
    project.addMapLayer(layer, False)
    project.layerTreeRoot().findGroup(dm.group).insertLayer(0, layer)
    return layer


def label_view(project=None):
    """For labelling: the sampled places as a bright outline with no fill,
    and the frame switched off, so the points and the imagery below show.
    Returns how many sampled-places layers were changed."""
    from qgis.core import QgsSingleSymbolRenderer
    project = project or QgsProject.instance()
    root = project.layerTreeRoot()
    n = 0
    # layers added before they were marked: the design group holds the
    # sampled places first, then the frame
    by_group = {}
    for g in root.findGroups():
        if g.name().startswith("FairSample: "):
            ids = g.findLayerIds()
            kinds = ("sample", "reserve", "frame") if len(ids) == 3 \
                else ("sample", "frame")
            for lid, kind in zip(ids, kinds):
                by_group[lid] = kind
    for layer in project.mapLayers().values():
        kind = layer.customProperty(PROP) or by_group.get(layer.id())
        node = root.findLayer(layer.id())
        if kind == "frame" and node is not None:
            node.setItemVisibilityChecked(False)
        elif kind == "sample":
            sym = QgsFillSymbol.createSimple({
                "style": "no", "outline_color": LABEL_OUTLINE,
                "outline_width": "0.8"})
            layer.setRenderer(QgsSingleSymbolRenderer(sym))
            layer.setOpacity(1.0)
            layer.triggerRepaint()
            if node is not None:
                node.setItemVisibilityCheckedParentRecursive(True)
            n += 1
    return n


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
