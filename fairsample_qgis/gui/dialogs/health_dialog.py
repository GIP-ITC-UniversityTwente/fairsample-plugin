# SPDX-License-Identifier: GPL-2.0-or-later
"""Settings -> Check installation (ADR-18): the health report and repair buttons."""
from qgis.core import Qgis, QgsApplication, QgsTask
from qgis.PyQt.QtCore import pyqtSignal
from qgis.PyQt.QtWidgets import (QApplication, QDialog, QDialogButtonBox, QHBoxLayout,
                                 QLabel, QMessageBox, QPlainTextEdit, QPushButton,
                                 QVBoxLayout)

from ...core import deps, health
from .deps_dialog import InstallTask, choose_pack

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


class HealthDialog(QDialog):
    def __init__(self, target, parent=None):
        super().__init__(parent)
        self.setWindowTitle("FairSample \u2014 check installation")
        self.resize(720, 520)
        self.target = target
        self.lines = []
        self.task = None
        self.install_task = None
        lay = QVBoxLayout(self)
        self.summary = QLabel("Checking ...")
        self.summary.setWordWrap(True)
        lay.addWidget(self.summary)
        self.report = QPlainTextEdit(readOnly=True)
        lay.addWidget(self.report)
        row = QHBoxLayout()
        self.recheck_btn = QPushButton("Check again")
        self.recheck_btn.clicked.connect(self.start_check)
        self.reinstall_btn = QPushButton("Reinstall")
        self.reinstall_btn.setToolTip("Download and install rasterio and the FairSample "
                                      "library again into the plugin's own folder.")
        self.reinstall_btn.clicked.connect(self._reinstall)
        self.file_btn = QPushButton("Install from file...")
        self.file_btn.setToolTip("For PCs without internet: choose the FairSample "
                                 "offline pack (.zip). Nothing is downloaded.")
        self.file_btn.clicked.connect(self._install_from_file)
        self.copy_btn = QPushButton("Copy report for support")
        self.copy_btn.clicked.connect(self.copy_report)
        for b in (self.recheck_btn, self.reinstall_btn, self.file_btn, self.copy_btn):
            row.addWidget(b)
        lay.addLayout(row)
        self.out = QPlainTextEdit(readOnly=True)
        self.out.setMaximumHeight(90)
        self.out.hide()
        lay.addWidget(self.out)
        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)
        self.reinstall_btn.setEnabled(False)

    # -- checking
    def start_check(self):
        """Run the checks in a background task and show them when done."""
        if self.task is not None:
            return
        self.summary.setText("Checking ... this can take up to a minute.")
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
            self.summary.setText("The check did not finish. Use Check again.")
        elif bad:
            self.summary.setText(f"{len(bad)} problem(s) found. Suggested: "
                                 + ", ".join(actions) + ".")
        else:
            self.summary.setText("Everything FairSample needs is installed and working.")
        self.reinstall_btn.setEnabled(health.REINSTALL in actions
                                      and self.install_task is None)

    # -- repair
    def report_text(self):
        return health.format_report(self.lines)

    def copy_report(self):
        QApplication.clipboard().setText(self.report_text())
        self.summary.setText(self.summary.text() + "  Report copied.")

    def _reinstall(self):
        ask = QMessageBox.question(
            self, "Reinstall",
            "This downloads rasterio and the FairSample library again into the "
            "plugin's own folder. Nothing else on your PC changes. Continue?")
        if ask != QMessageBox.StandardButton.Yes:
            return
        self.install_task = InstallTask(self.target, deps.full_plan())
        self.install_task.line.connect(self._on_line)
        self.install_task.taskCompleted.connect(lambda: self._reinstalled(True))
        self.install_task.taskTerminated.connect(lambda: self._reinstalled(False))
        self.out.show()
        self.reinstall_btn.setEnabled(False)
        QgsApplication.taskManager().addTask(self.install_task)

    def _install_from_file(self, checked=False, path=None):
        path = path or choose_pack(self)
        if not path or self.install_task is not None:
            return
        self.install_task = InstallTask(self.target, [], pack=path)
        self.install_task.line.connect(self._on_line)
        self.install_task.taskCompleted.connect(lambda: self._reinstalled(True))
        self.install_task.taskTerminated.connect(lambda: self._reinstalled(False))
        self.out.show()
        self.reinstall_btn.setEnabled(False)
        self.file_btn.setEnabled(False)
        QgsApplication.taskManager().addTask(self.install_task)

    def _on_line(self, text):
        self.out.appendPlainText(text)

    def _reinstalled(self, ok):
        task, self.install_task = self.install_task, None
        self.file_btn.setEnabled(True)
        if not ok and task is not None and task.exc is not None:
            self.out.appendPlainText(str(task.exc))
        self.out.appendPlainText("Reinstalled. Restart QGIS, then check again." if ok
                                 else "Reinstall failed or was cancelled; see above.")
        self.start_check()
