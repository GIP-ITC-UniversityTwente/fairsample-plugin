# SPDX-License-Identifier: GPL-2.0-or-later
"""Step 2: Product. What the map shows (cards), why you are sampling, how big
one place is, and the random seed (Advanced, dice button). All logic is in
``core.design_fields``. Plan mode also asks for the map name; in Check mode
the name stays on the Map & reference page below. There is no control for a
non-probability selector (#19) whatever the purpose is.
"""
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (QButtonGroup, QDoubleSpinBox, QHBoxLayout,
                                 QLabel, QLineEdit, QPushButton,
                                 QRadioButton, QSpinBox, QToolButton,
                                 QVBoxLayout, QWidget)

from ...core import design_fields as df
from ...core import performance as perf
from .map_reference import MapReferencePage
from ..i18n import tr, tr_noop

_CARD_HINT = {"instance": tr_noop("outlines of buildings"),
              "semantic": tr_noop("a map of classes"),
              "classification": tr_noop("damage levels per building")}

# The chosen card must stand out in light and dark themes alike.
CARD_CSS = """
QPushButton#fsCard {
    border: 1px solid palette(mid);
    border-radius: 4px;
    padding: 6px;
}
QPushButton#fsCard:hover { border-color: palette(highlight); }
QPushButton#fsCard:checked {
    border: 2px solid palette(highlight);
    background: palette(highlight);
    color: palette(highlighted-text);
    font-weight: 600;
}
"""


