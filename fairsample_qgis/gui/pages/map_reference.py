# SPDX-License-Identifier: GPL-2.0-or-later
"""Check mode step 2: the map being checked, the reference, and the name
for the report (required). All logic is
in ``core.map_reference``; the library runs in a QgsTask.
"""
import os

from qgis.core import QgsMapLayerProxyModel
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (QAbstractItemView, QApplication,
                                 QButtonGroup, QComboBox, QFileDialog,
                                 QFormLayout, QHBoxLayout, QHeaderView,
                                 QLabel, QLineEdit, QPushButton, QRadioButton,
                                 QTableWidget, QTableWidgetItem, QToolButton,
                                 QVBoxLayout, QWidget)

from ...bridge import layer_export, map_reference_task
from ...bridge.working_layers import InputLayerComboBox
from ...core import audit_fields, map_download
from ...core import reference_coverage as rc
from ...core import map_classes as mc
from ...core import map_values as mv
from ...core.map_reference import (MapReference, check_inputs,
                                   is_drawn_reference, read_saved)
from ..dialogs.map_download_dialog import MapDownloadDialog
from ..i18n import tr
from ..widgets import make_drawer

_VEC = "*.gpkg *.geojson *.shp *.parquet"
_FLT = f"Layers ({_VEC})"
# the map being checked may also be a raster (a land cover map, often)
_RAS = " ".join("*" + s for s in mv.RASTER_SUFFIXES)
_MAP_FLT = (f"Datasets ({_VEC} {_RAS});;Vector layers ({_VEC});;"
            f"Rasters ({_RAS})")


