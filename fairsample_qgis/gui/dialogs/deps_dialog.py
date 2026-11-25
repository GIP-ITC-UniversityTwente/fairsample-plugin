# SPDX-License-Identifier: GPL-2.0-or-later
"""Dependency dialog: status per package and a one-click install (ADR-03/18)."""
from qgis.core import QgsApplication, QgsTask
from qgis.PyQt.QtCore import pyqtSignal
from qgis.PyQt.QtWidgets import (QDialog, QDialogButtonBox, QFileDialog,
                                 QLabel, QPlainTextEdit, QPushButton, QVBoxLayout)

from ...bridge import log
from ...core import deps, deps_install
from ..i18n import tr


class InstallTask(QgsTask):
    line = pyqtSignal(str)

    def __init__(self, target, packages, pack=None):
        super().__init__("FairSample: install dependencies", QgsTask.Flag.CanCancel)
        self.target, self.packages, self.pack = target, packages, pack
        self.code = None
        self.exc = None

    def run(self):  # worker thread: never touch widgets here
        try:
            if self.pack:  # offline pack: no internet, no git
                self.code = deps_install.install_from_pack(self.target, self.pack,
                                                           log=self.line.emit)
            else:
                self.code = deps_install.install(self.target, self.packages, log=self.line.emit)
        except Exception as e:  # noqa: BLE001 (shown to the user, traceback to log)
            self.exc = e
            return False
        return self.code == 0


def choose_pack(parent):
    """Ask for the offline pack (.zip of wheels); '' if cancelled."""
    path, _ = QFileDialog.getOpenFileName(
        parent, tr("Choose the FairSample offline pack"), "",
        "Offline pack (*.zip);;All files (*)")
    return path


class DepsDialog(QDialog):
    def __init__(self, target, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("FairSample — installation"))
        self.target = target
        self.task = None
        lay = QVBoxLayout(self)
        self.status = QLabel()
        self.status.setWordWrap(True)
        lay.addWidget(self.status)
        self.out = QPlainTextEdit(readOnly=True)
        lay.addWidget(self.out)
        self.install_btn = QPushButton(tr("Install missing packages"))
        self.install_btn.clicked.connect(self._install)
        lay.addWidget(self.install_btn)
        self.file_btn = QPushButton(tr("Install from file..."))
        self.file_btn.setToolTip(tr("For PCs without internet: choose the FairSample "
                                 "offline pack (.zip)."))
        self.file_btn.clicked.connect(self._install_from_file)
        lay.addWidget(self.file_btn)
        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)
        self.refresh()

    def refresh(self):
        rows = deps.check()
        lines = [("✓ " if s.found else "✗ ") + s.pip_name for s in rows]
        gone = deps.missing(rows)
        head = (tr("Everything FairSample needs is installed.") if not gone else
                tr("FairSample needs a few extra packages. They go into a folder in your "
                   "QGIS profile; nothing else on your PC changes."))
        self.status.setText(head + "\n\n" + "   ".join(lines)
                            + "\n\n" + tr("Folder: {folder}").format(folder=self.target))
        self.install_btn.setEnabled(bool(gone) and self.task is None)

    def _install(self):
        try:
            packages = deps_install.install_plan()
        except RuntimeError as e:
            self.out.appendPlainText(str(e))
            log.error(e)
            return
        self.task = InstallTask(self.target, packages)
        self.task.line.connect(self._on_line)
        self.task.taskCompleted.connect(lambda: self._done(True))
        self.task.taskTerminated.connect(lambda: self._done(False))
        self.install_btn.setEnabled(False)
        QgsApplication.taskManager().addTask(self.task)

    def _install_from_file(self, checked=False, path=None):
        path = path or choose_pack(self)
        if not path or self.task is not None:
            return
        self.task = InstallTask(self.target, [], pack=path)
        self.task.line.connect(self._on_line)
        self.task.taskCompleted.connect(lambda: self._done(True))
        self.task.taskTerminated.connect(lambda: self._done(False))
        self.install_btn.setEnabled(False)
        self.file_btn.setEnabled(False)
        QgsApplication.taskManager().addTask(self.task)

    def _on_line(self, text):
        self.out.appendPlainText(text)
        log.info(text)

    def _done(self, ok):
        task, self.task = self.task, None
        if ok:
            msg = "Installed. Restart QGIS if FairSample still reports missing packages."
        elif task is not None and task.exc is not None:
            log.error(repr(task.exc))
            msg = f"Installation failed: {task.exc}"
        else:
            msg = "Installation failed or was cancelled; see the lines above."
        self.out.appendPlainText(msg)
        self.file_btn.setEnabled(True)
        self.refresh()