class ProductPage(QWidget):
    def __init__(self, iface=None, parent=None):
        super().__init__(parent)
        self.study_path = None
        self.check_mode = True
        self.on_saved = None
        lay = QVBoxLayout(self)
        self.header = QLabel(tr("What map are you "
                                "checking?"))
        lay.addWidget(self.header)
        self.cards = QButtonGroup(self)
        row = QHBoxLayout()
        cards_box = QWidget()
        cards_box.setLayout(row)
        row.setContentsMargins(0, 0, 0, 0)
        cards_box.setStyleSheet(CARD_CSS)
        for label, task in df.CARDS:
            b = QPushButton(f"{tr(label)}\n{tr(_CARD_HINT[task])}")
            b.setCheckable(True)
            b.setObjectName("fsCard")
            b.setProperty("task", task)
            self.cards.addButton(b)
            row.addWidget(b)
        self.cards.buttons()[0].setChecked(True)
        lay.addWidget(cards_box)

        # Plan mode only (Check mode names the map under Map & reference).
        self.name_label = QLabel(tr("Name of the map the samples are for *"))
        self.name = QLineEdit()
        self.name.setPlaceholderText(tr("e.g. SAM3 roofs Kigali 30 cm"))
        lay.addWidget(self.name_label)
        lay.addWidget(self.name)

        self.purpose_label = QLabel(tr("Why are you sampling?"))
        self.purposes = QButtonGroup(self)
        self.purpose_box = QWidget()
        prow = QVBoxLayout(self.purpose_box)
        prow.setContentsMargins(0, 0, 0, 0)
        for label, value in df.PURPOSES:
            rb = QRadioButton(tr(label))
            rb.setProperty("purpose", value)
            self.purposes.addButton(rb)
            prow.addWidget(rb)
        self.purposes.buttons()[0].setChecked(True)
        self.purposes.buttonToggled.connect(self._purpose_changed)
        self.training_note = QLabel(tr(df.TRAINING_NOTE))
        self.training_note.setWordWrap(True)
        self.training_note.setVisible(False)
        lay.addWidget(self.purpose_label)
        lay.addWidget(self.purpose_box)
        lay.addWidget(self.training_note)

        self.size_label = QLabel(tr("How big is one place to check?"))
        lay.addWidget(self.size_label)
        self.sizes = QButtonGroup(self)
        srow = QHBoxLayout()
        for label, m in df.TILE_SIZES:
            rb = QRadioButton(f"{tr(label)} {m} m")
            rb.setProperty("tile_m", m)
            self.sizes.addButton(rb)
            srow.addWidget(rb)
        self.custom_rb = QRadioButton(tr("Custom"))
        self.sizes.addButton(self.custom_rb)
        self.custom = QDoubleSpinBox()
        self.custom.setRange(1, 100000)
        self.custom.setDecimals(1)
        self.custom.setSuffix(" m")
        self.custom.setValue(df.DEFAULT_TILE)
        self.custom.setEnabled(False)
        self.custom_rb.toggled.connect(self.custom.setEnabled)
        srow.addWidget(self.custom_rb)
        srow.addWidget(self.custom)
        lay.addLayout(srow)
        self._select_size(df.DEFAULT_TILE)

        self.adv = QToolButton()
        self.adv.setText(tr("Advanced: random seed, map sources, cores"))
        self.adv.setCheckable(True)
        self.adv.setAutoRaise(True)
        self.adv.setArrowType(Qt.ArrowType.RightArrow)
        self.adv.setToolButtonStyle(
            Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.adv.setCursor(Qt.CursorShape.PointingHandCursor)
        self.adv.toggled.connect(lambda on: self.adv.setArrowType(
            Qt.ArrowType.DownArrow if on else Qt.ArrowType.RightArrow))
        self.adv_box = QWidget()
        avl = QVBoxLayout(self.adv_box)
        avl.setContentsMargins(0, 0, 0, 0)
        arow = QHBoxLayout()
        arow.setContentsMargins(0, 0, 0, 0)
        self.seed = QSpinBox()
        self.seed.setRange(0, 2147483647)
        dice = QPushButton("\U0001F3B2")
        dice.setToolTip(tr("New random seed"))
        dice.clicked.connect(lambda: self.seed.setValue(df.new_seed()))
        arow.addWidget(QLabel(tr("Seed")))
        arow.addWidget(self.seed)
        arow.addWidget(dice)
        arow.addStretch(1)
        avl.addLayout(arow)
        irow = QHBoxLayout()
        irow.addWidget(QLabel(tr("What was this map made from? (only if not "
                              "in the list)")))
        self.inputs = QLineEdit()
        self.inputs.setPlaceholderText(tr("e.g. vhr_imagery, another_model"))
        irow.addWidget(self.inputs, 1)
        avl.addLayout(irow)
        self.inputs_hint = QLabel(tr(df.INPUTS_HINT))
        self.inputs_hint.setWordWrap(True)
        self.inputs_hint.setStyleSheet("color: gray")
        avl.addWidget(self.inputs_hint)
        self.cores_box = QWidget()
        crow = QHBoxLayout(self.cores_box)
        crow.setContentsMargins(0, 0, 0, 0)
        self.cores = QSpinBox()
        self.cores.setRange(1, perf.max_cores())
        self.cores.setValue(perf.DEFAULT_JOBS)
        self.cores.setToolTip(perf.HINT)
        crow.addWidget(QLabel(tr("Use up to")))
        crow.addWidget(self.cores)
        crow.addWidget(QLabel(tr("cores")))
        crow.addStretch(1)
        self.cores_hint = QLabel(perf.HINT)
        self.cores_hint.setWordWrap(True)
        self.cores_wrap = QWidget()
        cl = QVBoxLayout(self.cores_wrap)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.addWidget(self.cores_box)
        cl.addWidget(self.cores_hint)
        self.adv_box.setVisible(False)
        self.cores_wrap.setVisible(False)
        self.adv.toggled.connect(self.adv_box.setVisible)
        self.adv.toggled.connect(self._cores_visible)
        lay.addWidget(self.adv)
        lay.addWidget(self.adv_box)
        lay.addWidget(self.cores_wrap)

        self.save_btn = QPushButton(tr("Check and save"))
        self.save_btn.clicked.connect(self.save)
        lay.addWidget(self.save_btn)
        self.status = QLabel("")
        self.status.setWordWrap(True)
        lay.addWidget(self.status)

        # Check mode: the map name and reference live here, as before.
        self.map_page = MapReferencePage(iface)
        lay.addWidget(self.map_page)
        lay.addStretch(1)
        self.set_mode(True)

    # -- mode and study ------------------------------------------------
    def set_mode(self, check):
        self.check_mode = check
        self.header.setText(
            tr("What map are you checking?")
            if check else
            tr("What kind of map are the samples "
               "for?"))
        self.size_label.setText(tr("How big is one place to check?") if check
                                else tr("How big is one place to sample?"))
        self.name_label.setVisible(not check)
        self.name.setVisible(not check)
        # Check mode audits an existing map: purpose is validation.
        self.purpose_label.setVisible(not check)
        self.purpose_box.setVisible(not check)
        self.training_note.setVisible(False)
        self.map_page.setVisible(check)
        self._cores_visible()

    def _cores_visible(self, *_):
        # audit.n_jobs only affects the measure stage, so Check mode only.
        self.cores_wrap.setVisible(self.check_mode and self.adv.isChecked())

    def set_study(self, path):
        self.study_path = path
        self.map_page.set_study(path)
        self.status.setText("")
        if not path:
            return
        try:
            f = df.read_fields(path)
        except OSError:
            return
        self._set_task(f.task)
        self._set_purpose(f.purpose)
        self._select_size(f.tile_size_m)
        self.seed.setValue(int(f.seed) if f.seed is not None else 0)
        self.cores.setValue(perf.read_cores(path))
        self.name.setText(f.audit_target or "")
        self.inputs.setText(", ".join(f.target_inputs or []))

    def _set_task(self, task):
        for b in self.cards.buttons():
            b.setChecked(b.property("task") == task)

    def _set_purpose(self, purpose):
        for b in self.purposes.buttons():
            b.setChecked(b.property("purpose") == purpose)

    def _select_size(self, size):
        for b in self.sizes.buttons():
            if b.property("tile_m") is not None and float(
                    b.property("tile_m")) == float(size):
                b.setChecked(True)
                return
        self.custom_rb.setChecked(True)
        self.custom.setValue(float(size))

    def _purpose_changed(self, *_):
        self.training_note.setVisible(
            not self.check_mode and self._purpose() == "training")

    # -- values --------------------------------------------------------
    def _task(self):
        b = self.cards.checkedButton()
        return b.property("task") if b else ""

    def _purpose(self):
        b = self.purposes.checkedButton()
        return b.property("purpose") if b else "validation"

    def _size(self):
        if self.custom_rb.isChecked():
            return self.custom.value()
        b = self.sizes.checkedButton()
        return b.property("tile_m") if b else df.DEFAULT_TILE

    def fields(self):
        return df.DesignFields(
            task=self._task(),
            purpose="validation" if self.check_mode else self._purpose(),
            tile_size_m=self._size(), seed=self.seed.value(),
            audit_target=None if self.check_mode else self.name.text(),
            target_inputs=df.parse_ids(self.inputs.text()))

    def save(self):
        if not self.study_path:
            self._show(tr("Create or open a study first."), False)
            return
        res = df.apply_fields(self.study_path, self.fields())
        if res.ok and self.check_mode:
            msg = res.message
            res = perf.apply_cores(self.study_path, self.cores.value())
            if res.ok:
                res.message = msg
                self.map_page.refresh_advanced()   # the task may have changed
        self._show(res.message, res.ok)
        if res.ok:
            for n in res.notes:
                self.status.setText(self.status.text()
                                    + "<br>" + tr("Note: {note}").format(note=_esc(n)))
            if self.on_saved:
                self.on_saved(res)

    def _show(self, msg, ok):
        if ok:
            self.status.setText(f"<b>{_esc(tr(msg))}</b>")
        else:
            self.status.setText(f"<span style='color:#c62828'>{_esc(tr(msg))}"
                                "</span>")


def _esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))
