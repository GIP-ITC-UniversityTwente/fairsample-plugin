# SPDX-License-Identifier: GPL-2.0-or-later
"""Step 3: Groups. One card per catalogue entry (``core.groups``): tick it to
use it, choose "Sampling and results" or "Results only". All logic is in the
core module. Groups are shown one by one, never combined into a score.
"""
import os

from qgis.core import QgsMapLayerProxyModel, QgsProject
from qgis.gui import QgsFieldComboBox
from qgis.PyQt.QtWidgets import (QButtonGroup, QCheckBox, QComboBox,
                                 QFrame, QHBoxLayout, QLabel, QLineEdit,
                                 QPushButton, QRadioButton,
                                 QSpinBox, QToolButton, QVBoxLayout,
                                 QWidget)

from ...bridge import layer_export
from ...bridge.working_layers import InputLayerComboBox
from ...core import design_fields as _df
from ...core import groups as gr
from ..i18n import tr
from ..widgets import make_drawer

gr_ids = _df.parse_ids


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
        self.groups_label = QLabel(entry.hint)
        self.groups_label.setWordWrap(True)
        lay.addWidget(self.groups_label)
        # Plain description (with the limits); the library's own note on
        # source, resolution and caveats is the tip.
        info = QLabel(_esc(entry.about or entry.info()))
        info.setWordWrap(True)
        info.setStyleSheet("color: gray")
        info.setToolTip(
            "<b>" + _esc(tr("How is this group made, and what are its "
                            "limits?")) + "</b><br>" + _esc(entry.info()))
        lay.addWidget(info)

        self.body = QWidget()
        b = QVBoxLayout(self.body)
        b.setContentsMargins(0, 0, 0, 0)
        row = QHBoxLayout()
        row.addWidget(QLabel(tr("Use for:")))
        self.roles = QButtonGroup(self)
        for role in (gr.DESIGN, gr.REPORT):
            rb = QRadioButton(tr(gr.ROLE_TEXT[role]))
            rb.setProperty("role", role)
            self.roles.addButton(rb)
            row.addWidget(rb)
        row.addStretch(1)
        b.addLayout(row)
        self.table = QComboBox()
        if len(entry.class_tables) > 1:
            trow = QHBoxLayout()
            trow.addWidget(QLabel(tr("Detail:")))
            for t in entry.class_tables:
                self.table.addItem(entry.table_title(t), t)
            trow.addWidget(self.table)
            trow.addStretch(1)
            b.addLayout(trow)
        lay.addWidget(self.body)
        self.set_value(gr.Choice(entry.id, entry.default_role,
                                 entry.default_class_table))
        self.tick.toggled.connect(self._ticked)
        self.roles.buttonToggled.connect(lambda *_: on_change(self))
        self.table.currentIndexChanged.connect(self._show_groups)
        self._ticked(self.tick.isChecked())
        self._show_groups()

    def _ticked(self, on):
        self.body.setEnabled(on)

    def _show_groups(self, *_):
        """The group names of the chosen detail, in plain words."""
        table = self.table.currentData() if self.table.count() else None
        cats = self.entry.plain_categories(table)
        self.groups_label.setText(" · ".join(cats) if cats
                                  else self.entry.hint)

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


