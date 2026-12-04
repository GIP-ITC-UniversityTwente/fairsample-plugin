# SPDX-License-Identifier: GPL-2.0-or-later
"""Satellite imagery under the Label step's places (Esri World Imagery).

Labelling needs something to look at. The Label step offers to add Esri
World Imagery as XYZ tiles at the bottom of the layer list, once. Viewing
only, with Esri's credit (the service's copyrightText, checked 2026-12-04)
kept in the layer and shown on the Label step; the person may use their
own imagery layer instead (then the button is not shown).
"""
from qgis.core import QgsProject, QgsRasterLayer

PROP = "fairsample/imagery"
TITLE = "Satellite imagery (Esri World Imagery)"
ATTRIBUTION = ("Source: Esri, Vantor, Earthstar Geographics, and the GIS "
               "User Community")
_URL = ("https://server.arcgisonline.com/ArcGIS/rest/services/"
        "World_Imagery/MapServer/tile/{z}/{y}/{x}")
URI = f"type=xyz&url={_URL}&zmin=0&zmax=19"


def has_imagery(project=None) -> bool:
    """True when the project already has a web tile or WMS layer (ours or
    the person's own), so the button is not needed."""
    project = project or QgsProject.instance()
    for layer in project.mapLayers().values():
        if layer.customProperty(PROP):
            return True
        if isinstance(layer, QgsRasterLayer) and \
                layer.providerType() in ("wms", "xyz", "arcgismapserver"):
            return True
    return False


def ours_in_project(project=None) -> bool:
    """True when the Esri layer FairSample added is in the project."""
    project = project or QgsProject.instance()
    return any(layer.customProperty(PROP)
               for layer in project.mapLayers().values())


def add_imagery(project=None):
    """Add Esri World Imagery at the bottom of the layer list; the layer,
    or None when it cannot be made."""
    project = project or QgsProject.instance()
    layer = QgsRasterLayer(URI, TITLE, "wms")
    if not layer.isValid():
        return None
    layer.setCustomProperty(PROP, True)
    try:
        md = layer.metadata()
        md.setRights([ATTRIBUTION])
        layer.setMetadata(md)
        layer.serverProperties().setAttribution(ATTRIBUTION)
    except Exception:  # noqa: BLE001 - attribution text is a convenience
        pass
    project.addMapLayer(layer, False)
    project.layerTreeRoot().addLayer(layer)   # bottom: under everything
    return layer
