# SPDX-License-Identifier: GPL-2.0-or-later
"""Step 6a (Buildings): draw the building outlines of each sampled place.

One place at a time in the fixed order (by unit_id), zoomed on the canvas.
The outlines go into a scratch layer (inputs/reference_buildings.gpkg) with
snapping on. 'Mark place done', 'No buildings here' and "Can't tell" keep the
per-place status, so a place with no buildings is told apart from one nobody
visited. The map's own outlines are never shown (blind). All logic is in
``core.digitise``.
"""
from qgis.PyQt.QtCore import QCoreApplication
from qgis.PyQt.QtWidgets import (QHBoxLayout, QLabel, QPushButton,
                                 QVBoxLayout, QWidget)

from ...bridge import working_layers
from ...core import digitise as dg
from ...core.field_labels import FieldLabelError
from .field_labels import not_reached_text, reserve_counts, reserve_text

LAYER_TITLE = "Buildings you draw"


def tr(text):
    return QCoreApplication.translate("FairSample", text)


dg.field_labels.set_translator(tr)


class BuildingLabelPage(QWidget):
    def __init__(self, iface=None, parent=None):
        super().__init__(parent)
        self.iface = iface
        self.study_path = None
        self.session = None
        self.layer = None
        self.index = 0
        self.n_here = 0
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.intro = QLabel("")
        self.intro.setWordWrap(True)
        lay.addWidget(self.intro)
        self.place = QLabel("")
        lay.addWidget(self.place)
        nav = QHBoxLayout()
        self.back_btn = QPushButton(tr("Back"))
        self.zoom_btn = QPushButton(tr("Zoom to place"))
        self.next_btn = QPushButton(tr("Next"))
        for b in (self.back_btn, self.zoom_btn, self.next_btn):
            nav.addWidget(b)
        lay.addLayout(nav)
        self.edit_btn = QPushButton(tr("Start drawing"))
        self.edit_btn.setCheckable(True)
        lay.addWidget(self.edit_btn)
        act = QHBoxLayout()
        self.done_btn = QPushButton(tr("Mark place done"))
        self.none_btn = QPushButton(tr("No buildings here"))
        self.skip_btn = QPushButton(tr("Can't tell"))
        for b in (self.done_btn, self.none_btn, self.skip_btn):
            act.addWidget(b)
        lay.addLayout(act)
        self.away_btn = QPushButton(tr("Could not reach this place"))
        self.away_btn.setToolTip(tr(
            "The place cannot be visited (unsafe, private, flooded). The next "
            "reserve place of its group is added to the end of the list."))
        self.away_btn.setVisible(False)
        lay.addWidget(self.away_btn)
        self.counter = QLabel("")
        lay.addWidget(self.counter)
        self.use_btn = QPushButton(tr("Use my outlines as the reference"))
        # what to do with the outlines: see them, and (plan mode) check a
        # map against them; side by side below the labelling tools
        self.show_btn = QPushButton(tr("Show my outlines on the map"))
        self.show_btn.setToolTip(tr(
            "Adds the layer 'Buildings you draw' again if it was removed, "
            "turns it on and zooms to your outlines"))
        outl = QHBoxLayout()
        outl.addWidget(self.show_btn)
        outl.addWidget(self.use_btn)
        lay.addLayout(outl)
        self.status = QLabel("")
        self.status.setWordWrap(True)
        lay.addWidget(self.status)
        self.back_btn.clicked.connect(lambda: self.move(-1))
        self.next_btn.clicked.connect(lambda: self.move(1))
        self.zoom_btn.clicked.connect(self.zoom)
        self.edit_btn.clicked.connect(self.toggle_edit)
        self.show_btn.clicked.connect(self.show_outlines)
        self.done_btn.clicked.connect(self.mark_done)
        self.none_btn.clicked.connect(self.mark_none)
        self.skip_btn.clicked.connect(self.cant_tell)
        self.away_btn.clicked.connect(self.not_reached)
        self.use_btn.clicked.connect(self.use_reference)
        self.training_note = QLabel(tr(
            "These outlines are training data: they are saved in the study "
            "folder (inputs/reference_buildings.gpkg). Never use them to "
            "audit a dataset trained on them."))
        self.training_note.setWordWrap(True)
        self.training_note.setVisible(False)
        lay.addWidget(self.training_note)
        self.check_mode = True
        self.on_check_map = None   # plan mode: dock reopens in Check mode
        self.setVisible(False)
        self._refresh()

    # -- wiring from the dock
    def set_mode(self, check):
        """Check mode: the button sets the outlines as the reference. Plan
        mode has no map to check, so the button reopens the study in Check
        mode with the outlines as the reference."""
        self.check_mode = bool(check)
        if self.check_mode:
            self.use_btn.setText(tr("Use my outlines as the reference"))
            self.use_btn.setToolTip("")
        else:
            self.use_btn.setText(tr("Audit a dataset against these outlines"))
            self.use_btn.setToolTip(tr(
                "Your outlines are saved in the study folder. This opens "
                "the study in Audit mode with them as the reference; you "
                "then choose the dataset you are auditing."))

    def set_study(self, path):
        self.study_path = path
        self._open()

    def set_sample(self, folder, name):
        self._open()

    def _open(self):
        self._stop_edit(commit=False)
        self.session = None
        self.index = 0
        self.status.setText("")
        task = None
        if self.study_path:
            task = dg._task(self.study_path)
        show = bool(self.study_path) and task == dg.TASK
        self.setVisible(show)
        if show:
            self.intro.setText(tr(
                "Draw the outline of every building you see in each "
                "place, then press 'Mark place done'. If there are none, "
                "press 'No buildings here'. Keep the dataset's own buildings "
                "hidden while you draw. ")
                + tr(dg.EDGE_HINT))
            try:
                self.session = dg.open_session(self.study_path)
                dg.ensure_layer(self.study_path, self.session.crs)
                first = self.session.first_open()
                self.index = first if first is not None else 0
                self._load_layer()
            except FieldLabelError as exc:
                self.intro.setText(str(exc))
            except Exception as exc:  # noqa: BLE001 - e.g. missing libs
                self.intro.setText(tr("Drawing outlines is not available: "
                                      "%1").replace("%1", str(exc)))
                self.session = None
        self._refresh()
        if self.session:
            self.zoom()

    # -- the scratch layer
    def _load_layer(self):
        from qgis.core import (QgsCoordinateReferenceSystem, QgsProject,
                               QgsVectorLayer)
        path = dg.reference_path(self.study_path)
        uri = "%s|layername=%s" % (path.replace("\\", "/"), dg.LAYER)
        proj = QgsProject.instance()
        for lyr in proj.mapLayers().values():
            if lyr.name() == LAYER_TITLE and lyr.source() == uri:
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
            raise FieldLabelError(tr("The outlines file could not be "
                                     "opened."))
        self._snapping()

    def _snapping(self):
        """Snapping on, to all layers (vertex and segment), so a shared
        wall can be drawn exactly. A convenience; never raises."""
        try:
            from qgis.core import QgsProject, QgsSnappingConfig, Qgis
            cfg = QgsProject.instance().snappingConfig()
            cfg.setEnabled(True)
            cfg.setMode(Qgis.SnappingMode.AllLayers)
            cfg.setTypeFlag(Qgis.SnappingType.Vertex
                            | Qgis.SnappingType.Segment)
            cfg.setTolerance(12)
            cfg.setUnits(Qgis.MapToolUnit.Pixels)
            QgsProject.instance().setSnappingConfig(cfg)
        except Exception:  # noqa: BLE001
            pass

    def _live_layer(self):
        """The outlines layer. QGIS deletes a layer removed from the project
        (by the user or a new project); the old reference is then dead, so
        the file is opened again (nothing drawn is lost: it is on disk)."""
        if _alive(self.layer):
            return self.layer
        self.layer = None
        if self.session is None:
            return None
        try:
            self._load_layer()
        except FieldLabelError as exc:
            self.status.setText(str(exc))
            self.layer = None
        return self.layer

    def show_outlines(self):
        """Bring the drawn outlines back into view: the layer (re)added if
        needed, ticked on in the layer list, and the map zoomed to them."""
        lyr = self._live_layer()
        if not lyr:
            return
        from qgis.core import QgsProject
        node = QgsProject.instance().layerTreeRoot().findLayer(lyr.id())
        if node is not None:
            node.setItemVisibilityChecked(True)
        n = lyr.featureCount()
        try:
            if self.iface:
                self.iface.setActiveLayer(lyr)
                if n:
                    self.iface.zoomToActiveLayer()
        except Exception:  # noqa: BLE001 - zoom is a convenience only
            pass
        self.status.setText(
            tr("Your outlines are on the map in the layer 'Buildings you "
               "draw': %1 drawn.").replace("%1", str(n)) if n
            else tr("No outlines drawn yet. The layer 'Buildings you draw' "
                    "is on the map, ready for drawing."))

    def toggle_edit(self):
        lyr = self._live_layer()
        if not lyr:
            self.edit_btn.setChecked(False)
            return
        if self.edit_btn.isChecked():
            lyr.startEditing()
            try:
                if self.iface:
                    self.iface.setActiveLayer(lyr)
                    self.iface.actionAddFeature().trigger()
            except Exception:  # noqa: BLE001
                pass
            self.edit_btn.setText(tr("Stop drawing"))
        else:
            self._stop_edit(commit=True)

    def _stop_edit(self, commit=True):
        """Save the drawing and leave editing. False when it could not be
        saved (the layer is then left in editing)."""
        lyr = self.layer if _alive(self.layer) else None
        ok = True
        if lyr is not None and lyr.isEditable():
            ok = lyr.commitChanges() if commit else lyr.rollBack()
            if commit and not ok:
                self.status.setText(tr(
                    "The outlines could not be saved. Is the file open in "
                    "another program?"))
                self.edit_btn.setChecked(True)
                return False
        self.edit_btn.setChecked(False)
        self.edit_btn.setText(tr("Start drawing"))
        return ok

    # -- state
    def current(self):
        s = self.session
        return s.order[self.index] if s and s.order else None

    def _count_here(self):
        """Outlines in the current place, from the saved file."""
        t = self.session.tally()
        self.n_outside = t.outside
        return t.counts.get(self.current(), 0)

    def _refresh(self):
        s = self.session
        on = s is not None
        for b in (self.back_btn, self.zoom_btn, self.next_btn, self.edit_btn,
                  self.show_btn,
                  self.done_btn, self.none_btn, self.skip_btn,
                  self.away_btn):
            b.setEnabled(on)
        self.away_btn.setVisible(on and s.has_reserves)
        training = (not self.check_mode and bool(self.study_path)
                    and dg.is_training(self.study_path))
        self.use_btn.setVisible(on and not training and dg.reference_state(
            self.study_path) != "this")
        self.training_note.setVisible(on and training)
        if not on:
            self.place.setText("")
            self.counter.setText("")
            return
        uid = self.current()
        kind = s.kind(uid)
        words = {"outlines": tr("done"), "none": tr("no buildings here"),
                 "cant_tell": tr("can't tell"), "unvisited": tr("not yet"),
                 "inaccessible": tr("could not reach")}
        self.place.setText(tr("Place %1 of %2 (unit_id %3): %4")
                           .replace("%1", str(self.index + 1))
                           .replace("%2", str(len(s.order)))
                           .replace("%3", uid + reserve_text(s, uid))
                           .replace("%4", words[kind]))
        self.back_btn.setEnabled(self.index > 0)
        self.next_btn.setEnabled(self.index < len(s.order) - 1)
        k = s.summary_counts()
        self.counter.setText(tr(
            "drawn %1, no buildings %2, can't tell %3, not yet %4 of %5")
            .replace("%1", str(k["outlines"]))
            .replace("%2", str(k["none"]))
            .replace("%3", str(k["cant_tell"]))
            .replace("%4", str(k["unvisited"]))
            .replace("%5", str(len(s.order))))
        if s.has_reserves:
            self.counter.setText(self.counter.text() + "\n"
                                 + reserve_counts(s))

    def _advance(self):
        try:
            self.session.save()
        except FieldLabelError as exc:
            self.status.setText(str(exc))
        if self.index < len(self.session.order) - 1:
            self.index += 1
        self._refresh()
        self.zoom()

    def _ensure_reference(self):
        if dg.reference_state(self.study_path) == "unset":
            res = dg.apply_reference(self.study_path)
            if not res.ok:
                self.status.setText(res.message)

    def _act(self, fn):
        if not self.session:
            return
        if not self._stop_edit(commit=True):
            return
        try:
            fn(self._count_here())
        except FieldLabelError as exc:
            self.status.setText(str(exc))
            return
        except Exception as exc:  # noqa: BLE001
            self.status.setText(str(exc))
            return
        self.status.setText("")
        self._ensure_reference()
        self._advance()

    def mark_done(self):
        self._act(lambda n: self.session.mark_done(self.current(), n))

    def mark_none(self):
        self._act(lambda n: self.session.mark_none(self.current(), n))

    def cant_tell(self):
        self._act(lambda n: self.session.cant_tell(self.current()))

    def not_reached(self):
        if not self.session:
            return
        uid = self.current()
        got = []
        self._act(lambda n: got.append(self.session.mark_inaccessible(uid)))
        if got:
            self.status.setText(not_reached_text(self.session, uid, got[0]))

    def use_reference(self):
        if not self.check_mode:
            if not self._stop_edit(commit=True):
                return
            if self.on_check_map:
                self.on_check_map(dg.reference_path(self.study_path))
            return
        if not dg.map_chosen(self.study_path):
            self.status.setText(tr(
                "Choose the dataset you are auditing under 'Dataset and reference' "
                "on the Product step first, then use your outlines as the reference."))
            return
        res = dg.apply_reference(self.study_path)
        self.status.setText(tr("Saved: the audit now uses your outlines "
                               "as the reference.") if res.ok
                            else res.message)
        self._refresh()

    def move(self, step):
        if not self.session:
            return
        if not self._stop_edit(commit=True):
            return
        self.index = max(0, min(len(self.session.order) - 1,
                                self.index + step))
        self._refresh()
        self.zoom()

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
            rect.scale(1.3)
            canvas.setExtent(rect)
            canvas.refresh()
        except Exception:  # noqa: BLE001
            pass


def _alive(layer) -> bool:
    """A layer object still backed by QGIS and still in the project."""
    if layer is None:
        return False
    from qgis.PyQt import sip
    from qgis.core import QgsProject
    if sip.isdeleted(layer):
        return False
    return QgsProject.instance().mapLayer(layer.id()) is not None
