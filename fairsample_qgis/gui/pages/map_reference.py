# SPDX-License-Identifier: GPL-2.0-or-later
"""Check mode step 2: the map being checked, the reference, and the name
for the report (required). The coverage question waits on O-1. All logic is
in ``core.map_reference``; the library runs in a QgsTask.
"""
import os

from qgis.PyQt.QtWidgets import (QButtonGroup, QComboBox, QFileDialog,
                                 QFormLayout, QHBoxLayout, QLabel, QLineEdit,
                                 QPushButton, QRadioButton, QToolButton,
                                 QVBoxLayout, QWidget)

from ...bridge import map_reference_task
from ...core import audit_fields, map_download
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
_MAP_FLT = (f"Maps ({_VEC} {_RAS});;Vector layers ({_VEC});;"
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
        lay.addWidget(QLabel(tr("<b>Map and reference</b><br>Which map "
                             "are you checking, and what is it checked "
                                "against?")))
        form = QFormLayout()
        self.pred = self._file_row(form, "Map being checked *")
        # Only for map types FairSample can download (set_task).
        self.download_btn = QPushButton(
            tr("I don't have this map: download it for my area"))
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
        form.addRow(tr("Confidence column"), self.conf_field)
        form.addRow(tr("Minimum confidence"), self.conf_min)
        lay.addLayout(form)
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

    def _show_reference(self, *_):
        """Hide what cannot be used for this map type and choice."""
        self.ref_label.setVisible(not self._labels_only)
        self.ref_box.setVisible(not self._labels_only)
        self.ref_row.setVisible(self.ref_file_rb.isChecked())
        self.ref_note.setVisible(self._labels_only)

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
        for v in audit_fields.IOU_CHOICES:   # TEMPORARY until library PR (m)
            self.iou.addItem(f"{v * 100:g} %", v)
        iw.addWidget(self.iou)
        self.iou_hint = QLabel(tr(audit_fields.IOU_HINT))
        self.iou_hint.setWordWrap(True)
        iw.addWidget(self.iou_hint)
        ab.addWidget(self.iou_wrap)
        # The labels file's column names (Damage) are set where a labels
        # file made elsewhere is loaded: step 6, "Labels made elsewhere".
        # memory
        ab.addWidget(QLabel(tr("Where to read the map and the reference")))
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

    def _download(self):
        if not self.study_path:
            self._show(tr("Open or create a study first."), False)
            return
        dlg = MapDownloadDialog(self.study_path, self._products, self)
        if not dlg.exec() or not dlg.result:
            return
        res = dlg.result
        self.pred.setText(res.path)
        # the product id is the report name: the circularity check runs (#7)
        self.name.setText(res.product)
        self._show(res.message, True)
        for n in res.notes:
            self.status.setText(self.status.text() + "<br>"
                                + tr("Note: {note}").format(note=_esc(n)))

    def set_study(self, path):
        """Show what the study already holds (map, reference, name)."""
        self.study_path = path
        saved = read_saved(path) if path else MapReference()
        self.pred.setText(saved.predicted)
        self.ref.setText(saved.reference)
        (self.ref_here if saved.label_here
         else self.ref_file_rb).setChecked(True)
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
        return MapReference(self.pred.text().strip(), self.ref.text().strip(),
                            self.name.text().strip(),
                            self.conf_field.text().strip(), cmin,
                            label_here=here)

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
        mr = self.inputs()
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