class MapReferencePage(QWidget):
    def __init__(self, iface=None, parent=None):
        super().__init__(parent)
        self.iface = iface
        self.study_path = None
        self.on_saved = None
        # Set by the Product page: saves the product settings first and
        # returns its result (ok, message, notes). One button for the step.
        self.before_save = None
        # Set by the Product page: settings kept in the audit section
        # (cores), saved once the map is in the study.
        self.after_map = None
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel(tr("<b>Dataset and reference</b><br>Which dataset "
                             "are you auditing, and what is it compared "
                                "with?")))
        form = QFormLayout()
        self.pred = self._file_row(form, "Dataset being checked *")
        # Only for map types FairSample can download (set_task).
        self.download_btn = QPushButton(
            tr("I don't have this dataset: download it for my area"))
        self.download_btn.clicked.connect(self._download)
        self.download_btn.setVisible(False)
        self._products = []
        form.addRow("", self.download_btn)
        self.name = QLineEdit()
        self.name.setPlaceholderText(tr("e.g. SAM3 roofs Kigali 30 cm"))
        form.addRow(tr("Name for the report *"), self.name)
        self._build_reference(form)
        self.conf_field = QLineEdit()
        self.conf_field.setPlaceholderText(tr("column name (optional)"))
        self.conf_min = QLineEdit()
        self.conf_min.setPlaceholderText(tr("e.g. 0.5"))
        self.conf_field_label = QLabel(tr("Confidence column"))
        self.conf_min_label = QLabel(tr("Minimum confidence"))
        form.addRow(self.conf_field_label, self.conf_field)
        form.addRow(self.conf_min_label, self.conf_min)
        lay.addLayout(form)
        self._saved_field = ""
        self._build_classes(lay)
        self.pred.textChanged.connect(self._map_changed)
        self._build_advanced(lay)
        # The step's one button, last on the page (below Advanced).
        self.save_btn = QPushButton(tr("Check and save"))
        self.save_btn.clicked.connect(self.save)
        lay.addWidget(self.save_btn)
        self.status = QLabel("")
        self.status.setWordWrap(True)
        lay.addWidget(self.status)
        lay.addStretch(1)

    def _build_reference(self, form):
        """Buildings: label in FairSample (Label step) or a reference file.
        Damage and Land cover: the checked class of each place always comes
        from step 6, so only a note is shown (set_task)."""
        self.ref_box = QWidget()
        rb = QVBoxLayout(self.ref_box)
        rb.setContentsMargins(0, 0, 0, 0)
        self.ref_here = QRadioButton(
            tr("I will draw the buildings in FairSample (Label step)"))
        self.ref_file_rb = QRadioButton(tr("I have a reference file"))
        self.ref_choice = QButtonGroup(self)
        for b in (self.ref_here, self.ref_file_rb):
            self.ref_choice.addButton(b)
            rb.addWidget(b)
        self.ref_row = QWidget()
        row = QHBoxLayout(self.ref_row)
        row.setContentsMargins(0, 0, 0, 0)
        self.ref = QLineEdit()
        btn = QPushButton("...")
        btn.clicked.connect(lambda: self._pick(self.ref))
        row.addWidget(self.ref, 1)
        row.addWidget(btn)
        rb.addWidget(self.ref_row)
        self._build_coverage(rb)
        self.ref_label = QLabel(tr("Checked reference *"))
        form.addRow(self.ref_label, self.ref_box)
        self.ref_note = QLabel(tr(
            "The checked class of each place is given on the Label step: label the "
            "sampled places in FairSample, or load labels made elsewhere."))
        self.ref_note.setWordWrap(True)
        form.addRow(self.ref_note)
        self.ref_here.setChecked(True)
        self.ref_file_rb.toggled.connect(self._show_reference)
        self._labels_only = False
        self._show_reference()

    def _build_coverage(self, lay):
        """Buildings with a reference file: how complete it is (library
        ``audit.reference_coverage``, ``core.reference_coverage``)."""
        self.cov_box = QWidget()
        cv = QVBoxLayout(self.cov_box)
        cv.setContentsMargins(0, 6, 0, 0)
        cv.addWidget(QLabel(tr("Does your reference cover the whole area, or "
                               "only some places?")))
        self.cov_full = QRadioButton(tr("The whole area"))
        self.cov_zones = QRadioButton(tr("It is complete in some zones only"))
        self.cov_partial = QRadioButton(tr(
            "Only some places, collected where it was convenient"))
        self.cov_choice = QButtonGroup(self)
        for b in (self.cov_full, self.cov_zones, self.cov_partial):
            self.cov_choice.addButton(b)
            cv.addWidget(b)
            b.toggled.connect(self._show_coverage)
        self.cov_detail = QWidget()
        dv = QVBoxLayout(self.cov_detail)
        dv.setContentsMargins(0, 0, 0, 0)
        dv.addWidget(QLabel(tr("Where is the reference complete? *")))
        row = QHBoxLayout()
        self.cov_layer = InputLayerComboBox()
        self.cov_layer.setFilters(QgsMapLayerProxyModel.Filter.PolygonLayer)
        self._cov_saved = ""
        btn = QPushButton("...")
        btn.clicked.connect(self._pick_coverage)
        row.addWidget(self.cov_layer, 1)
        row.addWidget(btn)
        dv.addLayout(row)
        self.cov_desc = QLineEdit()
        self.cov_desc.setPlaceholderText(tr(
            "Who made it and when, e.g. 'drawn by the 2025 field team'"))
        dv.addWidget(QLabel(tr("Describe it for the report *")))
        dv.addWidget(self.cov_desc)
        self.cov_hint = QLabel()
        self.cov_hint.setWordWrap(True)
        dv.addWidget(self.cov_hint)
        cv.addWidget(self.cov_detail)
        lay.addWidget(self.cov_box)
        self.cov_full.setChecked(True)

    def _cov_mode(self):
        if self.cov_partial.isChecked():
            return rc.PARTIAL
        return rc.ZONES if self.cov_zones.isChecked() else rc.FULL

    def _show_coverage(self, *_):
        mode = self._cov_mode()
        self.cov_detail.setVisible(mode != rc.FULL)
        self.cov_hint.setText(
            tr("Only places wholly inside these zones are sampled and "
               "audited. The report says so.") if mode == rc.ZONES else
            tr("No lights: FairSample shows where your reference is, what it "
               "shows there, and which sampled places still need it. Draw "
               "those in FairSample to get a full audit."))

    def _set_coverage_file(self, path):
        """A saved or chosen file, shown as the combo's empty item."""
        self._cov_saved = path or ""
        self.cov_layer.setAllowEmptyLayer(
            True, os.path.basename(path) if path else "")
        self.cov_layer.setLayer(None)

    def _pick_coverage(self):
        path, _ = QFileDialog.getOpenFileName(
            self, tr("Where is the reference complete?"), self._cov_saved,
            _FLT)
        if path:
            self._set_coverage_file(path)

    def _set_coverage(self, cov):
        {rc.ZONES: self.cov_zones, rc.PARTIAL: self.cov_partial}.get(
            cov.mode, self.cov_full).setChecked(True)
        self._set_coverage_file(cov.path)
        self.cov_desc.setText(cov.description)
        self._show_coverage()

    def coverage(self):
        """The core Coverage on screen; a project layer is written to a
        file in the study folder when needed (RuntimeError, plain words)."""
        mode = self._cov_mode()
        if mode == rc.FULL:
            return rc.Coverage()
        path = self._cov_saved
        layer = self.cov_layer.currentLayer()
        if layer is not None:
            study_dir = os.path.dirname(os.path.abspath(self.study_path))
            own = layer_export.file_for_layer(layer)
            if own and (own[1] is None or rc.single_layer(own[0])):
                path = own[0]
            else:
                path = layer_export.export_layer(layer, study_dir)[0]
        return rc.Coverage(mode, path, self.cov_desc.text())

    def _build_classes(self, lay):
        """Land cover and Damage: the map's classes, read from the map
        (``core.map_classes``), saved by Check and save."""
        self.classes_wrap = QWidget()
        cl = QVBoxLayout(self.classes_wrap)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.addWidget(QLabel(tr("<b>Classes</b><br>The classes the dataset "
                               "uses. You give each sampled place one of "
                               "them on the Label step.")))
        frow = QHBoxLayout()
        self.class_field_label = QLabel(tr("Field with the dataset's class"))
        self.class_field = QComboBox()
        frow.addWidget(self.class_field_label)
        frow.addWidget(self.class_field, 1)
        cl.addLayout(frow)
        self.class_field.currentIndexChanged.connect(self._field_changed)
        self.class_table = QTableWidget(0, 2)
        self.class_table.setHorizontalHeaderLabels(
            [tr("Class"), tr("Dataset value")])
        self.class_table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch)
        self.class_table.verticalHeader().setVisible(False)
        self.class_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows)
        self.class_table.setMinimumHeight(140)
        cl.addWidget(self.class_table)
        brow = QHBoxLayout()
        self.read_classes_btn = QPushButton(tr("Read classes from the dataset"))
        self.read_classes_btn.clicked.connect(self.read_classes)
        self.add_class_btn = QPushButton(tr("Add"))
        self.add_class_btn.clicked.connect(lambda: self._add_row("", None))
        self.remove_class_btn = QPushButton(tr("Remove"))
        self.remove_class_btn.clicked.connect(self._remove_rows)
        order = tr("The class buttons on the Label step follow this order.")
        self.up_class_btn = QPushButton(tr("Move up"))
        self.up_class_btn.setToolTip(order)
        self.up_class_btn.clicked.connect(lambda: self._move_row(-1))
        self.down_class_btn = QPushButton(tr("Move down"))
        self.down_class_btn.setToolTip(order)
        self.down_class_btn.clicked.connect(lambda: self._move_row(1))
        brow.addWidget(self.read_classes_btn)
        brow.addStretch(1)
        brow.addWidget(self.up_class_btn)
        brow.addWidget(self.down_class_btn)
        brow.addWidget(self.add_class_btn)
        brow.addWidget(self.remove_class_btn)
        cl.addLayout(brow)
        self.classes_hint = QLabel("")
        self.classes_hint.setWordWrap(True)
        cl.addWidget(self.classes_hint)
        lay.addWidget(self.classes_wrap)
        self.classes_wrap.setVisible(False)

    def _values_needed(self):
        return mc.needs_values(self.pred.text().strip(),
                               self.class_field.currentData() or "")

    def _map_changed(self, *_):
        """A raster has no field and no confidence column; a vector map
        lists its fields."""
        path = self.pred.text().strip()
        raster = bool(path) and mv.is_raster(path)
        for w in (self.conf_field_label, self.conf_field,
                  self.conf_min_label, self.conf_min):
            w.setVisible(not raster)
        keep = self.class_field.currentData() or self._saved_field
        self.class_field.blockSignals(True)
        self.class_field.clear()
        fields = mv.map_fields(path)
        for f in fields:
            self.class_field.addItem(f, f)
        if not keep:
            keep = next((f for f in fields if f.lower() in
                         ("class", "label", "damage", "landcover",
                          "land_cover")), "")
        self.class_field.setCurrentIndex(
            max(0, self.class_field.findData(keep)))
        self.class_field.blockSignals(False)
        show = self._labels_only and bool(path) and not raster
        self.class_field_label.setVisible(show)
        self.class_field.setVisible(show)
        self._field_changed()

    def _field_changed(self, *_):
        need = self._values_needed()
        self.class_table.setColumnHidden(1, not need)
        if not self.pred.text().strip():
            hint = tr("Choose the dataset first, then press 'Read classes from "
                      "the dataset'.")
        elif need:
            hint = tr("The dataset stores each class as a number (its dataset "
                      "value). Rename a class if you like; keep its value.")
        else:
            hint = tr("The dataset stores the class names in this field. Keep "
                      "the names as the dataset writes them.")
        self.classes_hint.setText(hint)

    def _add_row(self, name, value):
        r = self.class_table.rowCount()
        self.class_table.insertRow(r)
        self.class_table.setItem(r, 0, QTableWidgetItem(str(name)))
        if value is None:
            text = ""
        elif isinstance(value, float):
            text = f"{value:g}"
        else:
            text = str(value)
        v = QTableWidgetItem(text)
        v.setTextAlignment(int(Qt.AlignmentFlag.AlignRight
                               | Qt.AlignmentFlag.AlignVCenter))
        self.class_table.setItem(r, 1, v)

    def _remove_rows(self):
        rows = sorted({i.row() for i in self.class_table.selectedIndexes()},
                      reverse=True)
        for r in rows:
            self.class_table.removeRow(r)

    def _move_row(self, step):
        """Move the selected class one row up (-1) or down (1); the Label
        step's class buttons and number keys follow the saved order."""
        t = self.class_table
        r = t.currentRow()
        to = r + step
        if r < 0 or not 0 <= to < t.rowCount():
            return
        for c in range(t.columnCount()):
            a, b = t.takeItem(r, c), t.takeItem(to, c)
            t.setItem(r, c, b)
            t.setItem(to, c, a)
        t.setCurrentCell(to, max(0, t.currentColumn()))
        t.selectRow(to)

    def set_classes(self, classes):
        self.class_table.setRowCount(0)
        for c in classes:
            self._add_row(c.name, c.value)

    def classes(self):
        out = []
        for r in range(self.class_table.rowCount()):
            n, v = self.class_table.item(r, 0), self.class_table.item(r, 1)
            out.append(mc.MapClass(n.text().strip() if n else "",
                                   mc.parse_value(v.text() if v else "")))
        return out

    def read_classes(self):
        """Fill the table from the map (pixel values or the field's
        values). Replaces the rows on screen; saved by Check and save."""
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            rows = mc.read_from_map(self.pred.text().strip(),
                                    self.class_field.currentData() or "")
        except mv.FieldLabelError as exc:
            self._show(str(exc), False)
            return
        finally:
            QApplication.restoreOverrideCursor()
        self.set_classes(rows)
        self._field_changed()
        self.status.setText(tr("%1 classes read from the dataset. Check the "
                               "names, then press Check and save.")
                            .replace("%1", str(len(rows))))

    def _show_reference(self, *_):
        """Hide what cannot be used for this map type and choice."""
        self.ref_label.setVisible(not self._labels_only)
        self.ref_box.setVisible(not self._labels_only)
        self.ref_row.setVisible(self.ref_file_rb.isChecked())
        self.ref_note.setVisible(self._labels_only)
        self.cov_box.setVisible(rc.applies(
            rc.TASK if not self._labels_only else "",
            not self.ref_file_rb.isChecked()))

    def _build_advanced(self, lay):
        """Advanced drawer (closed): overlap, label columns, read extent."""
        self.adv = QToolButton()
        self.adv.setText(tr("Advanced settings"))
        self.adv.setCheckable(True)
        self.adv.setAutoRaise(True)
        make_drawer(self.adv)
        self.adv_box = QWidget()
        ab = QVBoxLayout(self.adv_box)
        ab.setContentsMargins(0, 0, 0, 0)
        # the Product step's advanced items go first (ProductPage places
        # them here in Check mode)
        self.adv_extra = QVBoxLayout()
        self.adv_extra.setContentsMargins(0, 0, 0, 0)
        ab.addLayout(self.adv_extra)
        # buildings: how much overlap counts as a match
        self.iou_wrap = QWidget()
        iw = QVBoxLayout(self.iou_wrap)
        iw.setContentsMargins(0, 0, 0, 0)
        iw.addWidget(QLabel(tr("How much overlap counts as a match")))
        self.iou = QComboBox()
        for v in audit_fields.IOU_CHOICES:   # TEMPORARY until the library gives a range
            self.iou.addItem(f"{v * 100:g} %", v)
        iw.addWidget(self.iou)
        self.iou_hint = QLabel(tr(audit_fields.IOU_HINT))
        self.iou_hint.setWordWrap(True)
        iw.addWidget(self.iou_hint)
        ab.addWidget(self.iou_wrap)
        # The labels file's column names (Damage) are set where a labels
        # file made elsewhere is loaded: step 6, "Labels made elsewhere".
        # memory
        ab.addWidget(QLabel(tr("Where to read the dataset and the reference")))
        self.extent = QComboBox()
        try:
            values = audit_fields.extent_values()
        except Exception:  # noqa: BLE001 - library missing: no choices
            values = []
        for v in values:
            self.extent.addItem(tr(audit_fields.EXTENT_LABELS.get(v, v)), v)
        ab.addWidget(self.extent)
        hint = QLabel(tr(audit_fields.EXTENT_HINT))
        hint.setWordWrap(True)
        ab.addWidget(hint)
        hint2 = QLabel(tr("Check and save below saves these too."))
        hint2.setWordWrap(True)
        ab.addWidget(hint2)
        self.adv_box.setVisible(False)
        self.adv.toggled.connect(self.adv_box.setVisible)
        lay.addWidget(self.adv)
        lay.addWidget(self.adv_box)
        self.iou_wrap.setVisible(False)

    def _task(self):
        if not self.study_path:
            return audit_fields.TASK_INSTANCE
        return audit_fields.read_task(self.study_path)

    def refresh_advanced(self, load=True):
        """Show what applies to the study's task and (``load``) the saved
        values. During Check and save only the visibility is refreshed: the
        choices on screen are what is being saved."""
        task = self._task()
        self.iou_wrap.setVisible(audit_fields.shows_iou(task))
        if not load:
            return
        try:
            f = (audit_fields.read_fields(self.study_path)
                 if self.study_path else audit_fields.defaults())
        except Exception:  # noqa: BLE001 - library missing
            return
        i = self.iou.findData(f.iou)
        self.iou.setCurrentIndex(max(i, 0))
        i = self.extent.findData(f.read_extent)
        self.extent.setCurrentIndex(max(i, 0))

    def _saved_label_cols(self):
        """The labels file's column names as saved (set on step 6); step 2
        keeps them as they are."""
        try:
            f = (audit_fields.read_fields(self.study_path)
                 if self.study_path else audit_fields.defaults())
        except Exception:  # noqa: BLE001 - library missing
            f = audit_fields.defaults()
        return f.map_col, f.ref_col

    def advanced_fields(self):
        d = audit_fields.defaults()
        map_col, ref_col = self._saved_label_cols()
        return audit_fields.AuditFields(
            iou=self.iou.currentData() if self.iou.currentIndex() >= 0
            else d.iou,
            map_col=map_col,
            ref_col=ref_col,
            read_extent=self.extent.currentData()
            if self.extent.currentIndex() >= 0 else d.read_extent)

    def save_advanced(self, fields=None):
        """Write the Advanced settings (``fields``, default: on screen);
        the library's result."""
        return audit_fields.apply_fields(
            self.study_path, fields or self.advanced_fields())

    def _file_row(self, form, caption):
        row = QHBoxLayout()
        edit = QLineEdit()
        btn = QPushButton("...")
        btn.clicked.connect(lambda: self._pick(edit))
        row.addWidget(edit, 1)
        row.addWidget(btn)
        form.addRow(caption, row)
        return edit

    def _pick(self, edit):
        flt = _MAP_FLT if edit is self.pred else _FLT
        path, _ = QFileDialog.getOpenFileName(self, tr("Choose file"),
                                              edit.text(), flt)
        if path:
            edit.setText(path)

    def set_task(self, task):
        """Show the download button only when a product of this map type
        (``task``) can be downloaded; hidden otherwise."""
        self._products = map_download.products_for(task)
        self.download_btn.setVisible(bool(self._products))
        self._labels_only = task != audit_fields.TASK_INSTANCE
        self._show_reference()
        self.classes_wrap.setVisible(self._labels_only)
        self._map_changed()

    def _download(self):
        if not self.study_path:
            self._show(tr("Open or create a study first."), False)
            return
        dlg = MapDownloadDialog(self.study_path, self._products, self)
        if not dlg.exec() or not dlg.result:
            return
        res = dlg.result
        self.pred.setText(res.path)
        # the product id is the report name: the circularity check runs
        self.name.setText(res.product)
        self._show(res.message, True)
        for n in res.notes:
            self.status.setText(self.status.text() + "<br>"
                                + tr("Note: {note}").format(note=_esc(n)))

    def set_study(self, path):
        """Show what the study already holds (map, reference, name)."""
        self.study_path = path
        saved = read_saved(path) if path else MapReference()
        self._saved_field = mv.read_source(path).field if path else ""
        self.class_field.clear()
        self.pred.setText(saved.predicted)
        self._map_changed()
        self.set_classes(mc.read_saved(path) if path else [])
        self.ref.setText(saved.reference)
        (self.ref_here if saved.label_here
         else self.ref_file_rb).setChecked(True)
        self._set_coverage(saved.coverage or rc.Coverage())
        self._show_reference()
        self.name.setText(saved.audit_target)
        self.conf_field.clear()
        self.conf_min.clear()
        self.status.setText("")
        self.refresh_advanced()

    def inputs(self):
        txt = self.conf_min.text().strip()
        try:
            cmin = float(txt) if txt else None
        except ValueError:
            cmin = None
        here = self._labels_only or self.ref_here.isChecked()
        raster = mv.is_raster(self.pred.text().strip())
        mr = MapReference(self.pred.text().strip(), self.ref.text().strip(),
                          self.name.text().strip(),
                          "" if raster else self.conf_field.text().strip(),
                          cmin, label_here=here)
        if self._labels_only:
            mr.classes = self.classes()
            mr.values_needed = self._values_needed()
            mr.class_field = ("" if raster
                              else self.class_field.currentData() or "")
        elif not here:
            mr.coverage = self.coverage()
        return mr

    def set_reference(self, path):
        """Fill in the reference: the outlines drawn in FairSample keep
        'I will draw the buildings', any other file is a reference file."""
        self.ref.setText(path)
        drawn = bool(self.study_path) and is_drawn_reference(
            os.path.dirname(os.path.abspath(self.study_path)), path)
        (self.ref_here if drawn else self.ref_file_rb).setChecked(True)
        self._show_reference()

    def save(self):
        """The step's one Check and save: the product settings (Product
        page), then the map and reference, then the Advanced settings (the
        library checks those against the map). Stops at the first refusal
        and says what was saved."""
        if not self.study_path:
            self._show(tr("Open or create a study first."), False)
            return
        saved = ""
        # The Advanced choices as clicked; saved after the map (below).
        self._pending_adv = self.advanced_fields()
        if self.before_save:
            res = self.before_save()
            if not res.ok:
                self._show(res.message, False)
                return
            saved = tr("Product settings saved.")
            self.refresh_advanced(load=False)   # the task may have changed
        try:
            mr = self.inputs()
        except RuntimeError as exc:
            self._show(str(exc), False)
            return
        problem = check_inputs(mr)
        if self.conf_min.text().strip() and mr.confidence_min is None:
            problem = tr("The confidence limit must be a number, "
                         "for example 0.5.")
        if problem:
            self.status.setText(
                (f"<b>{_esc(saved)}</b> " if saved else "")
                + f"<span style='color:#c62828'>{_esc(tr(problem))}</span>")
            return
        self.save_btn.setEnabled(False)
        self.status.setText(tr("Checking..."))
        map_reference_task.start(self, self.study_path, mr, self._done)

    def _done(self, res):
        self.save_btn.setEnabled(True)
        if res.ok:
            adv = self.save_advanced(getattr(self, "_pending_adv", None))
            if adv.ok and self.after_map:
                adv = self.after_map()
            if not adv.ok:
                self.status.setText(
                    f"<b>{_esc(tr(res.message))}</b> <span style='color:"
                    f"#c62828'>{_esc(tr(adv.message))}</span>")
                return
        self._show(res.message, res.ok)
        if res.ok:
            for n in res.notes:
                self.status.setText(
                    self.status.text() + "<br>"
                    + tr("Note: {note}").format(note=_esc(n)))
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
