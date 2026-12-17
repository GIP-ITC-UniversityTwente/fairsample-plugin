# SPDX-License-Identifier: GPL-2.0-or-later
"""The FairSample dock: header, start screen, stepper, step
pages, problems bar, Back/Next and the settings-file drawer.

Skeleton: the step pages are placeholders; later milestones fill them in.
"""
import os

from qgis.core import QgsSettings
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (QDockWidget, QFileDialog, QFrame,
                                 QHBoxLayout, QLabel, QMessageBox,
                                 QPlainTextEdit, QPushButton,
                                 QScrollArea, QStackedWidget, QToolButton,
                                 QVBoxLayout, QWidget)

from ..bridge import design_layers, log
from ..core import results as results_core
from ..core import (digitise, field_labels, freshness, new_study,
                    point_grid, recent, reference_coverage, sample_summary,
                    study_file)
from .header import StudyBar, Stepper
from .pages.area import AreaPage
from .pages.labels import LabelPage
from .pages.groups import GroupsPage
from .pages.product import ProductPage
from .pages.sample import SamplePage
from .pages.size import SizePage
from .widgets import radio_css
from .pages.results import ResultsPage
from .pages.start import MODE_CHECK, MODE_PLAN, StartPage
from .i18n import tr, tr_noop

STEPS = [tr_noop("Area"), tr_noop("Product"), tr_noop("Groups"), tr_noop("Size"),
         tr_noop("Sample"), tr_noop("Label"), tr_noop("Results")]
NEEDS_SAMPLE = {"Label", "Results"}  # locked until a sample exists
# Check mode with a sample: steps that hold only the settings that decide
# which places are drawn are hidden (the sample is fixed).
FIXED_STEPS = ("Area", "Groups", "Size")
NOTES_MAX = 110  # px, the notes box when Validate/Budget printed something
SETTINGS_PREFIX = "fairsample/"


