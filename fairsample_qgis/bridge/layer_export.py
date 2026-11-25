# SPDX-License-Identifier: GPL-2.0-or-later
"""Turn a QGIS layer into a file the library can read (UI_Design section 5).

A layer backed by a plain file is used as it is (core.new_study then copies
or links it). Memory, temporary, web or filtered layers, and layers with a
selection, are written to ``inputs/<name>.gpkg`` in the study folder.
Geometry is written as it is; nothing is reprojected or computed here.
"""
import os
import re

from qgis.core import QgsProject, QgsVectorFileWriter

from ..core import new_study


def _safe(name):
    return re.sub(r"[^0-9A-Za-z_-]+", "_", name).strip("_") or "layer"


def file_for_layer(layer):
    """``(path, layer_name)`` when the layer is a plain file with no filter
    or selection, else None."""
    if layer.providerType() != "ogr" or layer.selectedFeatureCount():
        return None
    if layer.subsetString():
        return None
    path, name = new_study.split_source(layer.source())
    if not os.path.isfile(path):
        return None
    ext = os.path.splitext(path)[1].lower()
    return path, (name if ext == ".gpkg" else None)


def export_layer(layer, study_dir):
    """Write ``layer`` to ``<study>/inputs/<name>.gpkg``.
    Returns ``(path, layer_name)``; raises RuntimeError with a plain message."""
    inputs = os.path.join(study_dir, "inputs")
    os.makedirs(inputs, exist_ok=True)
    name = _safe(layer.name())
    dst = os.path.join(inputs, f"{name}.gpkg")
    opts = QgsVectorFileWriter.SaveVectorOptions()
    opts.driverName = "GPKG"
    opts.layerName = name
    opts.onlySelectedFeatures = bool(layer.selectedFeatureCount())
    res = QgsVectorFileWriter.writeAsVectorFormatV3(
        layer, dst, QgsProject.instance().transformContext(), opts)
    if res[0] != QgsVectorFileWriter.WriterError.NoError:
        raise RuntimeError(f"The layer '{layer.name()}' could not be saved "
                           f"into the study folder: {res[1]}")
    return dst, name


def resolve(layer, study_dir):
    """File and layer name to use for ``layer`` (exporting if needed)."""
    return file_for_layer(layer) or export_layer(layer, study_dir)
