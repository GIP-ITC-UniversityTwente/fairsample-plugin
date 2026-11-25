# SPDX-License-Identifier: GPL-2.0-or-later
"""FairSamplePlugin: menu action, dock, dependency check at startup."""
from qgis.core import QgsApplication
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QAction

from .bridge import log
from .core import deps
from .core.version import PLUGIN_VERSION


class FairSamplePlugin:
    MENU = "&FairSample"

    def __init__(self, iface):
        self.iface = iface
        self.action = None
        self.dock = None
        self.deps_folder = deps.deps_dir(QgsApplication.qgisSettingsDirPath())
        # Must happen before anything imports fairsample or rasterio.
        deps.add_to_path(self.deps_folder)

    def initGui(self):  # noqa: N802 (QGIS API)
        self.action = QAction("FairSample", self.iface.mainWindow())
        self.action.setCheckable(True)
        self.action.toggled.connect(self._toggle_dock)
        self.iface.addPluginToMenu(self.MENU, self.action)
        self.iface.addToolBarIcon(self.action)
        log.info(f"FairSample plugin {PLUGIN_VERSION} loaded; deps folder: {self.deps_folder}")
        gone = deps.missing()
        if gone:
            log.warning("Missing packages: " + ", ".join(s.module for s in gone))

    def unload(self):
        if self.dock is not None:
            self.iface.removeDockWidget(self.dock)
            self.dock.deleteLater()
            self.dock = None
        if self.action is not None:
            self.iface.removePluginMenu(self.MENU, self.action)
            self.iface.removeToolBarIcon(self.action)
            self.action = None

    def _toggle_dock(self, visible):
        if self.dock is None:
            from .gui.dock import FairSampleDock
            self.dock = FairSampleDock(self.iface, self.deps_folder)
            self.dock.visibilityChanged.connect(self.action.setChecked)
            self.iface.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.dock)
            if deps.missing():
                self.dock.open_setup_dialog()
        self.dock.setVisible(visible)