class Drawer(QWidget):
    """Collapsed, read-only preview of the study's settings file."""

    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.toggle = QToolButton()
        self.toggle.setText(tr("Settings file"))
        self.toggle.setCheckable(True)
        self.toggle.setArrowType(Qt.ArrowType.RightArrow)
        self.toggle.setToolButtonStyle(
            Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.toggle.setAutoRaise(True)
        self.toggle.toggled.connect(self._expand)
        self.text = QPlainTextEdit(readOnly=True)
        self.text.setVisible(False)
        lay.addWidget(self.toggle)
        lay.addWidget(self.text)

    def _expand(self, on):
        self.toggle.setArrowType(
            Qt.ArrowType.DownArrow if on else Qt.ArrowType.RightArrow)
        self.text.setVisible(on)

    def show_file(self, path):
        label = f"Settings file ({os.path.basename(path)})" if path else "Settings file"
        self.toggle.setText(label)
        if not path:
            self.text.setPlainText("")
            return
        try:
            text, problem = study_file.read_text(path)
        except OSError as e:
            self.text.setPlainText(
                tr("Could not open the file: {error}").format(error=e.strerror or e))
            return
        if problem:
            log.warning(f"{path}: {problem}")
            self.toggle.setText(label + "  ⚠")
            text = f"# ⚠ {problem}\n\n{text}"
        self.text.setPlainText(text)


class ProblemsBar(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.label = QLabel()
        self.show_btn = QPushButton(tr("Show"))
        lay.addWidget(self.label, 1)
        lay.addWidget(self.show_btn)
        self.set_problems([])

    def set_problems(self, problems):
        self.problems = list(problems)
        n = len(self.problems)
        self.label.setText("No problems" if n == 0 else
                           f"⚠ {n} thing{'s' if n != 1 else ''} to fix")
        self.show_btn.setEnabled(n > 0)


class FairSampleDock(QDockWidget):
    def __init__(self, iface, deps_folder, parent=None):
        super().__init__("FairSample", parent or iface.mainWindow())
        self.setObjectName("FairSampleDock")
        self.iface = iface
        self.deps_folder = deps_folder
        self.mode = MODE_CHECK
        self.study_path = None
        self.step = 0

        root = QWidget()
        lay = QVBoxLayout(root)

        # Header: study name, mode chip, settings cog (gui/header.py)
        self.study_bar = StudyBar()
        self.study_bar.settingsClicked.connect(self.open_health_dialog)
        self.study_bar.homeClicked.connect(self.leave_study)
        self.study_bar.switchModeClicked.connect(self._switch_mode)
        self.save_state = self.study_bar.save_state
        lay.addWidget(self.study_bar)

        # Start screen vs. study workflow
        self.views = QStackedWidget()
        self.start = StartPage()
        self.start.newStudy.connect(self._new_study)
        self.start.openStudy.connect(self._open_study)
        self.start.openRecent.connect(self._open_recent)
        self.start.set_recent(self._recent())
        self.views.addWidget(self.start)
        self.views.addWidget(self._build_study_view())
        lay.addWidget(self.views, 1)

        self.drawer = Drawer()
        lay.addWidget(self.drawer)
        root.setStyleSheet(radio_css(root))
        self.setWidget(root)

    def _fit_notes(self):
        box = self.notes_box
        line = box.fontMetrics().lineSpacing()
        frame = 2 * box.frameWidth() + 2 * int(box.document().documentMargin()) + 2
        if not box.toPlainText().strip():
            box.setFixedHeight(2 * line + frame)
            return
        # a plain text document measures its height in lines (wraps too)
        lines = max(2, int(box.document().size().height() + 0.5),
                    box.document().blockCount())
        box.setFixedHeight(min(NOTES_MAX, lines * line + frame))

    def _add_page(self, page):
        """Each step page sits in its own scroll area, so the dock can be
        made as short as the user likes (a long page scrolls instead of
        setting the dock's minimum height)."""
        # labels wrap, so a long sentence never sets the page's width
        # (no sideways scrolling in a narrow dock)
        for label in page.findChildren(QLabel):
            label.setWordWrap(True)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidget(page)
        self.pages.addWidget(scroll)

    def _fixed(self):
        """Check mode with a sample: the settings that decide which places
        are drawn are fixed, so the steps that hold only them are hidden."""
        return (self.mode == MODE_CHECK and self.study_path is not None
                and sample_summary.existing_design(self.study_path).exists)

    def _apply_fixed(self):
        """Hide Area, Groups and Size (and step 2's map type, place size
        and seed, and step 5's Run design) while the sample is fixed. To
        change them the study is opened in Plan mode."""
        on = self._fixed()
        for name in FIXED_STEPS:
            self.stepper.set_step_visible(STEPS.index(name), not on)
        self.product_page.set_fixed(on)
        self.sample_page.set_fixed(on)
        if on and STEPS[self.step] in FIXED_STEPS:
            self.go_to(STEPS.index("Product"))

    def _switch_mode(self):
        """Header chip: reopen the same study in the other mode. Same study
        file, sample and labels; Recent remembers the new mode."""
        if self.study_path:
            self._enter_study(MODE_PLAN if self.mode == MODE_CHECK else MODE_CHECK,
                              self.study_path, self.study_bar.name.text())

    def _open_in_plan(self):
        """Sample step, Check mode: change the sample in Plan mode."""
        if self.study_path:
            self._enter_study(MODE_PLAN, self.study_path,
                              self.study_bar.name.text())

    def _build_study_view(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        self.stepper = Stepper(STEPS, NEEDS_SAMPLE, self.go_to)
        lay.addWidget(self.stepper)
        self.pages = QStackedWidget()
        for i, name in enumerate(STEPS):
            if name == "Results":
                self.results_page = ResultsPage(self.iface)
                self.results_page.on_fill_gaps = self._fill_gaps
                self.results_page.fill_available = self._can_fill_gaps
                self._add_page(self.results_page)
                continue
            if name == "Label":
                self.label_page = LabelPage(self.iface)
                self.label_page.building_page.on_check_map = \
                    self._check_against_outlines
                self._add_page(self.label_page)
                continue
            if name == "Area":
                self.area_page = AreaPage(self.iface)
                self.area_page.on_saved = self._area_saved
                self._add_page(self.area_page)
                continue
            if name == "Product":
                self.product_page = ProductPage(self.iface)
                self.product_page.on_saved = self._area_saved
                self.map_page = self.product_page.map_page
                self._add_page(self.product_page)
                continue
            if name == "Groups":
                self.groups_page = GroupsPage(self.iface)
                self.groups_page.on_saved = self._area_saved
                self._add_page(self.groups_page)
                continue
            if name == "Size":
                self.size_page = SizePage(self.iface)
                self.size_page.on_saved = self._area_saved
                self._add_page(self.size_page)
                continue
            if name == "Sample":
                self.sample_page = SamplePage(self.iface)
                self.sample_page.on_run = self.run_design
                self.sample_page.on_plan = self._open_in_plan
                self._add_page(self.sample_page)
                continue
            page = QLabel(
                tr("<b>Step {n}: {name}</b><br>Not built yet.").format(n=i + 1, name=tr(name)))
            page.setAlignment(Qt.AlignmentFlag.AlignTop |
                              Qt.AlignmentFlag.AlignLeft)
            page.setWordWrap(True)
            self._add_page(page)
        lay.addWidget(self.pages, 1)
        self.problems = ProblemsBar()
        lay.addWidget(self.problems)
        self.notes_box = QPlainTextEdit(readOnly=True)
        # two lines while empty, up to NOTES_MAX px once Validate or Budget
        # print something (the page keeps the room otherwise)
        self.notes_box.textChanged.connect(self._fit_notes)
        self.notes_box.setPlaceholderText(
            tr("Validate checks the settings; Budget shows how many places "
               "to label."))
        lay.addWidget(self.notes_box)
        self._fit_notes()
        tools = QHBoxLayout()
        self.validate_btn = QPushButton(tr("Validate"))
        self.validate_btn.setToolTip(tr("Check the settings file. Refusals "
                                     "cannot be overridden."))
        self.validate_btn.clicked.connect(lambda: self.run_notes("validate"))
        self.budget_btn = QPushButton(tr("Budget"))
        self.budget_btn.setToolTip(
            tr("How many places you will need to label"))
        self.budget_btn.clicked.connect(lambda: self.run_notes("budget"))
        tools.addWidget(self.validate_btn)
        tools.addWidget(self.budget_btn)
        tools.addStretch(1)
        lay.addLayout(tools)
        nav = QHBoxLayout()
        self.back_btn = QPushButton(tr("Back"))
        self.next_btn = QPushButton(tr("Next"))
        self.back_btn.clicked.connect(lambda: self.go_to(self.step - 1))
        self.next_btn.clicked.connect(lambda: self.go_to(self.step + 1))
        self.check_btn = QPushButton(tr("Run audit"))
        self.check_btn.setToolTip(tr("Measure the dataset against the reference "
                                  "(runs in the background; Cancel in the "
                                     "task list)"))
        self.check_btn.clicked.connect(self.run_check)
        self.design_btn = QPushButton(tr("Run design"))
        self.design_btn.setToolTip(tr("Draw the sample (runs in the background; "
                                   "Cancel in the task list)"))
        self.design_btn.clicked.connect(self.run_design)
        nav.addWidget(self.back_btn)
        nav.addStretch(1)
        nav.addWidget(self.check_btn)
        nav.addWidget(self.design_btn)
        nav.addWidget(self.next_btn)
        lay.addLayout(nav)
        return w

    def _shown(self):
        return [i for i, b in enumerate(self.stepper.buttons)
                if not b.isHidden()]

    def go_to(self, index):
        shown = self._shown()
        direction = 1 if index >= self.step else -1
        index = max(0, min(index, len(STEPS) - 1))
        if index not in shown:      # a step this mode does not have
            ahead = [k for k in shown
                     if (k > index if direction > 0 else k < index)]
            if ahead:
                index = ahead[0] if direction > 0 else ahead[-1]
            else:   # nothing that way: the nearest shown step
                index = min(shown, key=lambda k: abs(k - index))
        if not self.stepper.buttons[index].isEnabled():
            index = self.step
        self.step = index
        if (STEPS[index] != "Sample"
                and getattr(self.sample_page, "summary", None) is not None):
            # e.g. leaving Label with every place finished ticks step 6
            self._mark_done(self.sample_page.summary)
        if STEPS[index] == "Sample":
            self._refresh_sample()
        elif STEPS[index] == "Label":
            # settings saved on other steps (e.g. the purpose) change what
            # the Label step offers
            self.label_page.building_page._refresh()
            self.label_page.enter()
        self.pages.setCurrentIndex(index)
        self.stepper.set_current(index)
        self.back_btn.setEnabled(index > shown[0])
        later = [i for i in shown if i > index]
        self.next_btn.setEnabled(
            bool(later) and self.stepper.buttons[later[0]].isEnabled())

    def show_results(self, folder, name=None):
        """Open a finished run on the Results step."""
        if self.results_page.show_folder(folder, name):
            self.stepper.set_sample_ready(True)
            if name:
                self.label_page.set_sample(folder, name)
            self.go_to(STEPS.index("Results"))

    def show_design(self, folder, name=None):
        """A finished design run: sampled places on the canvas, read-only.
        Opens Results when the run also produced a report."""
        try:
            res = results_core.locate(folder, name)
            frame, _ = design_layers.show(res)
        except results_core.ResultsError as exc:
            self.iface.messageBar().pushMessage(tr("FairSample"), str(exc), 1)
            return
        self.iface.setActiveLayer(frame)
        self.iface.zoomToActiveLayer()
        self._refresh_sample()
        if self.mode != MODE_CHECK:
            if self.sample_page.show_design(folder, name):
                self.label_page.set_sample(folder, name)
                self.stepper.set_sample_ready(True)
                self.go_to(STEPS.index("Sample"))
        elif res.has_report:
            self.show_results(folder, name)
        elif self.results_page.show_design_only(folder, name, check=True):
            self.label_page.set_sample(folder, name)
            self.stepper.set_sample_ready(True)
            self.go_to(STEPS.index("Results"))

    def run_notes(self, kind):
        """Validate or Budget in a QgsTask; show the notes in the message area."""
        if not self.study_path:
            self.iface.messageBar().pushMessage(
                tr("FairSample"), tr("Open a study settings file first."), 1)
            return
        from ..bridge import notes_task
        self.notes_box.setPlainText(tr("Working..."))
        notes_task.start(self, kind, self.study_path,
                         lambda out: self.notes_box.setPlainText(out.text))

    def _refresh_sample(self):
        """Re-read the study; Run design stays off while something is missing."""
        summary = self.sample_page.refresh()
        self._mark_done(summary)
        self.design_btn.setEnabled(self.study_path is not None
                                   and summary.ready)
        self.design_btn.setToolTip(
            summary.reason or "Draw the sample (runs in the background; "
            "Cancel in the task list)")

    def run_design(self):
        """Draw the sample in a QgsTask, then show it on the map."""
        if not self.study_path:
            self.iface.messageBar().pushMessage(
                tr("FairSample"), tr("Open a study settings file first."), 1)
            return
        if self._fixed():   # the button is hidden; never redraw here
            return
        summary = self.sample_page.refresh()
        if not summary.ready:
            self.iface.messageBar().pushMessage(tr("FairSample"), summary.reason, 1)
            return
        if not self.sample_page.confirm_replace():
            return
        if not self.confirm_old_library():
            return
        from ..bridge.run_task import start_design
        start_design(self, self.study_path)

    def run_check(self):
        """Run the study's measurement in a QgsTask, then show the results."""
        if not self.study_path:
            self.iface.messageBar().pushMessage(
                tr("FairSample"), tr("Open a study settings file first."), 1)
            return
        if not self.confirm_old_library():
            return
        from ..bridge.run_task import start_check
        start_check(self, self.study_path)

    def confirm_old_library(self):
        """True when the run may start. When the fairsample in memory is
        older than the one installed (Reinstall without a QGIS restart), ask:
        Cancel (default) or Run anyway."""
        why = freshness.stale(text=tr(freshness.OLD_LIBRARY))
        if not why:
            return True
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Warning)
        box.setWindowTitle(tr("Restart QGIS"))
        box.setText(why)
        run = box.addButton(tr("Run anyway"),
                            QMessageBox.ButtonRole.AcceptRole)
        cancel = box.addButton(tr("Cancel"), QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(cancel)
        self.old_library_box = box
        self._ask(box)
        return box.clickedButton() is run

    def _ask(self, box):
        box.exec()

    def _recent(self):
        """The recent studies whose file still exists (core.recent)."""
        text = QgsSettings().value(SETTINGS_PREFIX + "recent", "")
        return recent.existing(recent.parse(text))

    def _remember(self, path, mode, name):
        items = recent.add(recent.parse(
            QgsSettings().value(SETTINGS_PREFIX + "recent", "")),
            path, mode, name)
        QgsSettings().setValue(SETTINGS_PREFIX + "recent", recent.dump(items))
        self.start.set_recent(recent.existing(items))

    def _open_recent(self, path, mode):
        if not os.path.exists(path):
            self.start.set_recent(self._recent())
            return
        log.info(f"Open recent study {path}, mode={mode}")
        self._enter_study(mode, path, new_study.study_name(path))

    def _enter_study(self, mode, path, name):
        self.mode = mode
        self.study_path = path
        if path:
            self._remember(path, mode, name)
        self.product_page.set_mode(mode == MODE_CHECK)
        self.area_page.set_mode(mode == MODE_CHECK)
        self.label_page.set_mode(mode == MODE_CHECK)
        # Plan mode ends at Label; the drawn sample is shown on Sample.
        self.stepper.set_step_visible(STEPS.index("Results"),
                                      mode == MODE_CHECK)
        self.sample_page.clear_design()
        self.product_page.set_study(path)
        self.area_page.set_study(path)
        self.groups_page.set_study(path)
        self.size_page.set_study(path)
        self.sample_page.set_study(path)
        self.label_page.set_study(path)
        self.study_bar.set_study(
            name, tr("Audit") if mode == MODE_CHECK else tr("Plan"),
            tr("Audit an existing dataset") if mode == MODE_CHECK
            else tr("Plan where to collect samples"),
            tr("Switch to Plan mode") if mode == MODE_CHECK
            else tr("Switch to Audit mode"))
        self.drawer.show_file(path)
        check = mode == MODE_CHECK
        self.check_btn.setVisible(check)
        self.design_btn.setVisible(not check)
        self.check_btn.setEnabled(path is not None)
        self._refresh_sample()
        self.validate_btn.setEnabled(path is not None)
        self.budget_btn.setEnabled(path is not None)
        self.notes_box.clear()
        self._load_existing_sample()
        # Step 2 is Product in both modes; Check mode adds Map & reference.
        self.views.setCurrentIndex(1)
        self.go_to(0)

    def _check_against_outlines(self, ref_path):
        """A plan study with drawn outlines: reopen it in Check mode with the
        outlines filled in as the reference; the map is chosen on step 2.
        Same study file, sample and labels."""
        path, name = self.study_path, self.study_bar.name.text()
        self._enter_study(MODE_CHECK, path, name)
        self.map_page.set_reference(ref_path)
        self.go_to(STEPS.index("Product"))
        self.map_page.status.setText(tr(
            "Your drawn outlines are filled in as the reference. Choose the "
            "dataset you are auditing, then save."))

    def _can_fill_gaps(self):
        """A Buildings study whose reference file covers only some places
        (the outlines are not yet copied in)."""
        p = self.study_path
        return bool(p) and reference_coverage.is_partial(p) \
            and digitise.reference_state(p) == "other"

    def _fill_gaps(self, to_label):
        """Partial reference: copy the outlines in, then draw the places
        still to label on the Label step (core.digitise.fill_gaps)."""
        if not self.study_path:
            return
        if not self.label_page.building_page._stop_edit(commit=True):
            return
        res = digitise.fill_gaps(self.study_path, to_label)
        if not res.ok:
            self.iface.messageBar().pushMessage(
                tr("FairSample"), tr(res.message), 1)
            return
        self._enter_study(MODE_CHECK, self.study_path,
                          self.study_bar.name.text())
        self.go_to(STEPS.index("Label"))
        self.iface.messageBar().pushMessage(tr("FairSample"), res.message, 0)

    def leave_study(self):
        """Back to the start screen. Outlines being drawn are saved first
        (if they cannot be, the study stays open and the page says why).
        The study stays in the Recent list."""
        if not self.label_page.building_page._stop_edit(commit=True):
            return
        self.study_bar.set_study(None, "", "")
        self.start.set_recent(self._recent())
        self.views.setCurrentIndex(0)

    def _load_existing_sample(self):
        """A study reopened with a sample already drawn: load Label and
        Results and unlock them (no layers added; the step stays)."""
        self.stepper.set_sample_ready(False)
        ex = sample_summary.existing_design(self.study_path)
        if not ex.exists:
            return
        try:
            res = results_core.locate(ex.folder, ex.name)
        except results_core.ResultsError:
            return
        if self.mode != MODE_CHECK:
            ok = self.sample_page.show_design(ex.folder, ex.name)
        else:
            # the sample is fixed in Check mode: its table on Sample too
            self.sample_page.show_design(ex.folder, ex.name)
            ok = (self.results_page.show_folder(ex.folder, ex.name)
                  if res.has_report
                  else self.results_page.show_design_only(
                      ex.folder, ex.name, check=True))
        if ok:
            self.label_page.set_sample(ex.folder, ex.name)
            self.stepper.set_sample_ready(True)

    def _area_saved(self, _res):
        self.drawer.show_file(self.study_path)
        self._refresh_sample()

    def _mark_done(self, summary):
        """Tick the steps whose settings are complete, and Sample once a
        sample exists for this study."""
        done = {STEPS.index(i.label) for i in summary.items if i.ok}
        ex = sample_summary.existing_design(self.study_path)
        if ex.exists:
            done.add(STEPS.index("Sample"))
            # Check mode: Results is done once a check report exists.
            if self.mode == MODE_CHECK and any(
                    f.endswith("_report.json") for f in ex.report_files):
                done.add(STEPS.index("Results"))
            # Check mode: Label is done once every sampled place is
            # finished there (outlines, a class, or every point classed).
            if self.mode == MODE_CHECK and (
                    digitise.outlines_finished(self.study_path)
                    or field_labels.labels_finished(self.study_path)
                    or point_grid.labels_finished(self.study_path)):
                done.add(STEPS.index("Label"))
        self.stepper.set_done(done)
        self._apply_fixed()

    def _new_study(self, mode):
        from .dialogs.new_study_dialog import NewStudyDialog
        dlg = NewStudyDialog(self, plan=(mode != MODE_CHECK))
        if not dlg.exec():
            return
        path = dlg.result_study.path
        log.info(f"New study {path}, mode={mode}")
        QgsSettings().setValue(SETTINGS_PREFIX + "last_dir",
                               os.path.dirname(path))
        self._enter_study(mode, path, dlg.study_name)

    def _open_study(self):
        s = QgsSettings()
        last = s.value(SETTINGS_PREFIX + "last_dir", "")
        path, _ = QFileDialog.getOpenFileName(self, tr("Open study"), last,
                                              "Study settings (*.yaml *.yml *.toml)")
        if not path:
            return
        s.setValue(SETTINGS_PREFIX + "last_dir", os.path.dirname(path))
        mode = self.start.mode_of(path) or self._ask_mode()
        if not mode:
            return
        log.info(f"Open study {path}, mode={mode}")
        self._enter_study(mode, path, new_study.study_name(path))

    def _ask_mode(self):
        """A study file does not record its mode: ask when it is not in Recent."""
        box = QMessageBox(self)
        box.setWindowTitle(tr("Open study"))
        box.setText(tr("How do you want to work with this study?"))
        check = box.addButton(tr("Audit an existing dataset"),
                              QMessageBox.ButtonRole.AcceptRole)
        plan = box.addButton(tr("Plan where to collect samples"),
                             QMessageBox.ButtonRole.AcceptRole)
        box.addButton(QMessageBox.StandardButton.Cancel)
        box.exec()
        clicked = box.clickedButton()
        return (MODE_CHECK if clicked is check
                else MODE_PLAN if clicked is plan else None)

    def open_health_dialog(self):
        from .dialogs.health_dialog import HealthDialog
        dlg = HealthDialog(self.deps_folder, self)
        dlg.start_check()
        dlg.exec()

    def open_setup_dialog(self):
        """First run with missing packages: the installer (field build) or the health
        dialog with plain instructions (official build, no installer)."""
        try:
            from .dialogs.deps_dialog import DepsDialog
        except ImportError:
            self.open_health_dialog()
            return
        DepsDialog(self.deps_folder, self).exec()