class _OwnCard(QFrame):
    """'Your own layer': a polygon layer + a field + a role. The
    library reads the polygons (backend: vector); a text field keeps its
    values as the groups, a number field is split into 2 to 4 groups."""

    def __init__(self):
        super().__init__()
        self.setFrameShape(QFrame.Shape.StyledPanel)
        lay = QVBoxLayout(self)
        self.tick = QCheckBox(tr("Your own layer"))
        lay.addWidget(self.tick)
        lay.addWidget(QLabel(
            tr("Any polygon layer: districts, remoteness, damage, assistance "
               "received.")))
        self.body = QWidget()
        b = QVBoxLayout(self.body)
        b.setContentsMargins(0, 0, 0, 0)
        row = QHBoxLayout()
        row.addWidget(QLabel(tr("Layer:")))
        self.layer_box = InputLayerComboBox()
        self.layer_box.setFilters(QgsMapLayerProxyModel.Filter.PolygonLayer)
        row.addWidget(self.layer_box, 1)
        b.addLayout(row)
        row = QHBoxLayout()
        row.addWidget(QLabel(tr("Field:")))
        self.field_box = QgsFieldComboBox()
        self.field_box.setLayer(self.layer_box.currentLayer())
        row.addWidget(self.field_box, 1)
        b.addLayout(row)
        self.kind_note = QLabel("")
        self.kind_note.setWordWrap(True)
        b.addWidget(self.kind_note)
        row = QHBoxLayout()
        self.bins_label = QLabel(tr("Split the numbers into:"))
        row.addWidget(self.bins_label)
        self.bins = QSpinBox()
        self.bins.setRange(min(gr.OWN_BINS), max(gr.OWN_BINS))
        self.bins.setValue(3)
        self.bins.setSuffix(" groups")
        row.addWidget(self.bins)
        row.addStretch(1)
        b.addLayout(row)
        row = QHBoxLayout()
        row.addWidget(QLabel(tr("Use for:")))
        self.roles = QButtonGroup(self)
        for role in (gr.DESIGN, gr.REPORT):
            rb = QRadioButton(tr(gr.ROLE_TEXT[role]))
            rb.setProperty("role", role)
            self.roles.addButton(rb)
            row.addWidget(rb)
            if role == gr.DESIGN:
                rb.setChecked(True)
        row.addStretch(1)
        b.addLayout(row)
        # Advanced drawer (default closed): assign rule + what it was made from
        self.adv = QToolButton()
        self.adv.setText(tr("Advanced"))
        self.adv.setCheckable(True)
        self.adv.setAutoRaise(True)
        make_drawer(self.adv)
        self.adv_box = QWidget()
        av = QVBoxLayout(self.adv_box)
        av.setContentsMargins(0, 0, 0, 0)
        row = QHBoxLayout()
        row.addWidget(QLabel(gr.ASSIGN_LABEL))
        self.assign = QComboBox()
        for v in gr.assign_values():
            self.assign.addItem(gr.ASSIGN_TEXT.get(v, v), v)
        i = self.assign.findData(gr.assign_default())
        if i >= 0:
            self.assign.setCurrentIndex(i)
        row.addWidget(self.assign, 1)
        av.addLayout(row)
        row = QHBoxLayout()
        row.addWidget(QLabel(tr("What was this layer made from?")))
        self.inputs = QLineEdit()
        self.inputs.setPlaceholderText(tr("only if it came from another dataset"))
        row.addWidget(self.inputs, 1)
        av.addLayout(row)
        hint = QLabel(tr(gr.OWN_INPUTS_HINT))
        hint.setWordWrap(True)
        hint.setStyleSheet("color: gray")
        av.addWidget(hint)
        self.adv_box.setVisible(False)
        self.adv.toggled.connect(self.adv_box.setVisible)
        b.addWidget(self.adv)
        b.addWidget(self.adv_box)
        self.saved_note = QLabel("")
        self.saved_note.setStyleSheet("color: gray")
        self.saved_note.setWordWrap(True)
        b.addWidget(self.saved_note)
        lay.addWidget(self.body)
        self.tick.toggled.connect(self.body.setEnabled)
        self.layer_box.layerChanged.connect(self._layer_changed)
        self.field_box.fieldChanged.connect(self._field_changed)
        self.body.setEnabled(False)
        self._field_changed()

    def _layer_changed(self, layer):
        self.field_box.setLayer(layer)
        self._field_changed()

    def is_number(self):
        layer = self.layer_box.currentLayer()
        name = self.field_box.currentField()
        if layer is None or not name:
            return False
        i = layer.fields().indexOf(name)
        return i >= 0 and layer.fields().at(i).isNumeric()

    def _field_changed(self, *_):
        num = self.is_number()
        self.bins_label.setVisible(num)
        self.bins.setVisible(num)
        self.kind_note.setText(
            "This field holds numbers: they are split into groups."
            if num else "Each different value becomes a group.")

    def role(self):
        b = self.roles.checkedButton()
        return b.property("role") if b else gr.DESIGN

    def set_role(self, role):
        for b in self.roles.buttons():
            b.setChecked(b.property("role") == role)

    def set_value(self, own):
        self.tick.setChecked(own is not None)
        if own is None:
            self.saved_note.setText("")
            return
        self.set_role(own.role)
        i = self.assign.findData(own.assign or gr.assign_default())
        if i >= 0:
            self.assign.setCurrentIndex(i)
        self.inputs.setText(", ".join(own.inputs or []))
        found = (QgsProject.instance().mapLayersByName(own.source_name)
                 if own.source_name else [])
        if found:
            self.layer_box.setLayer(found[0])
            self.field_box.setField(own.field)
        self._field_changed()
        if own.bins and self.is_number():
            self.bins.setValue(own.bins)
        self.saved_note.setText(
            f"Saved in this study: layer '{own.source_name or own.name}', "
            f"field '{own.field}'."
            + ("" if found else " The layer is not in this project."))

    def own(self, study_dir):
        """The OwnLayer to save, None when the card is off, or a plain
        message (str) when the layer cannot be used."""
        if not self.tick.isChecked():
            return None
        layer = self.layer_box.currentLayer()
        if layer is None:
            return "Choose a polygon layer for 'Your own layer'."
        try:
            path, lname = layer_export.resolve(layer, study_dir)
        except RuntimeError as exc:
            return str(exc)
        num = self.is_number()
        return gr.OwnLayer(
            name=gr.own_name(layer.name()), path=path,
            field=self.field_box.currentField(), layer=lname,
            role=self.role(), bins=self.bins.value() if num else None,
            source_name=layer.name(),
            assign=self.assign.currentData(),
            inputs=gr_ids(self.inputs.text()))


