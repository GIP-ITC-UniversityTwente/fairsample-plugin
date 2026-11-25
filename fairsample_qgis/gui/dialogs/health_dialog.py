# SPDX-License-Identifier: GPL-2.0-or-later
"""Settings -> Check installation (ADR-18): the health report and repair buttons.

Install buttons come from a separate module (field build); the official build has none
and shows plain instructions (core/install_help.py) instead.
"""
from qgis.core import Qgis, QgsApplication, QgsTask
from qgis.PyQt.QtCore import Qt, pyqtSignal
from qgis.PyQt.QtWidgets import (QApplication, QDialog, QDialogButtonBox, QHBoxLayout,
                                 QLabel, QPlainTextEdit, QPushButton, QVBoxLayout)

from ...core import deps, health, install_help
from ..i18n import tr

try:  # the official build leaves the install code out: no install buttons then
    from .health_install import InstallMixin
except ImportError:
    class InstallMixin:
        install_task = None
        reinstall_btn = None
        file_btn = None

        def build_install_buttons(self, row):
            pass

        def build_install_output(self, lay):
            pass

        def update_install_buttons(self, actions):
            pass

MARKS = {health.OK: "\u2713", health.WARN: "!", health.FAIL: "\u2717"}


class HealthTask(QgsTask):
    """Runs the checks (they start a subprocess, up to a minute) off the UI thread."""
    finished_lines = pyqtSignal(list)

    def __init__(self, folder, qgis_version):
        super().__init__("FairSample: check installation")
        self.folder, self.qgis_version = folder, qgis_version
        self.lines = []

    def run(self):  # worker thread: no widgets here
        self.lines = health.run_health(self.folder, self.qgis_version)
        return True


class HealthDialog(InstallMixin, QDialog):
    def __init__(self, target, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("FairSample \u2014 check installation"))
        self.resize(720, 520)
        self.target = target
        self.lines = []
        self.task = None
        lay = QVBoxLayout(self)
        self.summary = QLabel(tr("Checking ..."))
        self.summary.setWordWrap(True)
        lay.addWidget(self.summary)
        self.report = QPlainTextEdit(readOnly=True)
        lay.addWidget(self.report)
        row = QHBoxLayout()
        self.recheck_btn = QPushButton(tr("Check again"))
        self.recheck_btn.clicked.connect(self.start_check)
        self.copy_btn = QPushButton(tr("Copy report for support"))
        self.copy_btn.clicked.connect(self.copy_report)
        row.addWidget(self.recheck_btn)
        self.build_install_buttons(row)
        row.addWidget(self.copy_btn)
        lay.addLayout(row)
        self.howto = QLabel()
        self.howto.setWordWrap(True)
        self.howto.setOpenExternalLinks(True)
        self.howto.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        self.howto.hide()
        lay.addWidget(self.howto)
        self.build_install_output(lay)
        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)

    # -- checking
    def start_check(self):
        """Run the checks in a background task and show them when done."""
        if self.task is not None:
            return
        self.summary.setText(tr("Checking ... this can take up to a minute."))
        self.recheck_btn.setEnabled(False)
        self.task = HealthTask(self.target, Qgis.version())
        self.task.taskCompleted.connect(self._check_done)
        self.task.taskTerminated.connect(self._check_done)
        QgsApplication.taskManager().addTask(self.task)

    def _check_done(self):
        task, self.task = self.task, None
        self.show_lines(task.lines if task is not None else [])
        self.recheck_btn.setEnabled(True)

    def check_now(self):
        """Blocking variant (scripts and tests)."""
        self.show_lines(health.run_health(self.target, Qgis.version()))

    def show_lines(self, lines):
        self.lines = lines
        self.report.setPlainText("\n".join(MARKS[ln.status] + " " + ln.text[7:]
                                           for ln in lines))
        bad = health.failed(lines)
        actions = health.repair_actions(lines)
        if not lines:
            self.summary.setText(tr("The check did not finish. Use Check again."))
        elif bad:
            self.summary.setText(tr("{n} problem(s) found. Suggested: {actions}.").format(
                n=len(bad), actions=", ".join(actions)))
        else:
            self.summary.setText(tr("Everything FairSample needs is installed and working."))
        self.update_install_buttons(actions)
        if health.HOWTO in actions:
            names = [s.pip_name for s in deps.missing()]
            self.howto.setText(install_help.instructions_html(names, self.target))
            self.howto.show()
        else:
            self.howto.hide()

    # -- repair
    def report_text(self):
        return health.format_report(self.lines)

    def copy_report(self):
        QApplication.clipboard().setText(self.report_text())
        self.summary.setText(self.summary.text() + "  " + tr("Report copied."))
