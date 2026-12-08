# SPDX-License-Identifier: GPL-2.0-or-later
"""Step 6: load interpreted labels and rejoin them to the sample.

The library's refusals (missing unit_id, duplicates, labels for tiles that
are not in the sample) are shown in full, in plain words; nothing is
guessed or repaired here. All logic is in ``core.labels``.
"""
import os

import dataclasses

from qgis.PyQt.QtWidgets import (QComboBox, QFileDialog, QFormLayout,
                                 QHBoxLayout, QLabel, QLineEdit, QPushButton,
                                 QToolButton, QVBoxLayout, QWidget)

from qgis.core import QgsProject

from ...bridge import label_task
from ...core import audit_fields, point_grid
from .building_labels import BuildingLabelPage
from .field_labels import FieldLabelPage
from .land_cover_labels import LandCoverLabelPage
from ..i18n import tr
from ..widgets import make_drawer


class LabelPage(QWidget):
    def __init__(self, iface=None, parent=None):
        super().__init__(parent)
        self.iface = iface
        self.result = None
        self.study_path = None
        lay = QVBoxLayout(self)
        self.check_note = QLabel(tr(
            "Only needed if you have no reference for the sampled places. "
            "With a reference file chosen on the Product step, go straight to Run "
            "audit."))
        self.check_note.setWordWrap(True)
        self.check_note.setVisible(False)
        lay.addWidget(self.check_note)
        # Something to look at under the places: one Background list with
        # the built-in backgrounds and the person's own layers.
        brow = QHBoxLayout()
        brow.addWidget(QLabel(tr("Background:")))
        self.background = QComboBox()
        self.background.setToolTip(tr(
            "What to show under the places while you label. Choosing one "
            "hides the other backgrounds in the list."))
        self.background.activated.connect(self._background_chosen)
        brow.addWidget(self.background, 1)
        lay.addLayout(brow)
        self.background_hint = QLabel(tr(
            "For satellite imagery, add it to the project as an XYZ layer "
            "(Browser panel: XYZ Tiles, New Connection), then choose it "
            "here. Use only imagery whose terms allow your use."))
        self.background_hint.setWordWrap(True)
        lay.addWidget(self.background_hint)
        # the source's credit, wherever the background is shown
        self.imagery_credit = QLabel("")
        self.imagery_credit.setWordWrap(True)
        self.imagery_credit.setVisible(False)
        lay.addWidget(self.imagery_credit)
        self.osm_note = QLabel(tr(
            "OpenStreetMap is for finding your way. Draw what you see on the "
            "imagery, not the OpenStreetMap outlines. If the dataset you "
            "audit comes from OpenStreetMap, do not use it here."))
        self.osm_note.setWordWrap(True)
        self.osm_note.setVisible(False)
        lay.addWidget(self.osm_note)
        try:
            prj = QgsProject.instance()
            prj.layersAdded.connect(self._layers_changed)
            prj.layersRemoved.connect(self._layers_changed)
        except Exception:  # noqa: BLE001 - outside QGIS (tests)
            pass
        self.field_page = FieldLabelPage(iface)
        lay.addWidget(self.field_page)
        self.building_page = BuildingLabelPage(iface)
        lay.addWidget(self.building_page)
        self.land_page = LandCoverLabelPage(iface)
        lay.addWidget(self.land_page)
        # Labels made outside QGIS (e.g. a field team's CSV): a drawer,
        # closed, so it does not sit between the labelling tools.
        self.elsewhere_btn = QToolButton()
        self.elsewhere_btn.setText(tr("Labels made elsewhere"))
        self.elsewhere_btn.setCheckable(True)
        self.elsewhere_btn.setAutoRaise(True)
        make_drawer(self.elsewhere_btn)
        lay.addWidget(self.elsewhere_btn)
        self.elsewhere = QWidget()
        el = QVBoxLayout(self.elsewhere)
        el.setContentsMargins(0, 0, 0, 0)
        el.addWidget(QLabel(tr("Load the labels you "
                            "interpreted for the sample tiles. Each row must "
                               "keep the <i>unit_id</i> from the sample file.")))
        self.sample_edit = self._row(el, "Sample file (*_design.csv)",
                                     "Choose sample...", "*.csv")
        self.labels_edit = self._row(el, "Labels file (CSV or GIS layer)",
                                     "Choose labels...",
                                     "Labels (*.csv *.gpkg *.geojson *.shp)")
        self.labels_edit.editingFinished.connect(self._fill_columns)
        # Damage: the labels file's columns with the two classes
        self.cols_wrap = QWidget()
        cw = QFormLayout(self.cols_wrap)
        cw.setContentsMargins(0, 0, 0, 0)
        self.map_col = QComboBox()
        self.ref_col = QComboBox()
        for c in (self.map_col, self.ref_col):
            c.setEditable(True)
        cw.addRow(tr("Column with the dataset's class"), self.map_col)
        cw.addRow(tr("Column with the checked class"), self.ref_col)
        hint = QLabel(tr(audit_fields.LABEL_HINT))
        hint.setWordWrap(True)
        cw.addRow(hint)
        el.addWidget(self.cols_wrap)
        self.cols_wrap.setVisible(False)
        self.load_btn = QPushButton(tr("Load labels"))
        self.load_btn.clicked.connect(self.load)
        el.addWidget(self.load_btn)
        self.status = QLabel("")
        self.status.setWordWrap(True)
        el.addWidget(self.status)
        lay.addWidget(self.elsewhere)
        self.elsewhere.setVisible(False)
        self.elsewhere_btn.toggled.connect(self.elsewhere.setVisible)
        lay.addStretch(1)

    def _row(self, lay, caption, button, flt):
        lay.addWidget(QLabel(caption))
        row = QHBoxLayout()
        edit = QLineEdit()
        btn = QPushButton(button)
        btn.clicked.connect(lambda: self._pick(edit, flt))
        row.addWidget(edit, 1)
        row.addWidget(btn)
        lay.addLayout(row)
        return edit

    def _pick(self, edit, flt):
        path, _ = QFileDialog.getOpenFileName(self, tr("Choose file"),
                                              edit.text(), flt)
        if path:
            edit.setText(path)
            if edit is self.labels_edit:
                self._fill_columns()

    def _fill_columns(self):
        """Offer the columns of the chosen labels file (never the map's)."""
        names = []
        p = self.labels_edit.text().strip()
        if p and os.path.exists(p):
            try:
                from qgis.core import QgsVectorLayer
                names = list(QgsVectorLayer(p, "x", "ogr").fields().names())
            except Exception:  # noqa: BLE001
                names = []
        for box in (self.map_col, self.ref_col):
            cur = box.currentText()
            box.clear()
            box.addItems([n for n in names if n != "unit_id"])
            box.setEditText(cur)

    def set_sample(self, folder, name):
        """Pre-fill the sample file from a finished design/check."""
        p = os.path.join(folder, f"{name}_design.csv")
        if name and os.path.exists(p):
            self.sample_edit.setText(p)
        self.field_page.set_sample(folder, name)
        self.building_page.set_sample(folder, name)
        self.land_page.set_sample(folder, name)

    def enter(self):
        """The Label step is shown: the places as outlines (the points and
        the background below must show) and the Background list. A
        convenience that never raises."""
        try:
            from ...bridge import design_layers
            design_layers.label_view()
        except Exception:  # noqa: BLE001
            pass
        self.fill_backgrounds()

    def _excluded(self):
        """The dataset being audited is never a background (blind
        labelling)."""
        if not self.study_path:
            return ()
        try:
            from ...core import map_reference
            return (map_reference.read_saved(self.study_path).predicted,)
        except Exception:  # noqa: BLE001
            return ()

    def fill_backgrounds(self):
        """Fill the Background list and select what is shown now."""
        try:
            from ...bridge import imagery
            items = imagery.choices(exclude=self._excluded())
            now = imagery.current(exclude=self._excluded())
        except Exception:  # noqa: BLE001
            return
        self.background.blockSignals(True)
        self.background.clear()
        self.background.addItem(tr("None"), imagery.NONE)
        for key, title in items:
            self.background.addItem(title, key)
        self.background.setCurrentIndex(max(0, self.background.findData(now)))
        self.background.blockSignals(False)
        self._show_credit(now)

    def _layers_changed(self, *_):
        if self.isVisible():
            self.fill_backgrounds()

    def _background_chosen(self, index):
        from ...bridge import imagery
        key = self.background.itemData(index)
        layer = imagery.show(key, exclude=self._excluded())
        if layer is False:
            self.background_hint.setText(tr(
                "The background could not be added. Check the internet "
                "connection, or add your own imagery layer."))
        self.fill_backgrounds()
        canvas = self.iface.mapCanvas() if self.iface else None
        if canvas is not None:
            canvas.refresh()

    def _show_credit(self, key):
        from ...bridge import imagery
        text = imagery.credit(key) if key else ""
        self.imagery_credit.setText(tr(
            "Credit: %1. Keep this credit on screenshots or maps you "
            "share.").replace("%1", text) if text else "")
        self.imagery_credit.setVisible(bool(text))
        task = (audit_fields.read_task(self.study_path)
                if self.study_path else None)
        self.osm_note.setVisible(imagery.is_map(key) and task == "instance")

    def set_mode(self, check):
        self._check = bool(check)
        self._show_check_note()
        self.building_page.set_mode(check)

    def _show_check_note(self):
        """Buildings only: Damage and Land cover always label at step 6."""
        task = (audit_fields.read_task(self.study_path)
                if self.study_path else None)
        self.check_note.setVisible(getattr(self, "_check", False)
                                   and task == "instance")

    def set_study(self, path):
        self.study_path = path
        self.field_page.set_study(path)
        self.building_page.set_study(path)
        self.land_page.set_study(path)
        self._show_check_note()
        cols = self.label_cols()
        self.cols_wrap.setVisible(cols is not None)
        if cols:
            self.map_col.setEditText(cols[0])
            self.ref_col.setEditText(cols[1])

    def label_cols(self):
        """(map column, checked column) for a Damage study, else None."""
        if not self.study_path:
            return None
        task = audit_fields.read_task(self.study_path)
        if not audit_fields.shows_label_cols(task):
            return None
        f = audit_fields.read_fields(self.study_path)
        return (f.map_col, f.ref_col)

    def _save_cols(self):
        """Damage: save the two column names; (columns, refusal)."""
        if self.label_cols() is None:
            return None, ""
        f = dataclasses.replace(audit_fields.read_fields(self.study_path),
                                map_col=self.map_col.currentText().strip(),
                                ref_col=self.ref_col.currentText().strip())
        res = audit_fields.apply_fields(self.study_path, f)
        if not res.ok:
            return None, res.message
        return (f.map_col, f.ref_col), ""

    def load(self):
        cols, why = self._save_cols()
        if why:
            self.status.setText(
                f"<span style='color:#c62828'><b>{_esc(tr('Not loaded.'))}"
                f"</b> {_esc(tr(why))}</span>")
            return
        self.load_btn.setEnabled(False)
        self.status.setText(tr("Loading..."))
        self._loading = self.labels_edit.text().strip()
        label_task.start_load(self, self._loading,
                              self.sample_edit.text().strip(), self._done,
                              label_cols=cols)

    def _done(self, res):
        self.load_btn.setEnabled(True)
        self.result = res
        if res.ok:
            lines = [f"<b>{_esc(res.message)}</b>"]
            lines += [f"<br>Warning: {_esc(w)}" for w in res.warnings]
            lines += self._use_file()
            self.status.setText("".join(lines))
        else:
            self.status.setText(
                f"<span style='color:#c62828'><b>Not loaded.</b> "
                f"{_esc(res.message)}</span>")

    def _use_file(self):
        """Damage and Land cover: the check reads the loaded file
        (``audit.labels``). Lines for the status."""
        if not self.study_path:
            return []
        task = audit_fields.read_task(self.study_path)
        if task not in ("classification", point_grid.TASK):
            return []
        r = point_grid.use_labels(self.study_path,
                                  getattr(self, "_loading", ""))
        text = tr("The audit will use this file.") if r.ok else r.message
        return ["<br>" + _esc(text)]


def _esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))
