# SPDX-License-Identifier: GPL-2.0-or-later
"""Backgrounds under the Label step's places.

The Label step has one 'Background' list: the backgrounds FairSample can add
itself (``BUILT_IN``, data: only sources whose terms allow use in a plugin,
today OpenStreetMap) and the raster or web layers already in the project
(for example satellite imagery the person added as an XYZ layer). Choosing
one shows it and hides the other listed layers; "None" hides them all.
The dataset being audited is never offered (blind labelling).
"""
import os

from qgis.core import QgsProject, QgsRasterLayer

PROP = "fairsample/imagery"          # the built-in key on a layer we added
NONE = ""                            # the "None" choice

# Built-in backgrounds: key -> title, XYZ URL, max zoom, credit, is_imagery.
# Add an entry only when its terms allow a plugin to offer it.
BUILT_IN = {
    "osm": ("OpenStreetMap (map, not imagery)",
            "https://tile.openstreetmap.org/{z}/{x}/{y}.png", 19,
            "© OpenStreetMap contributors", False),
}


def _project(project):
    return project or QgsProject.instance()


def _norm(path):
    path = str(path).split("|")[0]
    return os.path.normcase(os.path.abspath(path)) if path else ""


def _built_in_layer(key, project):
    for layer in project.mapLayers().values():
        if layer.customProperty(PROP) == key:
            return layer
    return None


def _candidates(project, exclude=()):
    """Raster and web layers in the project, minus the excluded files."""
    skip = {_norm(p) for p in exclude if p}
    return [layer for layer in project.mapLayers().values()
            if isinstance(layer, QgsRasterLayer)
            and _norm(layer.source()) not in skip]


def choices(project=None, exclude=()):
    """[(key, title)] for the list: built-ins first, then the project's own
    layers (key = layer id). ``exclude``: file paths never offered (the
    dataset being audited)."""
    project = _project(project)
    out = [(key, entry[0]) for key, entry in BUILT_IN.items()]
    for layer in _candidates(project, exclude):
        if layer.customProperty(PROP) in BUILT_IN:
            continue
        out.append((layer.id(), layer.name()))
    return out


def _layer_for(key, project):
    if key in BUILT_IN:
        return _built_in_layer(key, project)
    return project.mapLayer(key) if key else None


def current(project=None, exclude=()):
    """The key of the background shown now (the first visible listed
    layer), or NONE."""
    project = _project(project)
    root = project.layerTreeRoot()
    for key, _ in choices(project, exclude):
        layer = _layer_for(key, project)
        node = root.findLayer(layer.id()) if layer is not None else None
        if node is not None and node.isVisible():
            return key
    return NONE


def _add_built_in(key, project):
    title, url, zmax, credit_text, _ = BUILT_IN[key]
    layer = QgsRasterLayer(f"type=xyz&url={url}&zmin=0&zmax={zmax}",
                           title, "wms")
    if not layer.isValid():
        return None
    layer.setCustomProperty(PROP, key)
    try:
        md = layer.metadata()
        md.setRights([credit_text])
        layer.setMetadata(md)
        layer.serverProperties().setAttribution(credit_text)
    except Exception:  # noqa: BLE001 - the credit text is a convenience
        pass
    project.addMapLayer(layer, False)
    project.layerTreeRoot().addLayer(layer)   # bottom: under everything
    return layer


def show(key, project=None, exclude=()):
    """Show background ``key`` (adding a built-in one when missing) and hide
    the other listed layers. Returns the layer shown, None for NONE, or
    False when a built-in background could not be made."""
    project = _project(project)
    layer = None
    if key:
        layer = _layer_for(key, project)
        if layer is None and key in BUILT_IN:
            layer = _add_built_in(key, project)
            if layer is None:
                return False
    root = project.layerTreeRoot()
    for other, _ in choices(project, exclude):
        lyr = _layer_for(other, project)
        node = root.findLayer(lyr.id()) if lyr is not None else None
        if node is not None:
            node.setItemVisibilityChecked(
                layer is not None and lyr.id() == layer.id())
    return layer


def credit(key, project=None):
    """The credit text to show for background ``key`` ('' when unknown)."""
    if key in BUILT_IN:
        return BUILT_IN[key][3]
    layer = _layer_for(key, _project(project))
    if layer is None:
        return ""
    try:
        text = layer.serverProperties().attribution()
    except Exception:  # noqa: BLE001
        text = ""
    if not text:
        rights = layer.metadata().rights()
        text = "; ".join(rights) if rights else ""
    return text


def is_map(key):
    """True for a built-in background that is a map, not imagery."""
    return key in BUILT_IN and not BUILT_IN[key][4]
