# SPDX-License-Identifier: GPL-2.0-or-later
"""FairSamplePlugin: menu action, dock, dependency check at startup."""
import os

from qgis.core import QgsApplication, QgsSettings
from qgis.PyQt.QtCore import QCoreApplication, QTranslator, Qt
from qgis.PyQt.QtGui import QAction

from .bridge import log
from .core import deps, freshness
from .core import i18n
from .core.version import PLUGIN_VERSION


class FairSamplePlugin:
    MENU = "&FairSample"

    def __init__(self, iface):
        self.iface = iface
        self.action = None
        self.dock = None
        self.translator = None
        self._install_translator()
        self.deps_folder = deps.deps_dir(QgsApplication.qgisSettingsDirPath())
        # Must happen before anything imports fairsample or rasterio. The
        # bundled library goes first, the deps folder (rasterio) last.
        deps.add_bundle()
        deps.add_to_path(self.deps_folder)
        # Notes which fairsample QGIS loads, for the restart warning.
        freshness.add_hook()

    def _install_translator(self):
        """Load i18n/fairsample_qgis_<lang>.qm for the QGIS interface language
        (English when there is none for it)."""
        locale = QgsSettings().value("locale/userLocale", "") or ""
        lang = i18n.language_for(locale)
        if lang is None:
            return
        path = os.path.join(os.path.dirname(__file__), "i18n",
                            i18n.FILE_STEM + lang + ".qm")
        if not os.path.isfile(path):
            return
        translator = QTranslator()
        if translator.load(path):
            QCoreApplication.installTranslator(translator)
            self.translator = translator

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
        if self.translator is not None:
            QCoreApplication.removeTranslator(self.translator)
            self.translator = None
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
