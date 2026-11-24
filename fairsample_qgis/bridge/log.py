# SPDX-License-Identifier: GPL-2.0-or-later
"""QgsMessageLog helper: everything goes under the "FairSample" tag (ADR-13)."""
from qgis.core import Qgis, QgsMessageLog

TAG = "FairSample"


def info(msg):
    QgsMessageLog.logMessage(str(msg), TAG, Qgis.MessageLevel.Info)


def warning(msg):
    QgsMessageLog.logMessage(str(msg), TAG, Qgis.MessageLevel.Warning)


def error(msg):
    QgsMessageLog.logMessage(str(msg), TAG, Qgis.MessageLevel.Critical)
