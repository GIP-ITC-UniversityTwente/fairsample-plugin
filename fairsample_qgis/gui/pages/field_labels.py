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

from qgis.PyQt.QtCore import QCoreApplication
from qgis.PyQt.QtWidgets import (QFileDialog, QHBoxLayout, QLabel,
                                 QPushButton, QVBoxLayout, QWidget)

from ...core import field_labels as fl
from ...core import map_values as mv
from ...core import point_grid as pg
from .map_class_box import MapClassBox


def tr(text):
    return QCoreApplication.translate("FairSample", text)


fl.set_translator(tr)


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
        lay.addWidget(self.place)
        self.class_row = QHBoxLayout()
        lay.addLayout(self.class_row)
        nav = QHBoxLayout()
        self.back_btn = QPushButton(tr("◀ Back"))
        self.zoom_btn = QPushButton(tr("Zoom to place"))
        self.next_btn = QPushButton(tr("Next ▶"))
        self.skip_btn = QPushButton(tr("Can't tell"))
        for b in (self.back_btn, self.zoom_btn, self.next_btn, self.skip_btn):
            nav.addWidget(b)
        lay.addLayout(nav)
        self.back_btn.clicked.connect(lambda: self.move(-1))
        self.next_btn.clicked.connect(lambda: self.move(1))
        self.zoom_btn.clicked.connect(self.zoom)
        self.skip_btn.clicked.connect(self.skip)
        self.counter = QLabel("")
        lay.addWidget(self.counter)
        self.map_box = MapClassBox(damage=True)
        lay.addWidget(self.map_box)
        self.save_btn = QPushButton(tr("Save labels file..."))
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
        try:
            from ...core import design_map, results
            dm = design_map.design_map(results.locate(folder, name))
            self.sample_layer_name = dm.sample.title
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
                              "image; the map's own answer is not shown."))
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
            self.class_row.addWidget(b)
            self.class_buttons.append(b)

    # -- state
    def current(self):
        s = self.session
        return s.order[self.index] if s and s.order else None

    def _refresh(self):
        s = self.session
        on = s is not None
        for b in (self.back_btn, self.zoom_btn, self.next_btn,
                  self.skip_btn, self.save_btn):
            b.setEnabled(on)
        for b in self.class_buttons:
            b.setEnabled(on)
        if not on:
            self.place.setText("")
            self.counter.setText("")
            return
        uid = self.current()
        st = s.status(uid)
        self.place.setText(tr("Place %1 of %2 (unit_id %3)")
                           .replace("%1", str(self.index + 1))
                           .replace("%2", str(len(s.order)))
                           .replace("%3", uid))
        for b in self.class_buttons:
            b.setChecked(st == "done" and s.labels[uid] == b.text())
        self.skip_btn.setStyleSheet("font-weight: bold;" if st == "skipped"
                                    else "")
        self.back_btn.setEnabled(self.index > 0)
        self.next_btn.setEnabled(self.index < len(s.order) - 1)
        c = s.counts()
        self.counter.setText(tr("done %1, skipped %2, remaining %3 of %4")
                             .replace("%1", str(c.done))
                             .replace("%2", str(c.skipped))
                             .replace("%3", str(c.remaining))
                             .replace("%4", str(c.total)))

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
        self.session.skip(self.current())
        self._changed()

    def move(self, step):
        if not self.session:
            return
        self.index = max(0, min(len(self.session.order) - 1,
                                self.index + step))
        self._refresh()
        self.zoom()

    def zoom(self):
        """Zoom the canvas to the current place (the existing sample
        layer); a convenience that never raises."""
        uid = self.current()
        if uid is None or not self.sample_layer_name:
            return
        try:
            from qgis.core import QgsFeatureRequest, QgsProject
            layers = QgsProject.instance().mapLayersByName(
                self.sample_layer_name)
            canvas = self.iface.mapCanvas() if self.iface else None
            if not layers or canvas is None:
                return
            req = QgsFeatureRequest().setFilterExpression(
                '"unit_id" = %s' % int(uid))
            ids = [f.id() for f in layers[0].getFeatures(req)]
            if ids:
                canvas.zoomToFeatureIds(layers[0], ids)
                canvas.refresh()
        except Exception:  # noqa: BLE001
            pass

    def save_file(self):
        if not self.session:
            return
        start = os.path.join(os.path.dirname(fl.labelling_path(
            self.study_path)), "labels.csv")
        path, _ = QFileDialog.getSaveFileName(
            self, tr("Save labels file"), start, "CSV (*.csv)")
        if path:
            self.export_to(path)

    def export_to(self, path):
        """Save the labels; the map's class is added when the library can
        read it. If it cannot, the labels are still saved and the reason is
        shown, so no labelling work is lost."""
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
        text = tr("Saved %1 labelled places to %2. Places marked 'Can't "
                  "tell' are not in the file.").replace(
            "%1", str(n)).replace("%2", path)
        if maps is None:
            text += " " + tr("The map's class is NOT in the file, so the "
                             "check cannot use it yet: %1").replace("%1", why)
        else:
            if notes:
                text += " " + " ".join(notes)
            r = pg.use_labels(self.study_path, path)
            text += " " + (tr("The check will use this file.") if r.ok
                           else r.message)
        self.status.setText(text)
        self.exported_path = path
        return True
