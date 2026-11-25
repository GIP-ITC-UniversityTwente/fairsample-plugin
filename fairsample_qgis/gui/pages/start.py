# SPDX-License-Identifier: GPL-2.0-or-later
"""Step 0: start screen with the two modes (UI_Design §3, ADR-14)."""
from qgis.PyQt.QtCore import pyqtSignal
from qgis.PyQt.QtWidgets import (QButtonGroup, QFrame, QHBoxLayout, QLabel,
                                 QPushButton, QRadioButton, QVBoxLayout, QWidget)
from ..i18n import tr, tr_noop

MODE_CHECK = "check"
MODE_PLAN = "plan"

MODES = [
    (MODE_CHECK, tr_noop("Check an existing map"),
     tr_noop("Find out whether an AI map (e.g. building footprints) works equally well "
             "for different communities.")),
    (MODE_PLAN, tr_noop("Plan where to collect samples"),
     tr_noop("Get a list of places to label so every community is covered fairly.")),
]


class StartPage(QWidget):
    newStudy = pyqtSignal(str)   # mode
    openStudy = pyqtSignal(str)  # mode

    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        title = QLabel(tr("<h3>Welcome to FairSample</h3>What do you want to do?"))
        lay.addWidget(title)
        self.group = QButtonGroup(self)
        for i, (mode, label, text) in enumerate(MODES):
            card = QFrame()
            card.setFrameShape(QFrame.Shape.StyledPanel)
            cl = QVBoxLayout(card)
            rb = QRadioButton(tr(label) + ("   " + tr("(default)") if i == 0 else ""))
            rb.setProperty("mode", mode)
            rb.setChecked(i == 0)
            self.group.addButton(rb)
            desc = QLabel(tr(text))
            desc.setWordWrap(True)
            cl.addWidget(rb)
            cl.addWidget(desc)
            lay.addWidget(card)
        row = QHBoxLayout()
        new_btn = QPushButton(tr("+ New study"))
        open_btn = QPushButton(tr("Open study…"))
        new_btn.clicked.connect(lambda: self.newStudy.emit(self.mode()))
        open_btn.clicked.connect(lambda: self.openStudy.emit(self.mode()))
        row.addWidget(new_btn)
        row.addWidget(open_btn)
        lay.addLayout(row)
        self.recent = QLabel(tr("Recent: none yet"))
        self.recent.setWordWrap(True)
        lay.addWidget(self.recent)
        lay.addStretch(1)

    def mode(self):
        btn = self.group.checkedButton()
        return btn.property("mode") if btn else MODE_CHECK
