# SPDX-License-Identifier: GPL-2.0-or-later
"""The run's report.html in a panel inside QGIS (ADR-11).

QTextBrowser is part of QtWidgets, so it is always there; the report is
simple HTML and tables. ``show_report`` returns False when the panel cannot
render it, and the caller falls back to the browser.
"""
from qgis.PyQt.QtCore import Qt, QUrl
from qgis.PyQt.QtGui import QDesktopServices
from qgis.PyQt.QtWidgets import (QDialog, QHBoxLayout, QPushButton,
                                 QTextBrowser, QVBoxLayout)

from ...core import report_view
from ..i18n import tr


class ReportDialog(QDialog):
    def __init__(self, report_html, parent=None):
        super().__init__(parent)
        self.report_html = report_html
        self.setWindowTitle(tr("FairSample — technical report"))
        self.resize(900, 700)
        lay = QVBoxLayout(self)
        self.browser = QTextBrowser()
        self.browser.setOpenExternalLinks(True)
        lay.addWidget(self.browser)
        row = QHBoxLayout()
        browser_btn = QPushButton(tr("Open in browser"))
        browser_btn.clicked.connect(self.open_in_browser)
        close_btn = QPushButton(tr("Close"))
        close_btn.clicked.connect(self.close)
        row.addWidget(browser_btn)
        row.addStretch(1)
        row.addWidget(close_btn)
        lay.addLayout(row)
        self.browser.setSearchPaths([str(report_html.parent)])
        self.browser.setHtml(report_view.prepare_html(report_html))

    def open_in_browser(self):
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.report_html)))


def show_report(report_html, parent=None):
    """Show the report in a panel; False if it could not be rendered."""
    import pathlib
    try:
        dlg = ReportDialog(pathlib.Path(report_html), parent)
        if not dlg.browser.toPlainText().strip():
            return False
    except Exception:  # unreadable file, missing widget support
        return False
    dlg.setModal(False)
    dlg.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
    dlg.show()
    return True
