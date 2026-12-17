# SPDX-License-Identifier: GPL-2.0-or-later
"""Step 6a (Land cover): give a class to each point of a grid in every place.

One place at a time in the fixed order (by unit_id). The canvas zooms to the
place and shows its 25 points (numbered 1..25, with the class chosen so far).
Click a point, then a class button or press the class's number key. A place
is finished when every point has a class; "Can't tell" skips the whole place.
The map's own classes are never shown (blind). All logic is in
``core.point_grid``.
"""
from qgis.PyQt.QtCore import QCoreApplication, Qt
from qgis.PyQt.QtGui import QKeySequence, QShortcut
from qgis.PyQt.QtWidgets import (QFileDialog, QGridLayout, QHBoxLayout, QLabel,
                                 QPushButton, QVBoxLayout, QWidget)

from ...bridge import working_layers
from ...core import field_labels
from ...core import map_values as mv
from ...core import point_grid as pg
from .building_labels import _alive
from .field_labels import not_reached_text, reserve_counts, reserve_text
from .map_class_box import MapClassBox
from ...core.field_labels import FieldLabelError

LAYER_TITLE = "Land cover points"
PALETTE = ["#2e7d32", "#f9a825", "#6d4c41", "#1565c0", "#8e24aa", "#00838f",
           "#ef6c00", "#455a64", "#c2185b"]


def tr(text):
    return QCoreApplication.translate("FairSample", text)


field_labels.set_translator(tr)


def subset_for(uid) -> str:
    try:
        return '"unit_id" = %d' % int(uid)
    except ValueError:
        return '"unit_id" = \'%s\'' % str(uid).replace("'", "''")


CLASS_COLS = 4


