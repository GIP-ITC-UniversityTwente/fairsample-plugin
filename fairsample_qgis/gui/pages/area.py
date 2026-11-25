# SPDX-License-Identifier: GPL-2.0-or-later
"""Step 1: Area. Pick the area as a layer of the project or a file, and
optionally leave places out (local knowledge, ADR-17). The exclusion is a
mask applied *before* the draw with a required reason (invariant #18); no
tiles are added afterwards. All logic is in ``core.new_study``; a QGIS layer
is written to a file by ``bridge.layer_export``.
"""
import os

from qgis.core import QgsMapLayerProxyModel
from qgis.gui import QgsMapLayerComboBox
from qgis.PyQt.QtWidgets import (QButtonGroup, QCheckBox, QFileDialog,
                                 QHBoxLayout, QLabel, QLineEdit, QPushButton,
                                 QRadioButton, QVBoxLayout, QWidget)

from ...bridge import layer_export
from ...core import new_study

_FLT = "Areas (*.gpkg *.geojson *.json *.shp)"


def _combo():
    box = QgsMapLayerComboBox()
    box.setFilters(QgsMapLayerProxyModel.Filter.PolygonLayer)
    return box


class AreaPage(QWidget):
    def __init__(self, iface=None, parent=None):
        super().__init__(parent)
        self.iface = iface
        self.study_path = None
        self.on_saved = None
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel("<b>Step 1: Area</b><br>Where do you want to "
                             "check the map? Choose the area your team will "
                             "cover."))
        self.group = QButtonGroup(self)
        self.rb_layer = QRadioButton("A layer in this project")
        self.rb_file = QRadioButton("A file on my computer")
        self.rb_layer.setChecked(True)
        self.group.addButton(self.rb_layer)
        self.group.addButton(self.rb_file)
        self.layer_box = _combo()
        self.file_edit = QLineEdit()
        self.file_edit.setPlaceholderText("Shapefile, GeoPackage or GeoJSON")
        browse = QPushButton("...")
        browse.clicked.connect(self._browse)
        lay.addWidget(self.rb_layer)
        lay.addWidget(self.layer_box)
        lay.addWidget(self.rb_file)
        row = QHBoxLayout()
        row.addWidget(self.file_edit, 1)
        row.addWidget(browse)
        lay.addLayout(row)
        self.copy_cb = QCheckBox("Copy files into the study folder "
                                 "(recommended, keeps the study portable)")
        self.copy_cb.setChecked(True)
        lay.addWidget(self.copy_cb)

        self.mask_cb = QCheckBox("Leave some places out: only check inside "
                                 "this layer")
        self.mask_box = _combo()
        self.reason = QLineEdit()
        self.reason.setPlaceholderText("Why are you leaving places out? "
                                       "(required)")
        self.mask_box.setEnabled(False)
        self.reason.setEnabled(False)
        self.mask_cb.toggled.connect(self.mask_box.setEnabled)
        self.mask_cb.toggled.connect(self.reason.setEnabled)
        lay.addWidget(self.mask_cb)
        lay.addWidget(self.mask_box)
        lay.addWidget(self.reason)
        hint = QLabel("This is decided before the places are drawn. You "
                      "cannot add places by hand afterwards.")
        hint.setWordWrap(True)
        lay.addWidget(hint)

        self.save_btn = QPushButton("Check and save")
        self.save_btn.clicked.connect(self.save)
        lay.addWidget(self.save_btn)
        self.status = QLabel("")
        self.status.setWordWrap(True)
        lay.addWidget(self.status)
        lay.addStretch(1)

    def set_study(self, path):
        self.study_path = path
        self.status.setText("")

    def _browse(self):
        path, _ = QFileDialog.getOpenFileName(self, "Choose the area",
                                              self.file_edit.text(), _FLT)
        if path:
            self.file_edit.setText(path)
            self.rb_file.setChecked(True)

    def _area(self, study_dir):
        """Build the core Area; exports QGIS layers into the study folder."""
        a = new_study.Area(copy=self.copy_cb.isChecked())
        if self.rb_layer.isChecked():
            layer = self.layer_box.currentLayer()
            if layer is None:
                return a
            a.aoi, a.aoi_layer = layer_export.resolve(layer, study_dir)
        else:
            a.aoi = self.file_edit.text().strip()
        if self.mask_cb.isChecked():
            layer = self.mask_box.currentLayer()
            if layer is not None:
                a.mask, _name = layer_export.resolve(layer, study_dir)
            a.mask_description = self.reason.text()
        return a

    def save(self):
        if not self.study_path:
            self._show("Create or open a study first.", False)
            return
        study_dir = os.path.dirname(os.path.abspath(self.study_path))
        try:
            area = self._area(study_dir)
        except RuntimeError as exc:
            self._show(str(exc), False)
            return
        res = new_study.apply_area(self.study_path, area)
        self._show(res.message, res.ok)
        if res.ok:
            for n in res.notes:
                self.status.setText(self.status.text() +
                                    f"<br>Note: {_esc(n)}")
            if self.on_saved:
                self.on_saved(res)

    def _show(self, msg, ok):
        if ok:
            self.status.setText(f"<b>{_esc(msg)}</b>")
        else:
            self.status.setText(f"<span style='color:#c62828'>{_esc(msg)}"
                                "</span>")


def _esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))
