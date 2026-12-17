# SPDX-License-Identifier: GPL-2.0-or-later
"""Step 6a: label the sampled places one by one (Damage / classification).

One place at a time in the fixed order (by unit_id), zoomed on the canvas,
one button per class of the study, "Can't tell", a counter and the export in
the schema the library reads. The map's own prediction is never shown, so the
label is made blind; the map's class per place (``map_label``) is read by the
library only when the file is saved (``core.map_values``). Omission and
commission are not mentioned here and there
is no score. All logic is in ``core.field_labels``.
"""
import os

from qgis.PyQt.QtCore import QCoreApplication, Qt
from qgis.PyQt.QtWidgets import (QFileDialog, QGridLayout, QHBoxLayout, QLabel,
                                 QPushButton, QVBoxLayout, QWidget)

from ...core import field_labels as fl
from ...core import map_values as mv
from .map_class_box import MapClassBox


def tr(text):
    return QCoreApplication.translate("FairSample", text)


fl.set_translator(tr)


CLASS_COLS = 4


class FieldLabelPage(QWidget):
    def __init__(self, iface=None, parent=None):
        super().__init__(parent)
        self.iface = iface
        self.study_path = None
        self.design_csv = None
        self.sample_layer_name = None
        self.session = None
        self.index = 0
        self.exported_path = None
        self.class_buttons = []
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.intro = QLabel("")
        self.intro.setWordWrap(True)
        lay.addWidget(self.intro)
        self.place = QLabel("")
        self.place.setTextFormat(Qt.TextFormat.RichText)
        lay.addWidget(self.place)
        self.class_row = QGridLayout()   # rows of CLASS_COLS buttons
        lay.addLayout(self.class_row)
        nav = QHBoxLayout()
        self.back_btn = QPushButton(tr("Back"))
        self.zoom_btn = QPushButton(tr("Zoom to place"))
        self.next_btn = QPushButton(tr("Next"))
        self.skip_btn = QPushButton(tr("Can't tell"))
        for b in (self.back_btn, self.zoom_btn, self.next_btn, self.skip_btn):
            nav.addWidget(b)
        lay.addLayout(nav)
        self.away_btn = QPushButton(tr("Could not reach this place"))
        self.away_btn.setToolTip(tr(
            "The place cannot be visited (unsafe, private, flooded). The next "
            "reserve place of its group is added to the end of the list."))
        self.away_btn.clicked.connect(self.not_reached)
        self.away_btn.setVisible(False)
        lay.addWidget(self.away_btn)
        self.unfinished_btn = QPushButton(tr("Next unfinished"))
        self.unfinished_btn.setToolTip(tr(
            "Go to the next place with no class yet or marked "
            "\"Can't tell\"."))
        self.unfinished_btn.clicked.connect(self.next_unfinished)
        lay.addWidget(self.unfinished_btn)
        self.back_btn.clicked.connect(lambda: self.move(-1))
        self.next_btn.clicked.connect(lambda: self.move(1))
        self.zoom_btn.clicked.connect(self.zoom)
        self.skip_btn.clicked.connect(self.skip)
        self.counter = QLabel("")
        self.counter.setTextFormat(Qt.TextFormat.RichText)
        lay.addWidget(self.counter)
        self.map_box = MapClassBox(damage=True)
        lay.addWidget(self.map_box)
        self.save_btn = QPushButton(tr("Save a copy of the labels..."))
        self.save_btn.setToolTip(tr(
            "Optional. Run audit writes the labels file itself from your "
            "labelling."))
        self.save_btn.clicked.connect(self.save_file)
        lay.addWidget(self.save_btn)
        self.status = QLabel("")
        self.status.setWordWrap(True)
        lay.addWidget(self.status)
        self._refresh()

    # -- wiring from the dock
    def set_study(self, path):
        self.study_path = path
        self.map_box.set_study(path)
        self._open()

    def set_sample(self, folder, name):
        p = os.path.join(folder, f"{name}_design.csv")
        self.design_csv = p if name and os.path.exists(p) else None
        self.sample_layer_name = None
        self.reserve_layer_name = None
        self._design = (folder, name)
        try:
            from ...core import design_map, results
            dm = design_map.design_map(results.locate(folder, name))
            self.sample_layer_name = dm.sample.title
            if dm.reserves is not None:
                self.reserve_layer_name = dm.reserves.title
        except Exception:  # noqa: BLE001 - zoom is a convenience only
            pass
        self._open()

    def _open(self):
        self.session = None
        self.index = 0
        self.status.setText("")
        # One class per place is the Damage way of labelling; Buildings and
        # Land cover have their own sections on this step.
        from ...core import digitise
        self.setVisible(bool(self.study_path) and digitise._task(
            self.study_path) == fl.SUPPORTED_TASK)
        self.intro.setText(tr("Label each sampled place. Look only at the "
                              "image; the dataset's own answer is not shown."))
        if self.study_path and self.design_csv:
            try:
                self.session = fl.open_session(self.study_path,
                                               self.design_csv)
                first = self.session.first_open()
                if first is None:   # all done: go to a "Can't tell" place
                    first = next((i for i, u in enumerate(self.session.order)
                                  if self.session.status(u) == "skipped"), 0)
                self.index = first
            except fl.FieldLabelError as exc:
                self.intro.setText(str(exc))
        elif self.study_path:
            self.intro.setText(tr("Run the design first to get the "
                                  "places to label."))
        self._build_buttons()
        self._refresh()
        if self.session:
            self.zoom()

    def _build_buttons(self):
        for b in self.class_buttons:
            self.class_row.removeWidget(b)
            b.deleteLater()
        self.class_buttons = []
        if not self.session:
            return
        for c in self.session.classes:
            b = QPushButton(c)
            b.setCheckable(True)
            b.clicked.connect(lambda _=False, cls=c: self.choose(cls))
            self.class_row.addWidget(
                b, *divmod(len(self.class_buttons), CLASS_COLS))
            self.class_buttons.append(b)

    # -- state
    def current(self):
        s = self.session
        return s.order[self.index] if s and s.order else None

    def _refresh(self):
        s = self.session
        on = s is not None
        for b in (self.back_btn, self.zoom_btn, self.next_btn,
                  self.skip_btn, self.save_btn, self.unfinished_btn,
                  self.away_btn):
            b.setEnabled(on)
        for b in self.class_buttons:
            b.setEnabled(on)
        self.away_btn.setVisible(on and s.has_reserves)
        if not on:
            self.place.setText("")
            self.counter.setText("")
            return
        uid = self.current()
        st = s.status(uid)
        if st == "done":
            state = _esc(s.labels[uid])
        elif s.is_inaccessible(uid):
            state = "<b>%s</b>" % _esc(tr("could not reach"))
        else:
            state = "<span style='color:#ef6c00'><b>%s</b></span>" % _esc(
                tr("no class yet") if st == "open" else tr("Can't tell"))
        self.place.setText(_esc(tr("Place %1 of %2 (unit_id %3)")
                                .replace("%1", str(self.index + 1))
                                .replace("%2", str(len(s.order)))
                                .replace("%3", uid))
                           + _esc(reserve_text(s, uid)) + ": " + state)
        for b in self.class_buttons:
            b.setChecked(st == "done" and s.labels[uid] == b.text())
        self.skip_btn.setStyleSheet(
            "font-weight: bold;" if st == "skipped"
            and not s.is_inaccessible(uid) else "")
        self.away_btn.setStyleSheet(
            "font-weight: bold;" if s.is_inaccessible(uid) else "")
        self.back_btn.setEnabled(self.index > 0)
        self.next_btn.setEnabled(self.index < len(s.order) - 1)
        c = s.counts()
        self.counter.setText(tr("done %1, skipped %2, remaining %3 of %4")
                             .replace("%1", str(c.done))
                             .replace("%2", str(c.skipped))
                             .replace("%3", str(c.remaining))
                             .replace("%4", str(c.total)))
        if s.has_reserves:
            self.counter.setText(self.counter.text() + "<br>" + _esc(
                reserve_counts(s)))
        todo = ", ".join(str(i + 1) for i, u in enumerate(s.order)
                         if u not in s.labels and not s.is_inaccessible(u))
        if todo:
            self.counter.setText(self.counter.text() + "<br>" + _esc(
                tr("Unfinished: place %1").replace("%1", todo)))
        self.unfinished_btn.setEnabled(s.next_unfinished(self.index)
                                       is not None)

    def _changed(self):
        try:
            self.session.save()
        except fl.FieldLabelError as exc:
            self.status.setText(str(exc))
        if self.index < len(self.session.order) - 1:
            self.index += 1
        self._refresh()
        self.zoom()

    def choose(self, cls):
        if not self.session:
            return
        try:
            self.session.label(self.current(), cls)
        except fl.FieldLabelError as exc:
            self.status.setText(str(exc))
            return
        self._changed()

    def skip(self):
        if not self.session:
            return
        try:
            self.session.skip(self.current())
        except fl.FieldLabelError as exc:
            self.status.setText(str(exc))
            return
        self._changed()

    def not_reached(self):
        if not self.session:
            return
        uid = self.current()
        try:
            new = self.session.mark_inaccessible(uid)
        except fl.FieldLabelError as exc:
            self.status.setText(str(exc))
            return
        msg = not_reached_text(self.session, uid, new)
        self._changed()
        self.status.setText(msg)

    def next_unfinished(self):
        if not self.session:
            return
        i = self.session.next_unfinished(self.index)
        if i is not None:
            self.index = i
            self._refresh()
            self.zoom()

    def move(self, step):
        if not self.session:
            return
        self.index = max(0, min(len(self.session.order) - 1,
                                self.index + step))
        self._refresh()
        self.zoom()

    def _sample_layer(self):
        """The sampled places layer, added to the project (with the frame,
        as after the draw) when it is not there, and switched on when it
        is hidden. None when it cannot be shown."""
        from qgis.core import QgsProject
        proj = QgsProject.instance()
        layers = proj.mapLayersByName(self.sample_layer_name)
        if not layers and getattr(self, "_design", None):
            from ...bridge import design_layers
            from ...core import results
            design_layers.show(results.locate(*self._design))
            design_layers.label_view(proj)   # outlines, frame off
            layers = proj.mapLayersByName(self.sample_layer_name)
        if not layers:
            return None
        node = proj.layerTreeRoot().findLayer(layers[0].id())
        if node is not None:
            node.setItemVisibilityCheckedParentRecursive(True)
        return layers[0]

    def zoom(self):
        """Zoom the canvas to the current place, loading the sampled places
        layer if needed; a convenience that never raises."""
        uid = self.current()
        if uid is None or not self.sample_layer_name:
            return
        try:
            from qgis.core import QgsFeatureRequest
            canvas = self.iface.mapCanvas() if self.iface else None
            layer = self._sample_layer() if canvas is not None else None
            layers = [layer] if layer is not None else []
            if not layers or canvas is None:
                return
            from qgis.core import QgsProject
            if self.reserve_layer_name:
                layers += QgsProject.instance().mapLayersByName(
                    self.reserve_layer_name)
            req = QgsFeatureRequest().setFilterExpression(
                '"unit_id" = %s' % int(uid))
            for lyr in layers:
                ids = [f.id() for f in lyr.getFeatures(req)]
                if ids:
                    canvas.zoomToFeatureIds(lyr, ids)
                    canvas.refresh()
                    return
        except Exception:  # noqa: BLE001
            pass

    def save_file(self):
        if not self.session:
            return
        start = os.path.join(os.path.dirname(fl.labelling_path(
            self.study_path)), "labels_copy.csv")
        path, _ = QFileDialog.getSaveFileName(
            self, tr("Save a copy of the labels"), start, "CSV (*.csv)")
        if path:
            self.export_to(path)

    def export_to(self, path):
        """Save a copy of the labels (optional: Run check writes the file it
        reads itself); the map's class is added when the library can read
        it. If it cannot, the labels are still saved and the reason is
        shown. The study is not pointed at the copy."""
        why, notes = "", []
        try:
            maps, notes = mv.labels_for(self.study_path,
                                        self.map_box.source(),
                                        self.session.classes)
        except mv.FieldLabelError as exc:
            maps, why = None, str(exc)
        try:
            if maps is not None:
                try:
                    n = fl.export_csv(self.session, self.study_path, path,
                                      map_labels=maps)
                except fl.FieldLabelError as exc:
                    maps, why = None, str(exc)
            if maps is None:
                n = fl.export_csv(self.session, self.study_path, path)
        except fl.FieldLabelError as exc:
            self.status.setText(str(exc))
            return False
        text = tr("Saved %1 labelled places to %2. Places marked \"Can't "
                  "tell\" or not reached are in the file with no class; the "
                  "audit leaves them out.").replace(
            "%1", str(n)).replace("%2", path)
        if maps is None:
            text += " " + tr("The dataset's class is NOT in the file: %1")                 .replace("%1", why)
        elif notes:
            text += " " + " ".join(notes)
        self.status.setText(text)
        self.exported_path = path
        return True


def reserve_text(s, uid) -> str:
    """' (reserve 2 of group X)' for an opened reserve place, else ''."""
    from ...core import groups
    r = s.reserve_rank(uid)
    if not r:
        return ""
    return " " + tr("(reserve %1 of group %2)").replace("%1", str(r)).replace(
        "%2", groups.plain_stratum(s.group_of(uid)))


def reserve_counts(s) -> str:
    n = sum(1 for u in s.order if s.is_inaccessible(u))
    return tr("Could not reach: %1. Reserve places in use: %2.").replace(
        "%1", str(n)).replace("%2", str(s.reserves_used()))


def not_reached_text(s, uid, new) -> str:
    """What happened after 'Could not reach this place'."""
    if new is None:
        return tr("This place is marked as not reached. Its group has no "
                  "reserve place left, so the audit counts it as missing in "
                  "its group.")
    return tr("This place is marked as not reached. Reserve place %1 of its "
              "group was added as place %2 of %3.").replace(
        "%1", str(s.reserve_rank(new))).replace(
        "%2", str(s.order.index(new) + 1)).replace("%3", str(len(s.order)))


def _esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))
