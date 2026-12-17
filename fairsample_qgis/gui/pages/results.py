# SPDX-License-Identifier: GPL-2.0-or-later
"""Step 7b: results as per-group traffic lights.

Everything shown comes from the run's files via ``core.results`` and
``core.lights``; nothing is computed here. Omission and commission sit side
by side with equal weight; there is no combined light or score.
 "not enough data" is grey hatched, never amber.

A partial reference (``core.partial_view``) has no lights: three sections
(where the reference is, what it shows there, what is missing) with no
colour, and the way to draw the missing places.
"""
from qgis.PyQt.QtCore import Qt, QUrl
from qgis.PyQt.QtGui import QBrush, QColor, QDesktopServices
from qgis.PyQt.QtWidgets import (QAbstractItemView, QComboBox, QFileDialog,
                                 QHBoxLayout, QHeaderView, QLabel, QMenu,
                                 QMessageBox, QPushButton,
                                 QTableWidget, QTableWidgetItem, QVBoxLayout,
                                 QWidget)

from ...bridge import design_layers
from ...core import (design_view, exports, groups, lights, partial_view,
                     results)
from ..dialogs import notes_dialog
from ..i18n import tr

COLOURS = {
    lights.GREEN: "#4caf50",
    lights.AMBER: "#ffb300",
    lights.RED: "#e53935",
    lights.UNINFORMATIVE: "#9e9e9e",
    lights.UNKNOWN: "#ffffff",
}


def _bullets(lines):
    return "<ul>" + "".join(f"<li>{_esc(t)}</li>" for t in lines) + "</ul>"


def _cap(text) -> str:
    """First letter upper case (a column header)."""
    text = str(text)
    return text[:1].upper() + text[1:]


