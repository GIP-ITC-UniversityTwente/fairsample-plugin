# SPDX-License-Identifier: GPL-2.0-or-later
"""Check mode step 2: the map being checked, the reference, and the name
for the report (required). The coverage question waits on O-1. All logic is
in ``core.map_reference``; the library runs in a QgsTask.
"""
from qgis.PyQt.QtWidgets import (QFileDialog, QFormLayout, QHBoxLayout,
                                 QLabel, QLineEdit, QPushButton, QVBoxLayout,
                                 QWidget)

from ...bridge import map_reference_task
from ...core.map_reference import MapReference, check_inputs

_FLT = "Layers (*.gpkg *.geojson *.shp *.parquet)"


class MapReferencePage(QWidget):
    def __init__(self, iface=None, parent=None):
        super().__init__(parent)
        self.iface = iface
        self.study_path = None
        self.on_saved = None
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel("<b>Step 2: Map and reference</b><br>Which map "
                             "are you checking, and what is it checked "
                             "against?"))
        form = QFormLayout()
        self.pred = self._file_row(form, "Map being checked *")
        self.name = QLineEdit()
        self.name.setPlaceholderText("e.g. SAM3 roofs Kigali 30 cm")
        form.addRow("Name for the report *", self.name)
        self.ref = self._file_row(form, "Checked reference *")
        self.conf_field = QLineEdit()
        self.conf_field.setPlaceholderText("column name (optional)")
        self.conf_min = QLineEdit()
        self.conf_min.setPlaceholderText("e.g. 0.5")
        form.addRow("Confidence column", self.conf_field)
        form.addRow("Only keep confidence >=", self.conf_min)
        lay.addLayout(form)
        self.save_btn = QPushButton("Check and save")
        self.save_btn.clicked.connect(self.save)
        lay.addWidget(self.save_btn)
        self.status = QLabel("")
        self.status.setWordWrap(True)
        lay.addWidget(self.status)
        lay.addStretch(1)

    def _file_row(self, form, caption):
        row = QHBoxLayout()
        edit = QLineEdit()
        btn = QPushButton("...")
        btn.clicked.connect(lambda: self._pick(edit))
        row.addWidget(edit, 1)
        row.addWidget(btn)
        form.addRow(caption, row)
        return edit

    def _pick(self, edit):
        path, _ = QFileDialog.getOpenFileName(self, "Choose file",
                                              edit.text(), _FLT)
        if path:
            edit.setText(path)

    def set_study(self, path):
        self.study_path = path

    def inputs(self):
        txt = self.conf_min.text().strip()
        try:
            cmin = float(txt) if txt else None
        except ValueError:
            cmin = None
        return MapReference(self.pred.text().strip(), self.ref.text().strip(),
                            self.name.text().strip(),
                            self.conf_field.text().strip(), cmin)

    def save(self):
        if not self.study_path:
            self._show("Open or create a study first.", False)
            return
        mr = self.inputs()
        if self.conf_min.text().strip() and mr.confidence_min is None:
            self._show("The confidence limit must be a number, "
                       "for example 0.5.", False)
            return
        problem = check_inputs(mr)
        if problem:
            self._show(problem, False)
            return
        self.save_btn.setEnabled(False)
        self.status.setText("Checking...")
        map_reference_task.start(self, self.study_path, mr, self._done)

    def _done(self, res):
        self.save_btn.setEnabled(True)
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
