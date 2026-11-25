# SPDX-License-Identifier: GPL-2.0-or-later
"""Step 5: Sample (plan mode). Reads the study file and lists, in plain words,
what is set and what is missing, then offers the existing "Run design" action
(``bridge.run_task``, started by the dock). There is no tool to add places
after the draw (#18), no way around a validation refusal (#19) and no single
fairness score (#12).
"""
from qgis.PyQt.QtWidgets import (QLabel, QMessageBox, QPushButton,
                                 QVBoxLayout, QWidget)

from ...core import sample_summary


class SamplePage(QWidget):
    def __init__(self, iface=None, parent=None):
        super().__init__(parent)
        self.study_path = None
        self.on_run = None      # callable(): the dock starts the design run
        self.summary = sample_summary.Summary()
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel("<b>Step 5: Sample</b><br>Create the sample"))
        self.head = QLabel("")
        self.head.setWordWrap(True)
        lay.addWidget(self.head)
        self.lines = QLabel("")
        self.lines.setWordWrap(True)
        lay.addWidget(self.lines)
        self.run_btn = QPushButton("Run design")
        self.run_btn.clicked.connect(self._run)
        lay.addWidget(self.run_btn)
        self.reason = QLabel("")
        self.reason.setWordWrap(True)
        lay.addWidget(self.reason)
        self.note = QLabel("To include an area, add it as a group (or "
                           "keep only some areas) before the draw. Places "
                           "cannot be added afterwards.")
        self.note.setWordWrap(True)
        lay.addWidget(self.note)
        lay.addStretch(1)
        self.refresh()

    def set_study(self, path):
        self.study_path = path
        self.refresh()

    def refresh(self):
        """Re-read the study file; call when the page is shown."""
        s = sample_summary.summarise(self.study_path)
        self.summary = s
        if s.problem:
            self.head.setText("")
            self.lines.setText("")
        else:
            self.head.setText("<b>Ready to create the sample</b>" if s.ready
                              else "<b>Not ready yet</b>")
            self.lines.setText("<br>".join(
                ("&#10003; " if i.ok else "&#9888; ")
                + f"<b>{i.label}:</b> {_esc(i.text)}" for i in s.items))
        self.run_btn.setEnabled(s.ready)
        self.run_btn.setToolTip(s.reason)
        self.reason.setText(_esc(s.reason))
        return s

    def confirm_replace(self):
        """True when the run may start. If a sample already exists and the
        study changed since, ask; Create new keeps the old files as
        ``<name>_vN``. Nothing is renamed unless every file can be."""
        ex = sample_summary.existing_design(self.study_path)
        if not ex.needs_warning:
            return True
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Warning)
        box.setWindowTitle("Replace the existing sample?")
        box.setText(sample_summary.REPLACE_WARNING)
        box.setInformativeText("Create new keeps the old sample and report "
                               "files with a version number (for example "
                               f"{ex.name}_v1).")
        create = box.addButton("Create new", QMessageBox.ButtonRole.AcceptRole)
        box.addButton("Cancel", QMessageBox.ButtonRole.RejectRole)
        self.confirm_box = box
        self._ask(box)
        if box.clickedButton() is not create:
            return False
        try:
            sample_summary.archive_existing(self.study_path)
        except sample_summary.ArchiveError as exc:
            self.reason.setText(_esc(str(exc)))
            QMessageBox.warning(self, "FairSample", str(exc))
            return False
        return True

    def _ask(self, box):
        box.exec()

    def _run(self):
        if self.summary.ready and self.on_run:
            self.on_run()


def _esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))
