# SPDX-License-Identifier: GPL-2.0-or-later
"""Install buttons of the health dialog (Reinstall, Install from file).

Field build only: the official build leaves this file out and the health dialog then
shows instructions instead (see health_dialog.py and scripts/make_plugin_zip.py).
"""
from qgis.core import QgsApplication
from qgis.PyQt.QtWidgets import QMessageBox, QPlainTextEdit, QPushButton

from ...core import deps_install, health
from .deps_dialog import InstallTask, choose_pack
from ..i18n import tr


class InstallMixin:
    install_task = None
    reinstall_btn = None
    file_btn = None
    out = None

    def build_install_buttons(self, row):
        self.reinstall_btn = QPushButton(tr("Reinstall"))
        self.reinstall_btn.setToolTip(tr("Download and install rasterio and the FairSample "
                                      "library again into the plugin's own folder."))
        self.reinstall_btn.clicked.connect(self._reinstall)
        self.file_btn = QPushButton(tr("Install from file..."))
        self.file_btn.setToolTip(tr("For PCs without internet: choose the FairSample "
                                 "offline pack (.zip). Nothing is downloaded."))
        self.file_btn.clicked.connect(self._install_from_file)
        row.addWidget(self.reinstall_btn)
        row.addWidget(self.file_btn)
        self.reinstall_btn.setEnabled(False)

    def build_install_output(self, lay):
        self.out = QPlainTextEdit(readOnly=True)
        self.out.setMaximumHeight(90)
        self.out.hide()
        lay.addWidget(self.out)

    def update_install_buttons(self, actions):
        self.reinstall_btn.setEnabled(health.REINSTALL in actions
                                      and self.install_task is None)

    def _reinstall(self):
        plan = deps_install.repair_plan(getattr(self, "lines", []))
        names = [tr("rasterio") if "rasterio" in plan else "",
                 tr("the FairSample library")
                 if any("fairsample" in p for p in plan) else ""]
        ask = QMessageBox.question(
            self, tr("Reinstall"),
            tr("This downloads again into the plugin's own folder: %1. "
               "Nothing else on your PC changes. Continue?").replace(
                "%1", tr(" and ").join(n for n in names if n)))
        if ask != QMessageBox.StandardButton.Yes:
            return
        self.install_task = InstallTask(self.target, plan)
        self.install_task.line.connect(self._on_line)
        self.install_task.taskCompleted.connect(
            lambda: self._reinstalled(True))
        self.install_task.taskTerminated.connect(
            lambda: self._reinstalled(False))
        self.out.show()
        self.reinstall_btn.setEnabled(False)
        QgsApplication.taskManager().addTask(self.install_task)

    def _install_from_file(self, checked=False, path=None):
        path = path or choose_pack(self)
        if not path or self.install_task is not None:
            return
        self.install_task = InstallTask(self.target, [], pack=path)
        self.install_task.line.connect(self._on_line)
        self.install_task.taskCompleted.connect(
            lambda: self._reinstalled(True))
        self.install_task.taskTerminated.connect(
            lambda: self._reinstalled(False))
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
