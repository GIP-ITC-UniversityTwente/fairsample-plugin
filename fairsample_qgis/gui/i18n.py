# SPDX-License-Identifier: GPL-2.0-or-later
"""Translation helper for the GUI: one fixed context, English text is the key."""
from qgis.PyQt.QtCore import QCoreApplication

CONTEXT = "FairSample"


def tr(text):
    """The translation of ``text`` for the running QGIS locale (English if none)."""
    return QCoreApplication.translate(CONTEXT, text)


def tr_noop(text):
    """Mark ``text`` for translation without translating it now (the string
    is translated later with ``tr(variable)``). Returns ``text`` unchanged."""
    return text


def _install_core_hook():
    from ..core import i18n as core_i18n
    core_i18n.set_translator(tr)


_install_core_hook()
