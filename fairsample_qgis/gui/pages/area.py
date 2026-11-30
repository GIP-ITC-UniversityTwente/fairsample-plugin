# SPDX-License-Identifier: GPL-2.0-or-later
"""Step 1: Area. Pick the area as a layer of the project or a file, and
optionally keep only some areas (local knowledge, ADR-17). The library KEEPS
only places inside the mask; leaving places out is not available yet. It is a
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
from ..i18n import tr, tr_noop

_FLT = "Areas (*.gpkg *.geojson *.json *.shp)"

# The labels name the mode (Check an existing map / Plan where to collect
# samples) so the two are never confused.
KEEP_CHECK = tr_noop(
    "<b>Only check inside these areas (optional)</b>. Add one row per area, "
    "with the reason. With several rows, places inside any of them are kept.")
KEEP_PLAN = tr_noop(
    "<b>Only sample inside these areas (optional)</b>. Add one row per area, "
    "with the reason. With several rows, places inside any of them are kept.")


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
        self.header = QLabel(tr("<b>Step 1: Area</b><br>Where do you want to "
                                "check the map? Choose the area your team will "
                                "cover."))
        lay.addWidget(self.header)
        self.group = QButtonGroup(self)
        self.rb_layer = QRadioButton(tr("A layer in this project"))
        self.rb_file = QRadioButton(tr("A file on my computer"))
        self.rb_layer.setChecked(True)
        self.group.addButton(self.rb_layer)
        self.group.addButton(self.rb_file)
        self.layer_box = _combo()
        self.file_edit = QLineEdit()
        self.file_edit.setPlaceholderText(tr("Shapefile, GeoPackage or GeoJSON"))
        browse = QPushButton("...")
        browse.clicked.connect(self._browse)
        lay.addWidget(self.rb_layer)
        lay.addWidget(self.layer_box)
        lay.addWidget(self.rb_file)
        row = QHBoxLayout()
        row.addWidget(self.file_edit, 1)
        row.addWidget(browse)
        lay.addLayout(row)
        self.copy_cb = QCheckBox(tr("Copy files into the study folder "
                                 "(recommended, keeps the study portable)"))
        self.copy_cb.setChecked(True)
        lay.addWidget(self.copy_cb)

        self.keep_title = QLabel(tr(KEEP_CHECK))
        self.keep_title.setWordWrap(True)
        lay.addWidget(self.keep_title)
        self.mask_rows = QVBoxLayout()
        self._rows = []
        lay.addLayout(self.mask_rows)
        add = QPushButton(tr("Add an area to keep..."))
        add.clicked.connect(lambda: self.add_row())
        lay.addWidget(add)
        hint = QLabel(tr("Places outside every area you keep are left out. "
                      "Marking areas to leave out (for example unsafe places) "
                         "is not available yet. This is decided before the places are drawn. You "
                         "cannot add places by hand afterwards."))
        hint.setWordWrap(True)
        lay.addWidget(hint)

        self.save_btn = QPushButton(tr("Check and save"))
        self.save_btn.clicked.connect(self.save)
        lay.addWidget(self.save_btn)
        self.status = QLabel("")
        self.status.setWordWrap(True)
        lay.addWidget(self.status)
        lay.addStretch(1)

    def set_mode(self, check):
        self.header.setText(
            tr("<b>Step 1: Area</b><br>Where do you want to check the map? "
               "Choose the area your team will cover.") if check else
            tr("<b>Step 1: Area</b><br>Where do you want to collect samples? "
               "Choose the area your team will cover."))
        self.keep_title.setText(tr(KEEP_CHECK if check else KEEP_PLAN))

    def set_study(self, path):
        self.study_path = path
        self.status.setText("")
        self.show_saved_area(path)
        self.clear_rows()
        for m in (new_study.read_masks(path) if path else []):
            self.add_row(file=m.path, layer_name=m.layer, reason=m.reason)

    def show_saved_area(self, path):
        """Show the study's saved area: the project layer that is that file
        when there is one, else the file itself (saving it again keeps it
        where it is, it is not copied twice). Nothing saved: empty."""
        saved, lname = new_study.read_area(path) if path else (None, None)
        self.file_edit.setText("")
        if not saved:
            self.rb_layer.setChecked(True)
            return
        layer = self._project_layer_for(saved, lname)
        if layer is not None:
            self.layer_box.setLayer(layer)
            self.rb_layer.setChecked(True)
        else:
            self.file_edit.setText(saved)
            self.rb_file.setChecked(True)

    def _project_layer_for(self, path, lname):
        """The polygon layer of this project that reads ``path`` (and, for a
        GeoPackage, the same layer), or None."""
        want = os.path.normcase(os.path.abspath(path))
        for i in range(self.layer_box.count()):
            layer = self.layer_box.layer(i)
            if layer is None or layer.providerType() != "ogr":
                continue
            src, name = new_study.split_source(layer.source())
            if os.path.normcase(os.path.abspath(src)) != want:
                continue
            if lname and name and name != lname:
                continue
            return layer
        return None

    def clear_rows(self):
        for row in list(self._rows):
            self.remove_row(row)

    def add_row(self, file=None, layer_name=None, reason=""):
        """One row: a project layer (or a saved file) and its reason."""
        box = QWidget()
        h = QHBoxLayout(box)
        h.setContentsMargins(0, 0, 0, 0)
        combo = _combo()
        saved = None
        if file:
            saved = (file, layer_name)
            combo.setAllowEmptyLayer(True, os.path.basename(file))
            combo.setLayer(None)
        edit = QLineEdit(reason)
        edit.setPlaceholderText(tr("Why only this area? (e.g. 'built-up area "
                                "2020', 'project districts')"))
        rm = QPushButton(tr("Remove"))
        h.addWidget(combo, 2)
        h.addWidget(edit, 2)
        h.addWidget(rm)
        row = {"widget": box, "combo": combo, "reason": edit,
               "saved": saved}
        rm.clicked.connect(lambda: self.remove_row(row))
        self._rows.append(row)
        self.mask_rows.addWidget(box)
        return row

    def remove_row(self, row):
        if row in self._rows:
            self._rows.remove(row)
        row["widget"].setParent(None)
        row["widget"].deleteLater()

    def masks(self, study_dir):
        """core Mask list from the rows; exports QGIS layers as needed."""
        out = []
        for row in self._rows:
            layer = row["combo"].currentLayer()
            if layer is not None:
                path, name = layer_export.resolve(layer, study_dir)
            elif row["saved"]:
                path, name = row["saved"]
            else:
                raise RuntimeError("Choose a layer for each area to keep, "
                                   "or remove the row.")
            out.append(new_study.Mask(path, row["reason"].text(), name))
        return out

    def _browse(self):
        path, _ = QFileDialog.getOpenFileName(self, tr("Choose the area"),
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
        a.masks = self.masks(study_dir)
        return a

    def save(self):
        if not self.study_path:
            self._show(tr("Create or open a study first."), False)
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
                                    "<br>" + tr("Note: {note}").format(note=_esc(n)))
            if self.on_saved:
                self.on_saved(res)

    def _show(self, msg, ok):
        if ok:
            self.status.setText(f"<b>{_esc(tr(msg))}</b>")
        else:
            self.status.setText(f"<span style='color:#c62828'>{_esc(tr(msg))}"
                                "</span>")


def _esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))
