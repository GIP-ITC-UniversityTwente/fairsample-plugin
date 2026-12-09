# SPDX-License-Identifier: GPL-2.0-or-later
"""The plugin's own working layers (the drawn sample, the outlines being
drawn, the land cover points). They are never offered as an input layer: an
area or a group made from them would be the sample feeding itself.

A layer is marked with a custom property, which QGIS saves in the project, so
the mark survives reopening the project.
"""
from qgis.core import QgsProject
from qgis.gui import QgsMapLayerComboBox

from .design_layers import PROP as DESIGN_PROP

PROP = "fairsample/working"
_GROUP = "FairSample: "


def mark(layer):
    """Mark ``layer`` as a working layer of the plugin."""
    layer.setCustomProperty(PROP, True)


def is_working(layer, project=None):
    if layer.customProperty(PROP) or layer.customProperty(DESIGN_PROP):
        return True
    project = project or QgsProject.instance()
    node = project.layerTreeRoot().findLayer(layer.id())
    parent = node.parent() if node is not None else None
    return bool(parent is not None and parent.name().startswith(_GROUP))


def working_layers(project=None):
    project = project or QgsProject.instance()
    return [lyr for lyr in project.mapLayers().values()
            if is_working(lyr, project)]


class InputLayerComboBox(QgsMapLayerComboBox):
    """A layer combo that leaves out the plugin's working layers. The list is
    refreshed when the box is shown and each time it is opened."""

    def refresh_excepted(self):
        self.setExceptedLayerList(working_layers())

    def showEvent(self, event):
        self.refresh_excepted()
        super().showEvent(event)

    def showPopup(self):
        self.refresh_excepted()
        super().showPopup()
