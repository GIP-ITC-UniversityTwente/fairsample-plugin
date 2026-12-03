# SPDX-License-Identifier: GPL-2.0-or-later
"""Step 5: Sample (plan mode). Reads the study file and lists, in plain words,
what is set and what is missing, then offers the existing "Run design" action
(``bridge.run_task``, started by the dock). There is no tool to add places
after the draw (#18), no way around a validation refusal (#19) and no single
fairness score (#12).
"""
from qgis.PyQt.QtWidgets import (QCheckBox, QLabel, QMessageBox,
                                 QPushButton, QToolButton, QVBoxLayout,
                                 QWidget)

from ...core import export_fields, sample_summary
from ..i18n import tr
from ..widgets import make_drawer


class SamplePage(QWidget):
    def __init__(self, iface=None, parent=None):
        super().__init__(parent)
        self.study_path = None
        self.on_run = None      # callable(): the dock starts the design run
        self.summary = sample_summary.Summary()
        lay = QVBoxLayout(self)
        self.head = QLabel("")
        self.head.setWordWrap(True)
        lay.addWidget(self.head)
        self.lines = QLabel("")
        self.lines.setWordWrap(True)
        lay.addWidget(self.lines)
        self.existing = QLabel("")
        self.existing.setWordWrap(True)
        lay.addWidget(self.existing)
        self._build_exports(lay)
        self.run_btn = QPushButton(tr("Run design"))
        self.run_btn.clicked.connect(self._run)
        lay.addWidget(self.run_btn)
        self.reason = QLabel("")
        self.reason.setWordWrap(True)
        lay.addWidget(self.reason)
        self.note = QLabel(tr("To include an area, add it as a group (or "
                           "keep only some areas) before the draw. Places "
                              "cannot be added afterwards."))
        self.note.setWordWrap(True)
        lay.addWidget(self.note)
        # Plan mode: the drawn sample (groups, places, chance of selection,
        # map, copies) is shown here, right after the run; plan mode has no
        # Results step.
        from .results import ResultsPage
        self.design_view = ResultsPage(iface)
        self.design_view.setVisible(False)
        lay.addWidget(self.design_view)
        lay.addStretch(1)
        self.refresh()

    def show_design(self, folder, name):
        """Show a drawn sample below the run button; False if unreadable."""
        ok = self.design_view.show_design_only(folder, name)
        self.design_view.setVisible(ok)
        return ok

    def clear_design(self):
        self.design_view.setVisible(False)

    def _build_exports(self, lay):
        """Advanced drawer (closed): output.exports, the extra files."""
        self.adv = QToolButton()
        self.adv.setText(tr("Advanced: extra files to save"))
        self.adv.setCheckable(True)
        self.adv.setAutoRaise(True)
        make_drawer(self.adv)
        self.adv_box = QWidget()
        ab = QVBoxLayout(self.adv_box)
        ab.setContentsMargins(0, 0, 0, 0)
        ab.addWidget(QLabel(tr("Also save:")))
        self.export_boxes = {}
        try:
            allowed = export_fields.allowed()
        except Exception:  # noqa: BLE001 - library missing: no drawer
            allowed = []
        for value, label in export_fields.LABELS:
            if value in allowed:
                cb = QCheckBox(label)
                cb.setChecked(value in export_fields.default()
                              if allowed else False)
                self.export_boxes[value] = cb
                ab.addWidget(cb)
        hint = QLabel(export_fields.HINT)
        hint.setWordWrap(True)
        ab.addWidget(hint)
        self.exports_btn = QPushButton(tr("Save this choice"))
        self.exports_btn.clicked.connect(self.save_exports)
        ab.addWidget(self.exports_btn)
        self.exports_status = QLabel("")
        self.exports_status.setWordWrap(True)
        ab.addWidget(self.exports_status)
        self.adv_box.setVisible(False)
        self.adv.toggled.connect(self.adv_box.setVisible)
        lay.addWidget(self.adv)
        lay.addWidget(self.adv_box)

    def export_fields(self):
        return export_fields.ExportFields(
            [v for v, cb in self.export_boxes.items() if cb.isChecked()])

    def save_exports(self):
        if not self.study_path:
            self.exports_status.setText(tr("Create or open a study first."))
            return
        res = export_fields.apply_fields(self.study_path,
                                         self.export_fields())
        self.exports_status.setText(_esc(res.message))
        if res.ok:
            self.refresh()

    def set_study(self, path):
        self.study_path = path
        self.exports_status.setText("")
        if path:
            try:
                chosen = export_fields.read_fields(path).exports
            except OSError:
                chosen = export_fields.default()
            for v, cb in self.export_boxes.items():
                cb.setChecked(v in chosen)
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
        self.existing.setText(_esc(sample_summary.existing_text(
            self.study_path)) if not s.problem else "")
        self.existing.setVisible(bool(self.existing.text()))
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
        box.setWindowTitle(tr("A sample already exists"))
        box.setText(sample_summary.REPLACE_WARNING)
        box.setInformativeText("Create new keeps the old sample and report "
                               "files with a version number (for example "
                               f"{ex.name}_v1).")
        create = box.addButton(tr("Create new"), QMessageBox.ButtonRole.AcceptRole)
        box.addButton(tr("Cancel"), QMessageBox.ButtonRole.RejectRole)
        self.confirm_box = box
        self._ask(box)
        if box.clickedButton() is not create:
            return False
        try:
            sample_summary.archive_existing(self.study_path)
        except sample_summary.ArchiveError as exc:
            self.reason.setText(_esc(str(exc)))
            QMessageBox.warning(self, tr("FairSample"), str(exc))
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