def _esc(text):
    return (str(text).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


class ResultsPage(QWidget):
    def __init__(self, iface=None, parent=None):
        super().__init__(parent)
        self.iface = iface
        self.res = None
        self.report = None
        # Set by the dock: draw the missing places of a partial reference
        # (called with the unit_ids to label), and whether that is possible
        # for the open study.
        self.on_fill_gaps = None
        self.fill_available = None
        lay = QVBoxLayout(self)

        top = QHBoxLayout()
        self.title = QLabel(tr("<b>Results</b>"))
        open_btn = QPushButton(tr("Open results folder..."))
        open_btn.clicked.connect(self._choose_folder)
        top.addWidget(self.title, 1)
        top.addWidget(open_btn)
        lay.addLayout(top)

        self.message = QLabel(tr("No results yet. Run the audit first, or open "
                              "a results folder."))
        self.message.setWordWrap(True)
        lay.addWidget(self.message)

        axis_row = QHBoxLayout()
        self.axis_label = QLabel(tr("Groups by"))
        axis_row.addWidget(self.axis_label)
        self.axis = QComboBox()
        self.axis.currentIndexChanged.connect(
            lambda _i: self._show_axis(self.axis.currentData()))
        axis_row.addWidget(self.axis, 1)
        lay.addLayout(axis_row)

        self.headline = QLabel()
        self.headline.setWordWrap(True)
        lay.addWidget(self.headline)

        self.table = QTableWidget()
        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.NoSelection)
        self.table.verticalHeader().setVisible(False)
        lay.addWidget(self.table, 1)

        self.legend = QLabel()
        self.legend.setWordWrap(True)
        self.legend.setTextFormat(Qt.TextFormat.RichText)
        self.legend_btn = QPushButton(tr("ⓘ What do the colours mean?"))
        self.legend_btn.setFlat(True)
        self.legend_btn.setCheckable(True)
        self.legend_btn.toggled.connect(self.legend.setVisible)
        self.legend.hide()
        lay.addWidget(self.legend_btn, 0, Qt.AlignmentFlag.AlignLeft)
        lay.addWidget(self.legend)

        self.words = QLabel()
        self.words.setWordWrap(True)
        self.words.setTextFormat(Qt.TextFormat.RichText)
        lay.addWidget(self.words)

        self._build_partial(lay)

        self.design_note = QLabel()
        self.design_note.setWordWrap(True)
        self.design_note.setTextFormat(Qt.TextFormat.RichText)
        lay.addWidget(self.design_note)

        buttons = QHBoxLayout()
        self.map_btn = QPushButton(tr("Show the design on the map"))
        self.map_btn.setToolTip(tr("Adds all places coloured by group and "
                                "the sampled places outlined"))
        self.map_btn.clicked.connect(self._show_on_map)
        self.html_btn = QPushButton(tr("Full technical report (HTML)"))
        self.html_btn.clicked.connect(self._open_html)
        self.notes_btn = QPushButton(tr("Notes..."))
        self.notes_btn.setToolTip(tr("Write notes on a group or a place. Notes "
                                  "never change a number."))
        self.notes_btn.clicked.connect(self._open_notes)
        self.export_btn = QPushButton(tr("Save a copy..."))
        self.export_btn.setToolTip(tr("Save the results or the design as CSV "
                                   "or GeoJSON. PDF comes later."))
        self.export_menu = QMenu(self.export_btn)
        self.export_btn.setMenu(self.export_menu)
        buttons.addWidget(self.map_btn)
        buttons.addWidget(self.html_btn)
        buttons.addWidget(self.notes_btn)
        buttons.addWidget(self.export_btn)
        buttons.addStretch(1)
        lay.addLayout(buttons)
        self._set_visible(False)

    def _build_partial(self, lay):
        """A partial reference: no lights, no colour (core.partial_view)."""
        self.partial_box = QWidget()
        pl = QVBoxLayout(self.partial_box)
        pl.setContentsMargins(0, 0, 0, 0)
        self.p_banner = QLabel()
        self.p_banner.setWordWrap(True)
        self.p_banner.setStyleSheet(
            "QLabel { background: #eeeeee; border: 1px solid #9e9e9e; "
            "padding: 6px; }")
        pl.addWidget(self.p_banner)
        self.p_where_title = QLabel(tr("<b>1. Where the reference is</b>"))
        pl.addWidget(self.p_where_title)
        self.p_where = self._plain_table()
        pl.addWidget(self.p_where)
        self.p_where_words = QLabel()
        self.p_where_words.setWordWrap(True)
        pl.addWidget(self.p_where_words)
        self.p_shows_title = QLabel(tr(
            "<b>2. What it shows there</b> (not representative; not an "
            "estimate)"))
        self.p_shows_title.setWordWrap(True)
        pl.addWidget(self.p_shows_title)
        self.p_shows = self._plain_table()
        pl.addWidget(self.p_shows)
        pl.addWidget(QLabel(tr("<b>3. What is missing for a real audit</b>")))
        self.p_gap_words = QLabel()
        self.p_gap_words.setWordWrap(True)
        self.p_gap_words.setTextFormat(Qt.TextFormat.RichText)
        pl.addWidget(self.p_gap_words)
        self.p_gaps = self._plain_table()
        pl.addWidget(self.p_gaps)
        row = QHBoxLayout()
        self.to_label_btn = QPushButton(tr("Show places to label on the map"))
        self.to_label_btn.clicked.connect(self._show_to_label)
        self.fill_btn = QPushButton(tr("Draw the missing buildings"))
        self.fill_btn.setToolTip(tr(
            "Copies your outlines into the study and opens the Label step "
            "with the places still to label"))
        self.fill_btn.clicked.connect(self._fill_gaps)
        row.addWidget(self.to_label_btn)
        row.addWidget(self.fill_btn)
        row.addStretch(1)
        pl.addLayout(row)
        lay.addWidget(self.partial_box)
        self.partial_box.setVisible(False)

    def _plain_table(self):
        t = QTableWidget()
        t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        t.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        t.verticalHeader().setVisible(False)
        return t

    def _is_partial(self):
        return partial_view.is_partial(self.report)

    # ------------------------------------------------------------ loading
    def show_folder(self, folder, name=None):
        """Load a finished run; problems are shown as a message, not raised."""
        try:
            res = results.locate(folder, name)
            report = results.read_report(res)
        except results.ResultsError as exc:
            self.res = self.report = None
            self.message.setText(str(exc))
            self._set_visible(False)
            return False
        self.res, self.report = res, report
        aoi = report.get("context", {}).get("aoi_name") or res.name
        self.title.setText(tr("<b>Results: {name}</b>").format(name=_esc(aoi)))
        self.message.setText("")
        partial = self._is_partial()
        self.axis.blockSignals(True)
        self.axis.clear()
        for ax in (partial_view.axes(report) if partial
                   else lights.axes(report)):
            self.axis.addItem(tr(groups.axis_title(ax)), ax)
        self.axis.blockSignals(False)
        if not partial:
            self.legend.setText(_bullets(
                f"{tr(lights.SHORT[s])}: {t}"
                for s, t in lights.legend(lights.materiality(report))))
        self.html_btn.setEnabled(res.report_html is not None)
        self.map_btn.setEnabled(res.design_gpkg is not None)
        self.export_menu.clear()
        for exp in exports.available(res):
            act = self.export_menu.addAction(exp.label)
            act.triggered.connect(lambda _=False, e=exp: self._export(e))
        self.export_btn.setEnabled(not self.export_menu.isEmpty())
        self._set_visible(True)
        if partial:
            self._show_partial_frame()
        self._show_axis(self.axis.currentData())
        return True

    def _show_partial_frame(self):
        """Swap the lights for the three partial sections."""
        rep = self.report
        for w in (self.headline, self.table, self.legend_btn, self.legend,
                  self.words):
            w.setVisible(False)
        self.partial_box.setVisible(True)
        self.p_banner.setText(_esc(partial_view.banner(rep)))
        todo = partial_view.gap(rep)[0]
        self.to_label_btn.setVisible(todo > 0)
        can = self.fill_available() if self.fill_available else False
        self.fill_btn.setVisible(todo > 0 and bool(can))

    def show_design_only(self, folder, name=None, check=False):
        """A design run with no report: strata/allocation table only.
        ``check``: Check mode, so say that the Label step comes next."""
        try:
            res = results.locate(folder, name)
            summary = design_view.summarise(results.read_design(res))
        except results.ResultsError as exc:
            self.res = self.report = None
            self.message.setText(str(exc))
            self._set_visible(False)
            return False
        self.res, self.report = res, None
        self.title.setText(
            tr("<b>Design: {name}</b>").format(name=_esc(res.name)))
        self.message.setText("")
        self.table.clear()
        self.table.setColumnCount(len(design_view.COLUMNS))
        self.table.setHorizontalHeaderLabels(list(design_view.COLUMNS))
        self.table.setRowCount(len(summary.rows))
        for r, row in enumerate(summary.rows):
            for c, v in enumerate(row):
                self.table.setItem(
                    r, c, QTableWidgetItem(design_view.cell(v, c)))
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch)
        self._fit_table()
        head = ""
        if summary.n_total is not None:
            head = f"<b>{summary.n_total} places sampled</b>"
        if summary.design_effect is not None:
            head += f" · design effect {summary.design_effect:.2f}"
        self.headline.setText(head)
        nxt = ("<p><b>" + _esc(tr(
            "Next: on the Label step, label the sampled places, then "
            "press Run audit.")) + "</b></p>") if check else ""
        self.design_note.setText(_bullets(summary.notes) + nxt)
        self.map_btn.setEnabled(res.design_gpkg is not None)
        self.export_menu.clear()
        for exp in exports.available(res):
            act = self.export_menu.addAction(exp.label)
            act.triggered.connect(lambda _=False, e=exp: self._export(e))
        self.export_btn.setEnabled(not self.export_menu.isEmpty())
        self._set_visible(True)
        for w in (self.axis, self.axis_label, self.legend_btn, self.legend,
                  self.words, self.html_btn):
            w.setVisible(False)
        self.design_note.setVisible(True)
        return True

    def _fit_table(self, t=None):
        """As tall as its rows (no empty band, no inner scroll bar); the
        page itself scrolls."""
        t = self.table if t is None else t
        t.resizeRowsToContents()
        h = t.horizontalHeader().height() + 2 * t.frameWidth()
        h += sum(t.rowHeight(r) for r in range(t.rowCount()))
        t.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        t.setFixedHeight(h + 2)

    def _set_visible(self, on):
        self.design_note.setVisible(False)
        self.partial_box.setVisible(False)
        for w in (self.axis, self.axis_label, self.headline, self.table,
                  self.legend_btn,
                  self.words, self.map_btn, self.html_btn,
                  self.notes_btn, self.export_btn):
            w.setVisible(on)
        self.legend.setVisible(on and self.legend_btn.isChecked())

    def _show_axis(self, axis):
        if not self.report or not axis:
            return
        if self._is_partial():
            self._show_partial_axis(axis)
            return
        rep = self.report
        mets = lights.metrics(rep)
        rows = lights.table(rep, axis)
        level = lights.overall(rep)
        self.headline.setText(
            (_esc(level) + "<br>" if level else "")
            + "<b>" + _esc(tr("Does the dataset work equally well for every "
                              "group?")) + "</b> "
            + _esc(lights.headline(rep, axis)))
        self.table.clear()
        self.table.setColumnCount(1 + len(mets))
        self.table.setRowCount(len(rows))
        self.table.setHorizontalHeaderLabels(
            ["Group"] + [_cap(m.get("label", m["id"])) for m in mets])
        for r, (group, cells) in enumerate(rows):
            self.table.setItem(r, 0, QTableWidgetItem(
                groups.plain_stratum(group)))
            for c, m in enumerate(mets, start=1):
                light = cells.get(m["id"])
                if light is not None:
                    self.table.setItem(r, c, self._cell(light))
        hdr = self.table.horizontalHeader()
        hdr.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self._fit_table()
        missing = lights.response_lines(rep, axis)
        self.words.setText(
            "<b>In plain words</b>" + _bullets(lights.sentences(rep, axis))
            + ("<b>Places that could not be interpreted</b>"
               + _bullets(missing) if missing else "")
            + "<b>What to do next</b>" + _bullets(lights.next_steps(rep, axis)))

    def _fill(self, table, headers, rows):
        table.clear()
        table.setColumnCount(len(headers))
        table.setRowCount(len(rows))
        table.setHorizontalHeaderLabels(headers)
        for r, row in enumerate(rows):
            for c, v in enumerate(row):
                table.setItem(r, c, QTableWidgetItem(str(v)))
        table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch)
        self._fit_table(table)

    def _show_partial_axis(self, axis):
        rep, pv = self.report, partial_view
        self._fill(self.p_where,
                   [tr("Group"), tr("Share of the area"),
                    tr("Places with the reference"),
                    tr("Share of those places")],
                   [(w.group, pv.pct(w.area_share), w.with_reference,
                     pv.pct(w.reference_share))
                    for w in pv.where_rows(rep, axis)])
        self.p_where_words.setText(" ".join(pv.where_lines(rep, axis)))
        shows = pv.shows_rows(rep, axis)
        self.p_shows_title.setVisible(bool(shows))
        self.p_shows.setVisible(bool(shows))
        # omission and commission side by side, equal weight
        self._fill(self.p_shows,
                   [tr("Group"), tr("Places"), tr("Missed (omission)"),
                    tr("Extra (commission)")],
                   [(s.group, s.places, pv.pct(s.omission),
                     pv.pct(s.commission)) for s in shows])
        self.p_gap_words.setText(_bullets(pv.gap_lines(rep)))
        self._fill(self.p_gaps,
                   [tr("Group"), tr("Sampled"), tr("Already there"),
                    tr("To label")],
                   [(g.group, g.sampled, g.already_there, g.to_label)
                    for g in pv.gap_rows(rep, axis)])

    @staticmethod
    def _cell(light):
        item = QTableWidgetItem(light.cell_text())
        colour = QColor(COLOURS[light.state])
        item.setData(Qt.ItemDataRole.DecorationRole, colour)  # swatch
        if light.state == lights.UNINFORMATIVE:
            item.setBackground(QBrush(colour, Qt.BrushStyle.BDiagPattern))
        n = "" if light.n is None else " · " + \
            tr("{n} places").format(n=light.n)
        item.setToolTip(f"{tr(lights.SHORT[light.state])}{n}")
        return item

    # ------------------------------------------------------------ actions
    def _choose_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self, tr("Open results folder"))
        if folder:
            self.show_folder(folder)

    def _show_on_map(self):
        if not self.res:
            return
        try:
            frame, _ = design_layers.show(self.res)
        except results.ResultsError as exc:
            self.message.setText(str(exc))
            return
        self.message.setText("")
        if self.iface is not None:
            self.iface.setActiveLayer(frame)
            self.iface.zoomToActiveLayer()

    def _show_to_label(self):
        if not self.res or not self._is_partial():
            return
        try:
            layer = design_layers.show_to_label(
                self.res, partial_view.to_label_ids(self.report),
                tr("Places to label"))
        except results.ResultsError as exc:
            self.message.setText(str(exc))
            return
        self.message.setText("")
        if self.iface is not None:
            self.iface.setActiveLayer(layer)
            self.iface.zoomToActiveLayer()

    def _fill_gaps(self):
        if self.on_fill_gaps and self._is_partial():
            self.on_fill_gaps(partial_view.to_label_ids(self.report))

    def _open_notes(self):
        if self.res:
            notes_dialog.NotesDialog(self.res, self).exec()

    def _open_html(self):
        if self.res and self.res.report_html:
            # in the browser: the report's layout needs a full web engine
            QDesktopServices.openUrl(
                QUrl.fromLocalFile(str(self.res.report_html)))

    def _export(self, exp):
        dest, _ = QFileDialog.getSaveFileName(
            self, exp.label, exp.default_name, exp.filter)
        if not dest:
            return
        try:
            exports.save_copy(exp, dest)
        except exports.ExportError as exc:
            QMessageBox.warning(self, tr("Could not save"), str(exc))
            return
        self.message.setText(tr("Saved {path}").format(path=dest))