class GroupsPage(QWidget):
    def __init__(self, iface=None, parent=None):
        super().__init__(parent)
        self.study_path = None
        self.on_saved = None
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel(
            tr("Which socio-economic or geographic areas do you want to "
               "compare?<br>The sample will cover each group fairly, and "
               "results are reported per group.")))
        inner = QWidget()
        cl = QVBoxLayout(inner)
        self.cards = []
        for e in gr.catalogue():
            card = _Card(e, self._role_changed)
            self.cards.append(card)
            cl.addWidget(card)
        self.own_card = _OwnCard()
        self.own_card.roles.buttonToggled.connect(
            lambda *_: self._role_changed(None))
        self.own_card.tick.toggled.connect(
            lambda *_: self._role_changed(None))
        cl.addWidget(self.own_card)
        # Advanced drawer (default closed): smallest group size
        self.adv = QToolButton()
        self.adv.setText(tr("Advanced: smallest group size"))
        self.adv.setCheckable(True)
        self.adv.setAutoRaise(True)
        make_drawer(self.adv)
        self.adv_box = QWidget()
        av = QVBoxLayout(self.adv_box)
        av.setContentsMargins(0, 0, 0, 0)
        row = QHBoxLayout()
        row.addWidget(QLabel(tr("Smallest group size (places); smaller groups "
                             "are merged")))
        self.min_units = QSpinBox()
        self.min_units.setRange(1, 1000000)
        self.min_units.setValue(gr.min_units_default())
        row.addWidget(self.min_units)
        row.addStretch(1)
        av.addLayout(row)
        self.min_note = QLabel("")
        self.min_note.setWordWrap(True)
        self.min_note.setStyleSheet("color: #c62828")
        self.min_note.setVisible(False)
        av.addWidget(self.min_note)
        self.adv_box.setVisible(False)
        self.adv.toggled.connect(self.adv_box.setVisible)
        cl.addWidget(self.adv)
        cl.addWidget(self.adv_box)
        cl.addStretch(1)
        # the dock scrolls the whole page; no inner scroll area (two
        # scrollbars side by side in a narrow dock)
        cl.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(inner, 1)
        self.save_btn = QPushButton(tr("Check and save"))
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
        self.own_card.set_value(gr.read_own(path))
        n, locked = gr.read_min_units(path)
        self.min_units.setValue(int(n))
        self.min_units.setEnabled(locked is None)
        self.min_note.setText(gr.MIN_LOCKED.format(n=locked)
                              if locked is not None else "")
        self.min_note.setVisible(locked is not None)

    # -- rules ---------------------------------------------------------
    def choices(self):
        return {c.entry.id: c.choice() for c in self.cards
                if c.tick.isChecked()}

    def _role_changed(self, card):
        """Unticking the last 'Sampling and results' flips this one back."""
        ch = self.choices()
        own_on = self.own_card.tick.isChecked()
        own_design = own_on and self.own_card.role() == gr.DESIGN
        if (ch or own_on) and not own_design and not any(
                c.role == gr.DESIGN for c in ch.values()):
            if card is None:
                self.own_card.set_role(gr.DESIGN)
            else:
                card.set_value(gr.Choice(card.entry.id, gr.DESIGN,
                                         card.choice().class_table))
            self._show(tr(gr.NEEDS_ONE), False)

    # -- save ----------------------------------------------------------
    def save(self):
        if not self.study_path:
            self._show(tr("Create or open a study first."), False)
            return
        own = self.own_card.own(os.path.dirname(
            os.path.abspath(self.study_path)))
        if isinstance(own, str):
            self._show(own, False)
            return
        res = gr.apply_choices(
            self.study_path, self.choices(), own,
            min_units=(self.min_units.value()
                       if self.min_units.isEnabled() else gr._UNSET))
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
