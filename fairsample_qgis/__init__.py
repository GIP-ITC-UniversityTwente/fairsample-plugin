# SPDX-License-Identifier: GPL-2.0-or-later
"""FairSample QGIS plugin: fairness-aware sampling design and bias auditing."""


def classFactory(iface):  # noqa: N802 (QGIS entry point name)
    from .plugin import FairSamplePlugin
    return FairSamplePlugin(iface)
