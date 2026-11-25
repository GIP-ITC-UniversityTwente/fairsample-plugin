# SPDX-License-Identifier: GPL-2.0-or-later
"""Step 6: load interpreted labels and rejoin them to the sample.

The library's refusals (missing unit_id, duplicates, labels for tiles that
are not in the sample) are shown in full, in plain words; nothing is
guessed or repaired here. All logic is in ``core.labels``.
"""
import os

from qgis.PyQt.QtWidgets import (QFileDialog, QHBoxLayout, QLabel,
                                 QLineEdit, QPushButton, QVBoxLayout, QWidget)

from ...bridge import label_task


class LabelPage(QWidget):
    def __init__(self, iface=None, parent=None):
        super().__init__(parent)
        self.iface = iface
        self.result = None
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel("<b>Step 6: Label</b><br>Load the labels you "
                             "interpreted for the sample tiles. Each row must "
                             "keep the <i>unit_id</i> from the sample file."))
        self.sample_edit = self._row(lay, "Sample file (…_design.csv)",
                                     "Choose sample…", "*.csv")
        self.labels_edit = self._row(lay, "Labels file (CSV or GIS layer)",
                                     "Choose labels…",
                                     "Labels (*.csv *.gpkg *.geojson *.shp)")
        self.load_btn = QPushButton("Load labels")
        self.load_btn.clicked.connect(self.load)
        lay.addWidget(self.load_btn)
        self.status = QLabel("")
        self.status.setWordWrap(True)
        lay.addWidget(self.status)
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
        path, _ = QFileDialog.getOpenFileName(self, "Choose file",
                                              edit.text(), flt)
        if path:
            edit.setText(path)

    def set_sample(self, folder, name):
        """Pre-fill the sample file from a finished design/check."""
        p = os.path.join(folder, f"{name}_design.csv")
        if name and os.path.exists(p):
            self.sample_edit.setText(p)

    def load(self):
        self.load_btn.setEnabled(False)
        self.status.setText("Loading…")
        label_task.start_load(self, self.labels_edit.text().strip(),
                              self.sample_edit.text().strip(), self._done)

    def _done(self, res):
        self.load_btn.setEnabled(True)
        self.result = res
        if res.ok:
            lines = [f"<b>{_esc(res.message)}</b>"]
            lines += [f"<br>Warning: {_esc(w)}" for w in res.warnings]
            self.status.setText("".join(lines))
        else:
            self.status.setText(
                f"<span style='color:#c62828'><b>Not loaded.</b> "
                f"{_esc(res.message)}</span>")


def _esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))