class LandCoverLabelPage(QWidget):
    def __init__(self, iface=None, parent=None):
        super().__init__(parent)
        self.iface = iface
        self.study_path = None
        self.session = None
        self.layer = None
        self.index = 0
        self.point = 1
        self.tool = None
        self.class_buttons = []
        self._keys = []
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.intro = QLabel("")
        self.intro.setWordWrap(True)
        lay.addWidget(self.intro)
        self.place = QLabel("")
        lay.addWidget(self.place)
        self.point_label = QLabel("")
        lay.addWidget(self.point_label)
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
        self.away_btn.setVisible(False)
        lay.addWidget(self.away_btn)
        self.unfinished_btn = QPushButton(tr("Next unfinished"))
        self.unfinished_btn.setToolTip(tr(
            "Go to the next place with no class yet or marked "
            "\"Can't tell\"."))
        lay.addWidget(self.unfinished_btn)
        self.pick_btn = QPushButton(tr("Click a point on the map"))
        self.pick_btn.setCheckable(True)
        lay.addWidget(self.pick_btn)
        self.counter = QLabel("")
        self.counter.setWordWrap(True)
        lay.addWidget(self.counter)
        self.map_box = MapClassBox(damage=False)
        lay.addWidget(self.map_box)
        self.save_btn = QPushButton(tr("Save labels file..."))
        lay.addWidget(self.save_btn)
        self.status = QLabel("")
        self.status.setWordWrap(True)
        lay.addWidget(self.status)
        self.back_btn.clicked.connect(lambda: self.move(-1))
        self.next_btn.clicked.connect(lambda: self.move(1))
        self.zoom_btn.clicked.connect(self.zoom)
        self.unfinished_btn.clicked.connect(self.next_unfinished)
        self.skip_btn.clicked.connect(self.cant_tell)
        self.away_btn.clicked.connect(self.not_reached)
        self.pick_btn.clicked.connect(self.toggle_pick)
        self.save_btn.clicked.connect(self.save_file)
        self.setVisible(False)
        self._refresh()

    # -- wiring from the dock
    def set_study(self, path):
        self.study_path = path
        self.map_box.set_study(path)
        self._open()

    def set_sample(self, folder, name):
        self._open()

    def _open(self):
        self._stop_pick()
        self.session = None
        self.index, self.point = 0, 1
        self.status.setText("")
        show = False
        if self.study_path:
            show = pg.digitise._task(self.study_path) == pg.TASK
        self.setVisible(show)
        if show:
            self.intro.setText(tr(
                "Look at each point on the image and give it one class: "
                "click the point, then a class button or the class's "
                "number key. A place is finished when all its points have "
                "a class; if you cannot tell, press \"Can't tell\" for the "
                "whole place. Only the image is shown, not the dataset's own "
                "answer."))
            try:
                self.session = pg.open_session(self.study_path)
                pg.ensure_points(self.session)
                first = self.session.first_open()
                self.index = first if first is not None else 0
                self._load_layer()
            except FieldLabelError as exc:
                self.intro.setText(str(exc))
                self.session = None
            except Exception as exc:  # noqa: BLE001 - e.g. missing libs
                self.intro.setText(tr("The point grid is not available: "
                                      "%1").replace("%1", str(exc)))
                self.session = None
        self._build_buttons()
        self._next_point(first=True)
        self._refresh()
        if self.session:
            self._show_place()

    # -- the points layer
    def _load_layer(self):
        from qgis.core import (QgsCoordinateReferenceSystem, QgsProject,
                               QgsVectorLayer)
        uri = "%s|layername=%s" % (self.session.points_file.replace(
            "\\", "/"), pg.LAYER)
        proj = QgsProject.instance()
        for lyr in proj.mapLayers().values():
            if lyr.name() == LAYER_TITLE and lyr.source().startswith(
                    uri.split("|")[0]):
                self.layer = lyr
                working_layers.mark(lyr)
                break
        else:
            self.layer = QgsVectorLayer(uri, LAYER_TITLE, "ogr")
            if self.layer.isValid():
                working_layers.mark(self.layer)
                self.layer.setCrs(QgsCoordinateReferenceSystem.fromProj(
                    self.session.crs))
                proj.addMapLayer(self.layer)
        if not self.layer.isValid():
            raise FieldLabelError(tr("The points file could not be "
                                     "opened."))
        self._style()

    def _style(self):
        """Numbered points coloured by the class chosen so far; a point with
        none is white. A convenience; never raises."""
        try:
            from qgis.core import (QgsCategorizedSymbolRenderer,
                                   QgsPalLayerSettings, QgsRendererCategory,
                                   QgsSymbol, QgsTextFormat,
                                   QgsVectorLayerSimpleLabeling)
            from qgis.core import Qgis
            from qgis.PyQt.QtGui import QColor

            def sym(color):
                s = QgsSymbol.defaultSymbol(Qgis.GeometryType.Point)
                s.setColor(QColor(color))
                s.setSize(4)
                return s
            cats = [QgsRendererCategory("", sym("#ffffff"), tr("not set"))]
            for i, c in enumerate(self.session.point_classes):
                cats.append(QgsRendererCategory(
                    c, sym(PALETTE[i % len(PALETTE)]), c))
            self.layer.setRenderer(QgsCategorizedSymbolRenderer("class",
                                                                cats))
            lab = QgsPalLayerSettings()
            lab.fieldName = ('"point_id" || CASE WHEN "class" <> \'\' THEN '
                             '\': \' || "class" ELSE \'\' END')
            lab.isExpression = True
            fmt = QgsTextFormat()
            fmt.setSize(9)
            lab.setFormat(fmt)
            self.layer.setLabeling(QgsVectorLayerSimpleLabeling(lab))
            self.layer.setLabelsEnabled(True)
            self.layer.triggerRepaint()
        except Exception:  # noqa: BLE001
            pass

    def _live_layer(self):
        """The points layer. QGIS deletes a layer removed from the project
        (by the user or a new project); the old reference is then dead, so
        the file is opened again (no class is lost: it is on disk)."""
        if _alive(self.layer):
            return self.layer
        self.layer = None
        self._stop_pick()   # its map tool points at the dead layer
        if self.session is None:
            return None
        try:
            self._load_layer()
            self.layer.setSubsetString(subset_for(self.current()))
        except FieldLabelError as exc:
            self.status.setText(str(exc))
            self.layer = None
        return self.layer

    def _show_place(self):
        """Only this place's points are shown; zoom to the place."""
        lyr = self._live_layer()
        if lyr is not None:
            lyr.setSubsetString(subset_for(self.current()))
        self.zoom()

    # -- the class buttons and number keys
    def _build_buttons(self):
        for b in self.class_buttons:
            self.class_row.removeWidget(b)
            b.deleteLater()
        for sc in self._keys:
            sc.setParent(None)
            sc.deleteLater()
        self.class_buttons, self._keys = [], []
        if not self.session:
            return
        for i, c in enumerate(self.session.point_classes):
            b = QPushButton("%d  %s" % (i + 1, c) if i < 9 else c)
            b.clicked.connect(lambda _=False, cls=c: self.choose(cls))
            self.class_row.addWidget(
                b, *divmod(len(self.class_buttons), CLASS_COLS))
            self.class_buttons.append(b)
            if i < 9:
                sc = QShortcut(QKeySequence(str(i + 1)), self)
                sc.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
                sc.activated.connect(lambda cls=c: self.choose(cls))
                self._keys.append(sc)

    # -- picking a point on the map
    def toggle_pick(self):
        if self.pick_btn.isChecked():
            self._start_pick()
        else:
            self._stop_pick()

    def _start_pick(self):
        canvas = self.iface.mapCanvas() if self.iface else None
        if canvas is None or self._live_layer() is None:
            self.pick_btn.setChecked(False)
            return
        try:
            from qgis.gui import QgsMapToolIdentifyFeature
            self.tool = QgsMapToolIdentifyFeature(canvas, self.layer)
            self.tool.featureIdentified.connect(self._identified)
            canvas.setMapTool(self.tool)
        except Exception:  # noqa: BLE001
            self.pick_btn.setChecked(False)

    def _stop_pick(self):
        if self.tool is not None:
            try:
                self.tool.deactivate()
                if self.iface:
                    self.iface.mapCanvas().unsetMapTool(self.tool)
            except Exception:  # noqa: BLE001
                pass
            self.tool = None
        self.pick_btn.setChecked(False)

    def _identified(self, feature):
        try:
            self.select_point(int(feature["point_id"]))
        except (TypeError, ValueError, KeyError):
            pass

    def select_point(self, pid):
        if self.session and 1 <= pid <= self.session.n_points:
            self.point = pid
            self._refresh()

    def _next_point(self, first=False):
        """The first point of this place with no class, after the current
        one when possible; stay put when all are set."""
        if not self.session:
            return
        pts = self.session.place_points(self.current())
        n = self.session.n_points
        order = [(self.point + k - 1) % n + 1 for k in range(0 if first
                                                             else 1, n + 1)]
        for p in order:
            if not pts[p]:
                self.point = p
                return

    # -- state
    def current(self):
        s = self.session
        return s.order[self.index] if s and s.order else None

    def _refresh(self):
        s = self.session
        on = s is not None
        for b in (self.back_btn, self.zoom_btn, self.next_btn,
                  self.skip_btn, self.pick_btn, self.save_btn,
                  self.unfinished_btn, self.away_btn):
            b.setEnabled(on)
        for b in self.class_buttons:
            b.setEnabled(on)
        self.away_btn.setVisible(on and s.has_reserves)
        if not on:
            self.place.setText("")
            self.point_label.setText("")
            self.counter.setText("")
            return
        uid = self.current()
        table = s.read()
        kind = s.kind(uid, table)
        words = {"complete": tr("done"), "cant_tell": tr("can't tell"),
                 "partial": tr("in progress"), "unvisited": tr("not yet"),
                 "inaccessible": tr("could not reach")}
        pts = s.place_points(uid, table)
        self.place.setText(tr("Place %1 of %2 (unit_id %3): %4")
                           .replace("%1", str(self.index + 1))
                           .replace("%2", str(len(s.order)))
                           .replace("%3", uid + reserve_text(s, uid))
                           .replace("%4", words[kind]))
        self.point_label.setText(tr("Point %1 of %2: %3 (points with a "
                                    "class: %4)")
                                 .replace("%1", str(self.point))
                                 .replace("%2", str(s.n_points))
                                 .replace("%3", pts[self.point] or tr(
                                     "no class yet"))
                                 .replace("%4", str(sum(1 for c in
                                                        pts.values() if c))))
        self.skip_btn.setStyleSheet("font-weight: bold;"
                                    if kind == "cant_tell" else "")
        self.away_btn.setStyleSheet("font-weight: bold;"
                                    if kind == "inaccessible" else "")
        self.back_btn.setEnabled(self.index > 0)
        self.next_btn.setEnabled(self.index < len(s.order) - 1)
        c = s.counts()
        self.counter.setText(tr("done %1, can't tell %2, remaining %3 of %4")
                             .replace("%1", str(c.done))
                             .replace("%2", str(c.skipped))
                             .replace("%3", str(c.remaining))
                             .replace("%4", str(c.total)))
        if s.has_reserves:
            self.counter.setText(self.counter.text() + "\n"
                                 + reserve_counts(s))
        todo = s.unfinished_places(table)
        if todo:
            self.counter.setText(self.counter.text() + "\n" + tr(
                "Unfinished: place %1").replace("%1", todo))
        self.unfinished_btn.setEnabled(
            s.next_unfinished(self.index, table) is not None)

    def _save(self):
        try:
            self.session.save()
        except FieldLabelError as exc:
            self.status.setText(str(exc))

    def _set_class(self, uid, pid, cls) -> bool:
        """Write one point's class through the layer (and so the file)."""
        lyr = self._live_layer()
        if lyr is None:
            return False
        idx = lyr.fields().indexFromName("class")
        for f in lyr.getFeatures():
            if str(f["unit_id"]) == str(uid) and int(f["point_id"]) == pid:
                if not lyr.isEditable() and not lyr.startEditing():
                    break
                ok = lyr.changeAttributeValue(f.id(), idx, cls)
                if ok and lyr.commitChanges():
                    return True
                lyr.rollBack()
                break
        self.status.setText(tr("The class could not be saved. Is the points "
                               "file open in another program?"))
        return False

    def choose(self, cls):
        """Give the current point a class; after the last point of a place
        is classed, the place is finished and the next open place shows."""
        if not self.session:
            return
        uid = self.current()
        if cls not in self.session.point_classes:
            return
        if not self._set_class(uid, self.point, cls):
            return
        self.status.setText("")
        try:
            kind = self.session.sync(uid)
        except FieldLabelError as exc:
            self.status.setText(str(exc))
            self._refresh()
            return
        self._save()
        if kind == "complete":
            nxt = self.session.first_open(self.index)
            if nxt is not None and nxt != self.index:
                self.index = nxt
                self.point = 1
                self._next_point(first=True)
                self._refresh()
                self._show_place()
                return
        else:
            self._next_point()
        self._refresh()
        lyr = self._live_layer()
        if lyr is not None:
            lyr.triggerRepaint()

    def not_reached(self):
        if not self.session:
            return
        uid = self.current()
        try:
            new = self.session.mark_inaccessible(uid)
        except FieldLabelError as exc:
            self.status.setText(str(exc))
            return
        self._save()
        msg = not_reached_text(self.session, uid, new)
        if self.index < len(self.session.order) - 1:
            self.go_to_place(self.index + 1)
        else:
            self._refresh()
        self.status.setText(msg)

    def cant_tell(self):
        if not self.session:
            return
        try:
            self.session.cant_tell(self.current())
        except FieldLabelError as exc:
            self.status.setText(str(exc))
            return
        self._save()
        if self.index < len(self.session.order) - 1:
            self.index += 1
            self.point = 1
            self._next_point(first=True)
            self._show_place()
        self._refresh()

    def next_unfinished(self):
        if not self.session:
            return
        i = self.session.next_unfinished(self.index)
        if i is not None:
            self.go_to_place(i)

    def go_to_place(self, index):
        self.index = index
        self.point = 1
        self._next_point(first=True)
        self._refresh()
        self._show_place()

    def move(self, step):
        if not self.session:
            return
        self.index = max(0, min(len(self.session.order) - 1,
                                self.index + step))
        self.point = 1
        self._next_point(first=True)
        self._refresh()
        self._show_place()

    def zoom(self):
        """Zoom the canvas to the current place from its tile (design CRS,
        transformed for display). A convenience that never raises."""
        uid = self.current()
        if uid is None or not self.iface:
            return
        try:
            from qgis.core import (QgsCoordinateReferenceSystem,
                                   QgsCoordinateTransform, QgsProject,
                                   QgsRectangle)
            x0, y0, x1, y1 = self.session.tiles[uid]
            canvas = self.iface.mapCanvas()
            src = QgsCoordinateReferenceSystem.fromProj(self.session.crs)
            tr_ = QgsCoordinateTransform(src, canvas.mapSettings()
                                         .destinationCrs(),
                                         QgsProject.instance())
            rect = tr_.transformBoundingBox(QgsRectangle(x0, y0, x1, y1))
            rect.scale(1.1)
            canvas.setExtent(rect)
            canvas.refresh()
        except Exception:  # noqa: BLE001
            pass

    def save_file(self):
        if not self.session:
            return
        import os
        start = os.path.join(os.path.dirname(field_labels.labelling_path(
            self.study_path)), "labels.csv")
        path, _ = QFileDialog.getSaveFileName(
            self, tr("Save labels file"), start, "CSV (*.csv)")
        if path:
            self.export_to(path)

    def export_to(self, path):
        """Save the shares; the map's shares are added when the library can
        read them, and then the study is pointed at the file (Run check can
        use it). If the map cannot be read, the labels are still saved and
        the reason is shown, so no labelling work is lost."""
        why = ""
        try:
            maps = mv.shares_for(self.study_path, self.map_box.source(),
                                 self.session.point_classes)
        except FieldLabelError as exc:
            maps, why = None, str(exc)
        try:
            if maps is not None:
                try:
                    n = pg.export_csv(self.session, path, map_shares=maps)
                except FieldLabelError as exc:
                    maps, why = None, str(exc)
            if maps is None:
                n = pg.export_csv(self.session, path)
        except FieldLabelError as exc:
            self.status.setText(str(exc))
            return False
        text = tr(
            "Saved the class shares of %1 finished places to %2. Places "
            "marked \"Can't tell\" are in the file with no shares; the audit "
            "leaves them out. Places not finished are not in the file."
        ).replace("%1", str(n)).replace("%2", path)
        if maps is None:
            text += " " + tr("The dataset's shares are NOT in the file, so the "
                             "audit cannot use it yet: %1").replace("%1", why)
        else:
            r = pg.use_labels(self.study_path, path)
            text += " " + (tr("The audit will use this file.") if r.ok
                           else r.message)
        self.status.setText(text)
        return True
