# SPDX-License-Identifier: GPL-2.0-or-later
"""Notes on a group or a place (ADR-17 route 4, UR-14).

A note is text only. It never changes a number and cannot add or edit a
place (invariant #18): a place note is accepted only for a place that is
already in the design. All checking is in ``core.notes``.
"""
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (QComboBox, QDialog, QHBoxLayout, QLabel,
                                 QListWidget, QListWidgetItem, QPlainTextEdit,
                                 QPushButton, QVBoxLayout)

from ...core import notes
from ..i18n import tr


class NotesDialog(QDialog):
    def __init__(self, res, parent=None):
        super().__init__(parent)
        self.res = res
        self.path = notes.notes_path(res.folder)
        self.setWindowTitle(tr("FairSample — notes"))
        self.resize(520, 520)
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel(
            tr("Notes are for you and your readers. They never change a "
               "number or the sample.")))

        row = QHBoxLayout()
        self.kind = QComboBox()
        self.kind.addItem(tr("A group"), notes.GROUP)
        self.kind.addItem(tr("A place"), notes.PLACE)
        self.kind.currentIndexChanged.connect(self._fill_keys)
        self.key = QComboBox()
        self.key.setEditable(True)
        row.addWidget(QLabel(tr("Note on")))
        row.addWidget(self.kind)
        row.addWidget(self.key, 1)
        lay.addLayout(row)

        self.text = QPlainTextEdit()
        self.text.setPlaceholderText(tr("Write the note here"))
        lay.addWidget(self.text, 1)

        buttons = QHBoxLayout()
        self.save_btn = QPushButton(tr("Save note"))
        self.save_btn.clicked.connect(self.save_note)
        self.remove_btn = QPushButton(tr("Remove note"))
        self.remove_btn.clicked.connect(self.remove_note)
        buttons.addWidget(self.save_btn)
        buttons.addWidget(self.remove_btn)
        buttons.addStretch(1)
        lay.addLayout(buttons)

        self.message = QLabel()
        self.message.setWordWrap(True)
        lay.addWidget(self.message)

        lay.addWidget(QLabel(tr("<b>Notes so far</b>")))
        self.listing = QListWidget()
        self.listing.itemClicked.connect(self._load_item)
        lay.addWidget(self.listing, 1)

        close = QPushButton(tr("Close"))
        close.clicked.connect(self.accept)
        lay.addWidget(close, 0, Qt.AlignmentFlag.AlignRight)

        self._groups = []
        try:
            self._groups = notes.groups(res)
        except Exception as exc:  # unreadable sidecar: say so, stay usable
            self._say(tr("Could not read the groups: {error}").format(error=exc), error=True)
        self._fill_keys()
        self._refresh()

    # ----------------------------------------------------------- helpers
    def _say(self, text, error=False):
        self.message.setStyleSheet("color: #b71c1c;" if error else "")
        self.message.setText(text)

    def _kind(self):
        return self.kind.currentData()

    def _fill_keys(self):
        self.key.clear()
        if self._kind() == notes.GROUP:
            self.key.addItems(self._groups)
            self.key.setEditable(False)
        else:
            self.key.setEditable(True)
            self.key.lineEdit().setPlaceholderText(tr("Place number (unit_id)"))

    def _refresh(self):
        self.listing.clear()
        try:
            rows = notes.read(self.path)
        except notes.NotesError as exc:
            self._say(str(exc), error=True)
            return
        for n in rows:
            what = "Group" if n.kind == notes.GROUP else "Place"
            item = QListWidgetItem(f"{what} {n.key}: {n.text}")
            item.setData(Qt.ItemDataRole.UserRole, (n.kind, n.key, n.text))
            self.listing.addItem(item)

    def _load_item(self, item):
        kind, key, text = item.data(Qt.ItemDataRole.UserRole)
        self.kind.setCurrentIndex(0 if kind == notes.GROUP else 1)
        if kind == notes.GROUP:
            self.key.setCurrentText(key)
        else:
            self.key.setEditText(key)
        self.text.setPlainText(text)

    # ----------------------------------------------------------- actions
    def save_note(self):
        try:
            note = notes.add(self.path, self.res, self._kind(),
                             self.key.currentText(),
                             self.text.toPlainText())
        except notes.NotesError as exc:
            self._say(str(exc), error=True)
            return False
        self._say(tr("Saved the note on {kind} {key}.").format(kind=note.kind, key=note.key))
        self._refresh()
        return True

    def remove_note(self):
        try:
            gone = notes.remove(self.path, self._kind(),
                                self.key.currentText().strip())
        except notes.NotesError as exc:
            self._say(str(exc), error=True)
            return False
        self._say("Note removed." if gone else "There is no note there.")
        self._refresh()
        return gone
