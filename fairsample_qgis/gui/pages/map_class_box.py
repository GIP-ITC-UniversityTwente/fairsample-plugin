# SPDX-License-Identifier: GPL-2.0-or-later
"""How the map holds its class, for the labels file (Damage and Land cover).

A small box under the labelling: the map's class field (vector maps), for
Damage the rule (class at the centre of the place, or covering most of it),
and the class for ground the map leaves empty. The values are used only when
the labels file is saved, after the labelling, so the labeller never sees the
map's answer. Saved in ``inputs/map_classes.json`` (``core.map_values``).
"""
from qgis.PyQt.QtWidgets import QComboBox, QFormLayout, QGroupBox, QLabel

from ...core import map_values as mv
from ..i18n import tr

NONE_DATA = ""


class MapClassBox(QGroupBox):
    def __init__(self, damage=True, parent=None):
        super().__init__(tr("The map's class (read when you run the check)")
                         if damage else
                         tr("The map's class (read when you save the labels "
                            "file)"), parent)
        self.damage = damage
        self.study_path = None
        self._loading = False
        form = QFormLayout(self)
        self.hint = QLabel("")
        self.hint.setWordWrap(True)
        form.addRow(self.hint)
        self.field = QComboBox()
        self.field_label = QLabel(tr("Field with the map's class"))
        form.addRow(self.field_label, self.field)
        self.assign = QComboBox()
        self.assign.addItem(tr("At the centre of the place"), "centroid")
        self.assign.addItem(tr("Covering most of the place"), "majority")
        self.assign_label = QLabel(tr("The map's class of a place is"))
        form.addRow(self.assign_label, self.assign)
        self.assign_label.setVisible(damage)
        self.assign.setVisible(damage)
        self.outside = QComboBox()
        form.addRow(tr("Ground the map leaves empty counts as"), self.outside)
        for w in (self.field, self.assign, self.outside):
            w.currentIndexChanged.connect(self._save)

    def set_study(self, path):
        self.study_path = path
        self._loading = True
        try:
            src = mv.read_source(path) if path else mv.MapSource()
            mp = mv.map_path(path) if path else ""
            raster = bool(mp) and mv.is_raster(mp)
            self.field.clear()
            fields = mv.map_fields(mp)
            for f in fields:
                self.field.addItem(f, f)
            if src.field and src.field not in fields:
                self.field.addItem(src.field, src.field)
            if not src.field and fields:
                guess = next((f for f in fields if f.lower() in
                              ("class", "label", "damage", "landcover",
                               "land_cover")), "")
                src.field = guess
            self.field.setCurrentIndex(max(0, self.field.findData(src.field)))
            # chosen on the Product step with the classes; kept here only
            # so a change of rule or outside class saves it unchanged
            self.field.setVisible(False)
            self.field_label.setVisible(False)
            self.assign.setCurrentIndex(max(0, self.assign.findData(
                src.assign)))
            self.outside.clear()
            self.outside.addItem(tr("(not counted: refuse)") if
                                 not self.damage else tr("(no class)"),
                                 NONE_DATA)
            for c in (mv.study_classes(path) if path else []):
                self.outside.addItem(c, c)
            self.outside.setCurrentIndex(max(0, self.outside.findData(
                src.outside)))
            if not mp:
                self.hint.setText(tr("Choose the map under 'Map and "
                                     "reference' first."))
            elif raster:
                self.hint.setText(tr("The map is a raster: the map value "
                                     "of each class is set under 'Classes' "
                                     "on the Product step."))
            elif self.damage:
                self.hint.setText(tr("Only read when you run the check, so "
                                     "the map's answer is never shown while "
                                     "you label."))
            else:
                self.hint.setText(tr("Only used when the labels file is "
                                     "saved, so the map's answer is never "
                                     "shown while you label."))
        finally:
            self._loading = False

    def source(self):
        saved = (mv.read_source(self.study_path).field
                 if self.study_path else "")
        return mv.MapSource(field=saved or self.field.currentData() or "",
                            assign=self.assign.currentData() or "centroid",
                            outside=self.outside.currentData() or "")

    def _save(self, *_):
        if self._loading or not self.study_path:
            return
        try:
            mv.save_source(self.study_path, self.source())
        except mv.FieldLabelError as exc:
            self.hint.setText(str(exc))
