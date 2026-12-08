# SPDX-License-Identifier: GPL-2.0-or-later
"""Step 0: start screen. One card per mode, each with its own New button;
one Open button (the study's mode comes from Recent, or the person is asked);
the recent studies as a list, one per line."""
import os

from qgis.PyQt.QtCore import Qt, pyqtSignal
from qgis.PyQt.QtGui import QCursor
from qgis.PyQt.QtWidgets import (QFrame, QHBoxLayout, QLabel, QPushButton,
                                 QToolTip, QVBoxLayout, QWidget)
from ..i18n import tr, tr_noop

MODE_CHECK = "check"
MODE_PLAN = "plan"

# mode, card title, one-sentence description, New button
MODES = [
    (MODE_CHECK, tr_noop("Audit an existing dataset"),
     tr_noop("Find out whether a dataset (for example building footprints from AI) "
             "works equally well for different socio-economic or geographic areas."),
     tr_noop("New audit")),
    (MODE_PLAN, tr_noop("Plan where to collect samples"),
     tr_noop("Get a list of places to label so every socio-economic or geographic area is "
             "covered fairly."),
     tr_noop("New plan")),
]


class StartPage(QWidget):
    newStudy = pyqtSignal(str)   # mode
    openStudy = pyqtSignal()     # the dock finds the mode for the chosen file
    openRecent = pyqtSignal(str, str)  # study path, mode

    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        title = QLabel(
            tr("<h3>Welcome to FairSample</h3>What do you want to do?"))
        lay.addWidget(title)
        self.new_buttons = {}
        for mode, label, text, button in MODES:
            card = QFrame()
            card.setFrameShape(QFrame.Shape.StyledPanel)
            cl = QVBoxLayout(card)
            head = QLabel("<b>" + _esc(tr(label)) + "</b>")
            desc = QLabel(tr(text))
            desc.setWordWrap(True)
            btn = QPushButton(tr(button))
            btn.clicked.connect(lambda _=False, m=mode: self.newStudy.emit(m))
            self.new_buttons[mode] = btn
            row = QHBoxLayout()
            row.addStretch(1)
            row.addWidget(btn)
            cl.addWidget(head)
            cl.addWidget(desc)
            cl.addLayout(row)
            lay.addWidget(card)
        self.open_btn = QPushButton(tr("Open study..."))
        self.open_btn.clicked.connect(self.openStudy.emit)
        orow = QHBoxLayout()
        orow.addWidget(self.open_btn)
        orow.addStretch(1)
        lay.addLayout(orow)
        self.recent = QLabel(tr("Recent: none yet"))
        self.recent.setTextFormat(Qt.TextFormat.RichText)
        self.recent.linkActivated.connect(self._recent_clicked)
        self.recent.linkHovered.connect(self._recent_hovered)
        lay.addWidget(self.recent)
        lay.addStretch(1)
        self._recent_items = []

    def set_recent(self, items):
        """``items``: [{path, mode, name}], newest first (core.recent). The
        name reopens the study in the mode it was last used in (shown in bold);
        'check' and 'plan' open it in that mode. The full path shows on hover."""
        self._recent_items = list(items)
        if not items:
            self.recent.setText(tr("Recent: none yet"))
            return
        rows = []
        for i, it in enumerate(items):
            modes = []
            for m, word in ((MODE_CHECK, tr("audit")), (MODE_PLAN, tr("plan"))):
                link = f"<a href='{i}:{m}'>{_esc(word)}</a>"
                modes.append(f"<b>{link}</b>" if it["mode"] == m else link)
            rows.append(f"<tr><td><a href='{i}'>{_esc(it['name'] or it['path'])}</a>"
                        f"</td><td style='padding-left:16px'>{' '.join(modes)}</td></tr>")
        self.recent.setText("<b>" + _esc(tr("Recent:")) + "</b>"
                            "<table cellspacing='2'>" + "".join(rows) + "</table>")

    def mode_of(self, path):
        """The mode a recent study was last used in, or None."""
        key = _norm(path)
        for it in self._recent_items:
            if _norm(it["path"]) == key:
                return it["mode"]
        return None

    def _item(self, href):
        try:
            return self._recent_items[int(str(href).split(":")[0])]
        except (ValueError, IndexError):
            return None

    def _recent_clicked(self, href):
        it = self._item(href)
        if not it:
            return
        mode = str(href).partition(":")[2]
        self.openRecent.emit(it["path"], mode if mode in (MODE_CHECK, MODE_PLAN)
                             else it["mode"])

    def _recent_hovered(self, href):
        it = self._item(href)
        if it:
            QToolTip.showText(QCursor.pos(), it["path"], self.recent)
        else:
            QToolTip.hideText()


def _norm(path):
    return os.path.normcase(os.path.abspath(str(path)))


def _esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))
