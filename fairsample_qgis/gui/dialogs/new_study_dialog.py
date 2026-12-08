# SPDX-License-Identifier: GPL-2.0-or-later
"""New study: study name, folder and the name of the map (being checked, or
the samples are for; required). Labels follow the mode.
Creates the folder via ``core.new_study``."""
import os

from qgis.PyQt.QtWidgets import (QDialog, QDialogButtonBox, QFileDialog,
                                 QFormLayout, QHBoxLayout, QLabel, QLineEdit,
                                 QPushButton, QVBoxLayout)

from ...core import new_study
from ..i18n import tr


def documents_dir():
    from qgis.PyQt.QtCore import QStandardPaths
    d = QStandardPaths.writableLocation(
        QStandardPaths.StandardLocation.DocumentsLocation)
    return d or os.path.expanduser("~")


class NewStudyDialog(QDialog):
    """``plan`` = "Plan where to collect samples"; else "Check an existing
    map". The labels name the mode so the two are never confused."""

    def __init__(self, parent=None, plan=False):
        super().__init__(parent)
        self.plan = plan
        self.setWindowTitle(tr("New study: plan where to collect samples")
                            if plan else
                            tr("New study: check an existing dataset"))
        self.result_study = None   # core.new_study.Result on success
        self.study_name = ""
        self._folder_edited = False
        lay = QVBoxLayout(self)
        form = QFormLayout()
        self.name = QLineEdit()
        self.name.setPlaceholderText(tr("e.g. Kigali 2026"))
        self.name.textChanged.connect(self._suggest)
        self.target = QLineEdit()
        self.target.setPlaceholderText(tr("e.g. SAM3 roofs Kigali 30 cm"))
        self.folder = QLineEdit()
        self.folder.textEdited.connect(self._mark_edited)
        pick = QPushButton("...")
        pick.clicked.connect(self._pick)
        row = QHBoxLayout()
        row.addWidget(self.folder, 1)
        row.addWidget(pick)
        form.addRow(tr("Study name *"), self.name)
        form.addRow(tr("Folder *"), row)
        form.addRow(tr("Name of the dataset the samples are for *") if plan
                    else tr("Name of the dataset being checked *"), self.target)
        lay.addLayout(form)
        if plan:
            hint = QLabel(tr("The samples will be used to check (or train) "
                             "this dataset. FairSample uses its name to warn you "
                             "when the dataset and the groups come from the "
                             "same data."))
            hint.setWordWrap(True)
            lay.addWidget(hint)
        self.status = QLabel("")
        self.status.setWordWrap(True)
        lay.addWidget(self.status)
        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                              QDialogButtonBox.StandardButton.Cancel)
        bb.accepted.connect(self._create)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)

    def _mark_edited(self, _text):
        self._folder_edited = True

    def _suggest(self, text):
        if not self._folder_edited:
            self.folder.setText(
                new_study.default_folder(text, documents_dir())
                if text.strip() else "")

    def _pick(self):
        d = QFileDialog.getExistingDirectory(self, tr("Study folder"),
                                             self.folder.text())
        if d:
            self.folder.setText(d)
            self._folder_edited = True

    def _create(self):
        res = new_study.create_study(self.name.text(), self.folder.text(),
                                     self.target.text())
        if not res.ok:
            self.status.setText(f"<span style='color:#c62828'>{res.message}"
                                "</span>")
            return
        self.result_study = res
        self.study_name = self.name.text().strip()
        self.accept()
