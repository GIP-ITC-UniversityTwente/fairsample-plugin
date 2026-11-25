# SPDX-License-Identifier: GPL-2.0-or-later
"""Step 3: Groups. One card per catalogue entry (``core.groups``): tick it to
use it, choose "Sampling and results" or "Results only". All logic is in the
core module. Groups are shown one by one, never combined into a score (#12).
"""
from qgis.PyQt.QtWidgets import (QButtonGroup, QCheckBox, QComboBox,
                                 QFrame, QHBoxLayout, QLabel, QPushButton,
                                 QRadioButton, QScrollArea, QVBoxLayout,
                                 QWidget)

from ...core import groups as gr


def _esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


class _Card(QFrame):
    def __init__(self, entry, on_change):
        super().__init__()
        self.entry = entry
        self.setFrameShape(QFrame.Shape.StyledPanel)
        lay = QVBoxLayout(self)
        top = QHBoxLayout()
        self.tick = QCheckBox(entry.title)
        self.tick.setChecked(entry.default_ticked)
        top.addWidget(self.tick, 1)
        top.addWidget(QLabel("downloads itself" if entry.downloads_itself
                             else "needs a file"))
        lay.addLayout(top)
        if entry.categories:
            lay.addWidget(QLabel(" · ".join(
                c.replace("_", " ") for c in entry.categories)))
        elif entry.hint:
            lay.addWidget(QLabel(entry.hint))
        info = QLabel(_esc(entry.info()))
        info.setWordWrap(True)
        info.setStyleSheet("color: gray")
        info.setToolTip("How is this group made, and what are its limits?")
        lay.addWidget(info)

        self.body = QWidget()
        b = QVBoxLayout(self.body)
        b.setContentsMargins(0, 0, 0, 0)
        row = QHBoxLayout()
        row.addWidget(QLabel("Use for:"))
        self.roles = QButtonGroup(self)
        for role in (gr.DESIGN, gr.REPORT):
            rb = QRadioButton(gr.ROLE_TEXT[role])
            rb.setProperty("role", role)
            self.roles.addButton(rb)
            row.addWidget(rb)
        row.addStretch(1)
        b.addLayout(row)
        self.table = QComboBox()
        if len(entry.class_tables) > 1:
            trow = QHBoxLayout()
            trow.addWidget(QLabel("Detail:"))
            for t in entry.class_tables:
                self.table.addItem(t, t)
            trow.addWidget(self.table)
            trow.addStretch(1)
            b.addLayout(trow)
        lay.addWidget(self.body)
        self.set_value(gr.Choice(entry.id, entry.default_role,
                                 entry.default_class_table))
        self.tick.toggled.connect(self._ticked)
        self.roles.buttonToggled.connect(lambda *_: on_change(self))
        self._ticked(self.tick.isChecked())

    def _ticked(self, on):
        self.body.setEnabled(on)

    def set_value(self, c):
        for b in self.roles.buttons():
            b.setChecked(b.property("role") == c.role)
        i = self.table.findData(c.class_table)
        if i >= 0:
            self.table.setCurrentIndex(i)

    def role(self):
        b = self.roles.checkedButton()
        return b.property("role") if b else gr.DESIGN

    def choice(self):
        return gr.Choice(self.entry.id, self.role(),
                         self.table.currentData() if self.table.count()
                         else None)


class GroupsPage(QWidget):
    def __init__(self, iface=None, parent=None):
        super().__init__(parent)
        self.study_path = None
        self.on_saved = None
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel(
            "<b>Step 3: Groups</b><br>Which communities do you want to "
            "compare?<br>The sample will cover each group fairly, and "
            "results are reported per group."))
        inner = QWidget()
        cl = QVBoxLayout(inner)
        self.cards = []
        for e in gr.catalogue():
            card = _Card(e, self._role_changed)
            self.cards.append(card)
            cl.addWidget(card)
        cl.addStretch(1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(inner)
        lay.addWidget(scroll, 1)
        self.save_btn = QPushButton("Check and save")
        self.save_btn.clicked.connect(self.save)
        lay.addWidget(self.save_btn)
        self.status = QLabel("")
        self.status.setWordWrap(True)
        lay.addWidget(self.status)

    # -- study ---------------------------------------------------------
    def set_study(self, path):
        self.study_path = path
        self.status.setText("")
        if not path:
            return
        saved = gr.read_choices(path)
        for card in self.cards:
            c = saved.get(card.entry.id)
            if saved:
                card.tick.setChecked(c is not None)
            if c is not None:
                card.set_value(c)

    # -- rules ---------------------------------------------------------
    def choices(self):
        return {c.entry.id: c.choice() for c in self.cards
                if c.tick.isChecked()}

    def _role_changed(self, card):
        """Unticking the last 'Sampling and results' flips this one back."""
        ch = self.choices()
        if ch and not any(c.role == gr.DESIGN for c in ch.values()):
            card.set_value(gr.Choice(card.entry.id, gr.DESIGN,
                                     card.choice().class_table))
            self._show(gr.NEEDS_ONE, False)

    # -- save ----------------------------------------------------------
    def save(self):
        if not self.study_path:
            self._show("Create or open a study first.", False)
            return
        res = gr.apply_choices(self.study_path, self.choices())
        self._show(res.message, res.ok)
        if res.ok:
            for n in res.notes:
                self.status.setText(self.status.text()
                                    + f"<br>Note: {_esc(n)}")
            if self.on_saved:
                self.on_saved(res)

    def _show(self, msg, ok):
        if ok:
            self.status.setText(f"<b>{_esc(msg)}</b>")
        else:
            self.status.setText(f"<span style='color:#c62828'>{_esc(msg)}"
                                "</span>")
