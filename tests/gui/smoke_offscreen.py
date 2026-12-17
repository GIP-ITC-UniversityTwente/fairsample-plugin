# SPDX-License-Identifier: GPL-2.0-or-later
"""Offscreen GUI smoke test for the whole plugin (plain script, not pytest).

Run through run_smoke.ps1 (QGIS 4.0's Python, QT_QPA_PLATFORM=offscreen). It
builds the dock, every page and every dialog, and pokes the cheap, library-free
paths. No QgsTask that runs the library is started; nothing is written into the
repo (the fixtures are copied to a temp folder). The last log line is
"SMOKE: N passed, M failed" (python-qgis.bat may crash at teardown, so the
caller reads the log, not the exit code).

Usage: python smoke_offscreen.py [logfile]
"""
import importlib
import importlib.util
import inspect
import os
import pkgutil
import shutil
import sys
import tempfile
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN_ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
REPO_ROOT = os.path.abspath(os.path.join(PLUGIN_ROOT, ".."))
FIXTURES = os.path.join(PLUGIN_ROOT, "tests", "fixtures")
LOG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "smoke.log")

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, PLUGIN_ROOT)

_log = open(LOG, "w", encoding="utf-8")


def out(line):
    print(line, flush=True)
    _log.write(line + "\n")
    _log.flush()


# ---- harness --------------------------------------------------------------
RESULTS = []          # (status, name, reason)
ASYNC_ERRORS = []     # exceptions seen by excepthook / Qt message handler


def _hook(tp, val, tb):
    ASYNC_ERRORS.append("".join(traceback.format_exception(tp, val, tb)).strip())


sys.excepthook = _hook


def record(status, name, reason=""):
    RESULTS.append((status, name, reason))
    out(f"{status:5} {name}" + (f" - {reason}" if reason else ""))


class Skip(Exception):
    """Raised by a check that cannot run here (reason = the message)."""


def check(name, fn, xfail=None):
    """Run fn; PASS if it raises nothing and no slot error appeared."""
    before = len(ASYNC_ERRORS)
    try:
        fn()
        err = ASYNC_ERRORS[before:]
        if err:
            raise RuntimeError("exception in a slot: " + err[-1].splitlines()[-1])
    except Skip as exc:
        record("SKIP", name, str(exc))
        return True
    except Exception as exc:  # noqa: BLE001
        reason = f"{type(exc).__name__}: {exc}"
        if xfail:
            record("XFAIL", name, f"{xfail} ({reason})")
        else:
            record("FAIL", name, reason)
            out("      " + traceback.format_exc().strip().replace("\n", "\n      "))
        return False
    if xfail:
        record("FAIL", name, "expected to fail but passed (remove XFAIL): " + xfail)
        return False
    record("PASS", name)
    return True


def ensure(cond, msg="assertion failed"):
    if not cond:
        raise AssertionError(msg)


# ---- environment ----------------------------------------------------------
try:
    import fairsample  # noqa: F401
    FS_SOURCE = "importable already (" + os.path.dirname(fairsample.__file__) + ")"
except ImportError:
    pkg = os.path.join(REPO_ROOT, "package")
    sys.path.insert(0, pkg)
    try:
        import fairsample  # noqa: F401,F811
        FS_SOURCE = "NOT installed; used package/ on sys.path"
    except ImportError as exc:
        FS_SOURCE = f"UNAVAILABLE ({exc})"
out(f"python {sys.version.split()[0]}; fairsample: {FS_SOURCE}")

from qgis.core import Qgis, QgsApplication  # noqa: E402
from qgis.PyQt import QtCore  # noqa: E402
from qgis.PyQt.QtWidgets import QWidget  # noqa: E402

app = QgsApplication([], False)
app.initQgis()
out(f"QGIS {Qgis.version()}")


def _qt_msg(mode, ctx, msg):
    low = msg.lower()
    if "setproperty" in low or "unknown property" in low or \
            mode in (QtCore.QtMsgType.QtCriticalMsg, QtCore.QtMsgType.QtFatalMsg):
        ASYNC_ERRORS.append(f"Qt message: {msg}")


QtCore.qInstallMessageHandler(_qt_msg)

TMP = tempfile.mkdtemp(prefix="fs_smoke_")
WORK = os.path.join(TMP, "fixtures")
shutil.copytree(FIXTURES, WORK)
STUDY = os.path.join(WORK, "study.yaml")
OUT = os.path.join(WORK, "out")
DEPS = os.path.join(TMP, "deps")
os.makedirs(DEPS, exist_ok=True)
out(f"work folder: {WORK}")


class _Iface:
    """Permissive stand-in for QgisInterface."""

    def __init__(self):
        self.messages = []

    def mainWindow(self):
        return None

    def messageBar(self):
        me = self

        class _Bar:
            def pushMessage(self, *a, **k):
                me.messages.append(a)

            def __getattr__(self, n):
                return lambda *a, **k: None
        return _Bar()

    def __getattr__(self, name):
        return lambda *a, **k: None


IFACE = _Iface()

from fairsample_qgis.gui import dock as dock_mod  # noqa: E402
from fairsample_qgis.gui.pages.start import MODE_CHECK, MODE_PLAN  # noqa: E402
from fairsample_qgis.core import sample_summary  # noqa: E402
from fairsample_qgis.core import results as results_core  # noqa: E402
import fairsample_qgis.gui.dialogs as dialogs_pkg  # noqa: E402
import fairsample_qgis.gui.pages as pages_pkg  # noqa: E402


# ---- discovery ------------------------------------------------------------
def discover(pkg):
    found = []
    for m in pkgutil.iter_modules(pkg.__path__):
        mod = importlib.import_module(f"{pkg.__name__}.{m.name}")
        for n, cls in inspect.getmembers(mod, inspect.isclass):
            if cls.__module__ == mod.__name__ and issubclass(cls, QWidget):
                found.append((f"{m.name}.{n}", cls))
    return found


def build(cls):
    """Instantiate with whatever args we can supply; return (obj|None, why)."""
    params = [p for p in inspect.signature(cls.__init__).parameters.values()
              if p.name != "self" and p.default is p.empty
              and p.kind in (p.POSITIONAL_OR_KEYWORD, p.POSITIONAL_ONLY)]
    res = results_core.locate(OUT, None)
    supply = {"iface": IFACE, "target": DEPS, "folder": DEPS, "res": res,
              "report_html": res.report_html, "on_select": lambda i: None}
    args = []
    for p in params:
        if p.name not in supply:
            return None, f"needs argument '{p.name}'"
        args.append(supply[p.name])
    return cls(*args), ""


def check_discovered():
    for kind, pkg in (("page", pages_pkg), ("dialog", dialogs_pkg)):
        for name, cls in discover(pkg):
            label = f"construct {kind} {name}"
            before = len(ASYNC_ERRORS)
            try:
                obj, why = build(cls)
            except Exception as exc:  # noqa: BLE001
                record("FAIL", label, f"{type(exc).__name__}: {exc}")
                out("      " + traceback.format_exc().strip().replace("\n", "\n      "))
                continue
            if obj is None:
                record("SKIP", label, why)
                continue
            if len(ASYNC_ERRORS) > before:
                record("FAIL", label, ASYNC_ERRORS[-1].splitlines()[-1])
            else:
                record("PASS", label)
            obj.deleteLater()


# ---- dock -----------------------------------------------------------------
def dock_walk(mode):
    d = dock_mod.FairSampleDock(IFACE, DEPS)
    d._enter_study(mode, STUDY, "study")
    ensure(d.mode == mode)
    # labels name the mode (check the map / collect samples), never mixed
    check = mode == MODE_CHECK
    ensure(("audit the dataset" in d.area_page.header.text()) == check,
           "Area header does not follow the mode")
    ensure(("audit inside" in d.area_page.keep_title.text()) == check,
           "Area 'only ... inside' does not follow the mode")
    ensure(("place to check" in d.product_page.size_label.text()) == check,
           "Product size question does not follow the mode")
    # plan mode ends at Label: no Results step; check mode has 7 steps, or
    # 4 once a sample exists (Area, Groups, Size hidden: the sample is
    # fixed). The fixture study has a sample.
    res_btn = d.stepper.buttons[dock_mod.STEPS.index("Results")]
    ensure(res_btn.isHidden() != check, "Results step visibility by mode")
    total = ("of 4" if sample_summary.existing_design(STUDY).exists
             else "of 7") if check else "of 6"
    ensure(total in d.stepper.title.text(),
           "step count: " + d.stepper.title.text())
    ensure(d.label_page.check_note.isHidden() != check,
           "Check-mode Label line by mode")
    # every step scrolls, so the dock can be made short (no page sets a
    # tall minimum height)
    for i in range(d.pages.count()):
        d.pages.setCurrentIndex(i)
        h = d.widget().minimumSizeHint().height()
        ensure(h < 500, f"step {i}: dock minimum height {h} px")
    # the notes box is two lines while empty and grows (to a limit) with text
    empty_h = d.notes_box.height()
    d.notes_box.setPlainText("\n".join(f"line {k}" for k in range(6)))
    full_h = d.notes_box.height()
    d.notes_box.setPlainText("x\n" * 50)
    ensure(empty_h < 70 and empty_h < full_h <= dock_mod.NOTES_MAX
           and d.notes_box.height() == dock_mod.NOTES_MAX,
           f"notes box heights {empty_h}, {full_h}, {d.notes_box.height()}")
    d.notes_box.clear()
    # the study is remembered on the start screen, as a link
    ensure("<a href='0'>" in d.start.recent.text(),
           f"recent list not filled: {d.start.recent.text()!r}")
    n = len(dock_mod.STEPS)
    ensure(d.pages.count() == n, "page count != steps")
    # the fixture study already has a sample: reopening it unlocks Label
    # and Results, with the sample loaded
    ensure(all(b.isEnabled() for b in d.stepper.buttons),
           "Label/Results locked although the study has a sample")
    loaded = d.results_page if check else d.sample_page.design_view
    ensure(loaded.res is not None, "existing sample not loaded")
    d.stepper.set_sample_ready(False)   # as for a study without a sample
    locked = {dock_mod.STEPS[i] for i, b in enumerate(d.stepper.buttons)
              if not b.isEnabled()}
    ensure(locked == dock_mod.NEEDS_SAMPLE, f"locked steps {sorted(locked)}")
    ensure(d.check_btn.isHidden() == (mode != MODE_CHECK), "Run check visibility")
    ensure(d.design_btn.isHidden() == (mode == MODE_CHECK), "Run design visibility")
    for i in range(n):
        d.go_to(i)
        name = dock_mod.STEPS[i]
        hidden = d.stepper.buttons[i].isHidden()
        if name in dock_mod.NEEDS_SAMPLE or hidden:
            ensure(d.step != i, f"locked or hidden step {name} was entered")
        else:
            ensure(d.step == i, f"step {name} not reachable")
    d.stepper.set_sample_ready(True)
    for i in range(n):
        d.go_to(i)
        ensure(d.step == i or d.stepper.buttons[i].isHidden(), f"step {i}")
    # finished steps get a tick badge and keep their number (with steps 1
    # and 2 shown: not in Check mode with a sample, where Area is hidden)
    if not d._fixed():
        d.stepper.set_done({0, 1})
        d.go_to(0)
        b0, b1 = d.stepper.buttons[0], d.stepper.buttons[1]
        ensure(b0.text() == "1" and b1.text() == "2"
               and b1.property("done") and not b0.property("done"),
               f"done marks {b0.text()!r} {b1.text()!r}")
    d.go_to(0)
    ensure(not d.back_btn.isEnabled(), "Back enabled on first step")
    d.deleteLater()


def dock_start_screen():
    d = dock_mod.FairSampleDock(IFACE, DEPS)
    ensure(d.views.currentIndex() == 0, "start screen first")
    ensure(d.study_bar.home.isHidden(), "Studies button with no study")
    # 'Studies' leads back to the start screen, study kept in Recent
    d._enter_study(MODE_PLAN, STUDY, "study")
    ensure(d.views.currentIndex() == 1 and not d.study_bar.home.isHidden(),
           "Studies button missing in a study")
    # the mode chip switches the same study to the other mode and back
    ensure(d.study_bar.switch_action.text() == "Switch to Audit mode",
           d.study_bar.switch_action.text())
    d.study_bar.switch_action.trigger()
    ensure(d.mode == MODE_CHECK and d.study_path == STUDY
           and d.study_bar.switch_action.text() == "Switch to Plan mode",
           "chip did not switch to Check mode")
    d.study_bar.switch_action.trigger()
    ensure(d.mode == MODE_PLAN, "chip did not switch back to Plan mode")
    d.study_bar.home.click()
    ensure(d.views.currentIndex() == 0, "Studies did not go back to start")
    ensure(d.study_bar.chip.isHidden(), "mode chip left on the start screen")
    ensure("<a href='0'>" in d.start.recent.text(), "study not in Recent")
    d.deleteLater()


def dock_check_mode_locks_sample_settings():
    """Check mode with a sample: Area, Groups and Size are hidden, step 2
    shows only the map, reference and what is used, step 5 has no Run
    design but a way to Plan mode; plan mode shows every step."""
    work = os.path.join(TMP, "locked")
    shutil.copytree(FIXTURES, work)
    d = dock_mod.FairSampleDock(IFACE, DEPS)
    sp = os.path.join(work, "study.yaml")
    d._enter_study(MODE_CHECK, sp, "study")
    if not sample_summary.existing_design(sp).exists:
        d.deleteLater()
        return   # the fixture has no sample in its output folder
    btn = d.stepper.buttons
    S = dock_mod.STEPS
    for name in ("Area", "Groups", "Size"):
        ensure(btn[S.index(name)].isHidden(), name + " shown")
    ensure(d.step == S.index("Product"), "did not start on Product")
    ensure("Step 1 of 4" in d.stepper.title.text(), d.stepper.title.text())
    shown = [b.text() for b in btn if not b.isHidden()]
    ensure(shown == ["1", "2", "3", "4"], f"step numbers {shown}")
    ensure(d.product_page.adv.isHidden()
           and d.map_page.adv_box.isAncestorOf(d.product_page.cores_box)
           and d.product_page.seed.isHidden(),
           "one Advanced drawer under Map and reference, without the seed")
    p = d.product_page
    ensure(p.cards_box.isHidden() and p.seed.isHidden()
           and not d.map_page.isHidden(), "step 2 fields")
    sp_page = d.sample_page
    ensure(sp_page.run_btn.isHidden() and not sp_page.plan_btn.isHidden(),
           "Run design must be hidden, Plan mode offered")
    sp_page.plan_btn.click()
    ensure(d.mode == MODE_PLAN and not btn[S.index("Area")].isHidden()
           and not sp_page.run_btn.isHidden()
           and not p.cards_box.isHidden(), "plan mode hides steps")
    ensure(not p.adv.isHidden()
           and not d.map_page.adv_box.isAncestorOf(p.adv_box),
           "plan mode keeps its own drawer")
    ensure([b.text() for b in btn if not b.isHidden()]
           == [str(k) for k in range(1, 7)], "plan mode step numbers")
    d.deleteLater()


def dock_design_run_loads_label():
    """A study opened before its first design run: when the (design-only)
    run is shown, the Label step gets the places to draw in, and the
    Damage section stays hidden for a Buildings study."""
    work = os.path.join(TMP, "design_only")
    shutil.copytree(FIXTURES, work)
    out = os.path.join(work, "out")
    for f in os.listdir(out):
        if "_report" in f:
            os.remove(os.path.join(out, f))
    hold = out + "_hold"
    os.rename(out, hold)
    d = dock_mod.FairSampleDock(IFACE, DEPS)
    d._enter_study(MODE_PLAN, os.path.join(work, "study.yaml"), "study")
    bp = d.label_page.building_page
    ensure(bp.session is None, "places before any design run")
    ensure(d.label_page.field_page.isHidden(),
           "Damage section shown for a Buildings study")
    os.rename(hold, out)
    d.show_design(out, "testburg")
    ensure(bp.session is not None and bp.session.order,
           "Label has no places after the design run: " + bp.intro.text())
    ensure(d.step == dock_mod.STEPS.index("Sample"), "Sample not shown")
    ensure(not d.sample_page.design_view.isHidden(),
           "design table not shown on Sample")
    # purpose training: no bridge to a check; switching back is seen as
    # soon as the Label step is opened again
    sp = os.path.join(work, "study.yaml")
    with open(sp, encoding="utf-8") as fh:
        orig = fh.read()
    with open(sp, "w", encoding="utf-8") as fh:
        fh.write(orig.replace("  task: instance\n",
                              "  task: instance\n  purpose: training\n"))
    d.go_to(dock_mod.STEPS.index("Label"))
    ensure(bp.use_btn.isHidden() and not bp.training_note.isHidden(),
           "training study offers a check")
    with open(sp, "w", encoding="utf-8") as fh:
        fh.write(orig)
    d.go_to(dock_mod.STEPS.index("Sample"))
    d.go_to(dock_mod.STEPS.index("Label"))
    ensure(not bp.use_btn.isHidden() and bp.training_note.isHidden(),
           "training note kept after switching back")
    # Next from Label goes nowhere in plan mode (no Results step)
    d.go_to(dock_mod.STEPS.index("Label"))
    ensure(not d.next_btn.isEnabled(), "Next enabled on the last plan step")
    d.go_to(dock_mod.STEPS.index("Results"))
    ensure(d.step == dock_mod.STEPS.index("Label"), "hidden Results entered")
    # 'labels made elsewhere' is a closed drawer
    ensure(d.label_page.elsewhere.isHidden(), "labels-elsewhere not closed")
    # plan mode: the outlines lead to a check of a map, in Check mode
    from fairsample_qgis.core import digitise as dg
    ensure(bp.use_btn.text() == "Audit a dataset against these outlines",
           "plan-mode button: " + bp.use_btn.text())
    bp.use_reference()
    ensure(d.mode == MODE_CHECK, "study not reopened in Check mode")
    ensure(d.map_page.ref.text() == dg.reference_path(
        os.path.join(work, "study.yaml")), "outlines not filled in")
    ensure(d.step == dock_mod.STEPS.index("Product"), "not on step 2")
    ensure(bp.use_btn.text() == "Use my outlines as the reference",
           "check-mode button: " + bp.use_btn.text())
    bp._stop_edit(commit=False)
    d.deleteLater()


def dock_show_results():
    d = dock_mod.FairSampleDock(IFACE, DEPS)
    d._enter_study(MODE_CHECK, STUDY, "study")
    d.show_results(OUT, "testburg")
    ensure(d.step == dock_mod.STEPS.index("Results"), "Results not opened")
    d.deleteLater()


def run_lets_go_of_the_design_file():
    """A run rewrites the design GeoPackage; with its layers on the map
    Windows refuses, so the run task removes them first and puts them back."""
    from qgis.core import QgsProject
    from fairsample_qgis.bridge import design_layers, run_task
    from fairsample_qgis.core import results as results_core
    work = os.path.join(TMP, "release")
    shutil.copytree(OUT, work)
    gpkg = os.path.join(work, "testburg_design.gpkg")
    shutil.copy(gpkg, gpkg + ".new")
    design_layers.show(results_core.locate(work, "testburg"))

    def held():
        return [lid for lid, lyr in QgsProject.instance().mapLayers().items()
                if design_layers._same(lyr.source().split("|")[0], gpkg)]
    ids = held()
    ensure(len(ids) == 2, f"design layers not shown: {len(ids)}")
    ensure(design_layers.release(gpkg) == 2, "release did not remove both")
    ensure(not any(i in QgsProject.instance().mapLayers() for i in ids),
           "layers still in the project")
    os.replace(gpkg + ".new", gpkg)   # PermissionError while still held
    # the run task's helper lets go, then puts them back after the run
    study = fresh_study("release.yaml", COMPLETE_STUDY + "output: {dir: '"
                        + work.replace(os.sep, "/") + "', name: testburg}"
                        + chr(10))
    design_layers.show(results_core.locate(work, "testburg"))
    restore = run_task._release(study)
    ensure(not held(), "run did not let go")
    restore()
    ensure(len(held()) == 2, "layers not put back")
    design_layers.release(gpkg)


# ---- exercised paths ------------------------------------------------------
def fresh_study(name, text=None):
    p = os.path.join(WORK, name)
    if text is None:
        shutil.copy(STUDY, p)
    else:
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(text)
    return p


def product_sizes():
    from fairsample_qgis.gui.pages.product import ProductPage
    p = ProductPage(IFACE)
    p.set_study(fresh_study("prod.yaml"))
    ensure(p._size() == 250.0, f"size read back {p._size()}")
    for b in p.sizes.buttons():
        b.setChecked(True)
        ensure(p._size() is not None, "size None")
    p.custom_rb.setChecked(True)
    p.custom.setValue(333.0)
    ensure(p._size() == 333.0)
    p.set_mode(False)
    p.set_mode(True)
    p.deleteLater()


def size_page():
    from fairsample_qgis.gui.pages.size import SizePage
    p = SizePage(IFACE)
    p.set_study(fresh_study("size.yaml"))
    p.own_rb.setChecked(True)
    p.own_n.setValue(50)
    p.minutes.setValue(2.0)
    p.fields()
    p.auto_rb.setChecked(True)
    p.deleteLater()


def area_page():
    from fairsample_qgis.gui.pages.area import AreaPage
    p = AreaPage(IFACE)
    p.set_study(fresh_study("area.yaml"))
    # the saved area (aoi.path) is shown again on reopen
    ensure(p.rb_file.isChecked() and p.file_edit.text().endswith(
        "aoi.geojson"), f"saved area not shown: {p.file_edit.text()!r}")
    n0 = len(p._rows)
    row = p.add_row(reason="smoke")
    ensure(len(p._rows) == n0 + 1)
    p.remove_row(row)
    ensure(len(p._rows) == n0)
    p.deleteLater()


def groups_page():
    from fairsample_qgis.gui.pages.groups import GroupsPage
    p = GroupsPage(IFACE)
    ensure(len(p.cards) > 0, "no group cards")
    p.set_study(fresh_study("groups.yaml"))
    p.cards[0].tick.setChecked(True)
    p.choices()
    p.cards[0].tick.setChecked(False)
    p.own_card.tick.setChecked(True)
    p.own_card.tick.setChecked(False)
    p.deleteLater()


def advanced_drawers():
    from fairsample_qgis.core import design_fields as df
    from fairsample_qgis.core import groups as gr
    from fairsample_qgis.gui.pages.groups import GroupsPage
    from fairsample_qgis.gui.pages.product import ProductPage
    # Product: closed by default, inputs round trip, never-list absent
    p = ProductPage(IFACE)
    p.set_study(fresh_study("adv_prod.yaml"))
    # Check mode: no Product drawer; its items sit in the one Advanced
    # drawer under Map and reference (closed by default)
    ensure(p.adv.isHidden() and not p.map_page.adv.isChecked()
           and p.map_page.adv_box.isAncestorOf(p.adv_box), "check drawer")
    p.set_mode(False)
    ensure(not p.adv.isChecked() and p.adv_box.isHidden(), "product open")
    p.adv.setChecked(True)
    ensure(not p.adv_box.isHidden(), "product drawer did not open")
    p.inputs.setText("vhr_imagery, other_model")
    ensure(p.fields().target_inputs == ["vhr_imagery", "other_model"])
    ensure(df.INPUTS_HINT in p.inputs_hint.text())
    p.set_mode(False)
    ensure(not p.adv_box.isHidden(), "inputs hidden in plan mode")
    p.deleteLater()
    # Groups: closed by default, min units round trip, locked note
    g = GroupsPage(IFACE)
    ensure(g.adv_box.isHidden() and g.own_card.adv_box.isHidden(),
           "groups drawers open")
    ensure(g.min_units.value() == gr.min_units_default(), "min default")
    g.set_study(fresh_study("adv_groups.yaml", COMPLETE_STUDY))
    g.min_units.setValue(12)
    g.cards[0].tick.setChecked(True)
    g.save()
    ensure(gr.read_min_units(g.study_path)[0] == 12,
           f"min units not saved: {g.status.text()}")
    g.set_study(g.study_path)
    ensure(g.min_units.value() == 12, "min units not read back")
    ensure(g.own_card.assign.count() == len(gr.assign_values()))
    ensure(g.own_card.assign.currentData() == gr.assign_default())
    locked = fresh_study("adv_locked.yaml", COMPLETE_STUDY.replace(
        "strata:\n", "strata:\n  min_units: 50\n"))
    g.set_study(locked)
    ensure(not g.min_units.isEnabled() and not g.min_note.isHidden(),
           "locked control not shown as locked")
    ensure("50" in g.min_note.text(), "locked note missing the value")
    g.deleteLater()


def advanced_size_sample():
    from fairsample_qgis.core import budget_fields as bf
    from fairsample_qgis.core import export_fields as ef
    from fairsample_qgis.gui.pages.sample import SamplePage
    from fairsample_qgis.gui.pages.size import SizePage
    p = SizePage(IFACE)
    ensure(p.prec_box.isHidden() and not p.prec_adv.isChecked(), "size open")
    p.set_study(fresh_study("adv_size.yaml", COMPLETE_STUDY))
    ensure(p.hw_slider.value() == 10 and p.acc_slider.value() == 85, "defaults")
    ensure(p.fields().halfwidth is None, "untouched slider must not write")
    p.hw_slider.setValue(15)
    p.acc_slider.setValue(70)
    p.save()
    ensure("Size saved" in p.status.text(), p.status.text())
    f = bf.read_fields(p.study_path)
    ensure((f.halfwidth, f.accuracy) == (0.15, 0.7), "not read back")
    for m in p.methods.buttons():
        if m.property("method_val") == "neyman":
            m.setChecked(True)
    ensure(not p.neyman_note.isHidden(), "Neyman note not shown")
    p.deleteLater()
    s = SamplePage(IFACE)
    ensure(s.adv_box.isHidden() and not s.adv.isChecked(), "sample open")
    s.set_study(fresh_study("adv_exp.yaml", COMPLETE_STUDY))
    ensure(all(cb.isChecked() for cb in s.export_boxes.values()), "default")
    s.export_boxes["geojson"].setChecked(False)
    s.save_exports()
    ensure(ef.read_fields(s.study_path).exports == ["csv"],
           s.exports_status.text())
    for cb in s.export_boxes.values():
        cb.setChecked(False)
    s.save_exports()
    ensure(ef.read_fields(s.study_path).exports == [], "none not saved")
    s.set_study(s.study_path)
    ensure(not any(cb.isChecked() for cb in s.export_boxes.values()),
           "none not shown")
    s.deleteLater()


def check_one_save_button():
    from fairsample_qgis.gui.pages.product import ProductPage
    p = ProductPage(IFACE)
    p.set_study(fresh_study("one_btn.yaml", COMPLETE_STUDY))
    p.set_mode(True)
    ensure(p.save_btn.isHidden() and not p.map_page.save_btn.isHidden(),
           "check mode must show one Check and save")
    p.map_page.pred.setText("")
    m = p.map_page
    if m.extent.findData("sample") >= 0:
        m.extent.setCurrentIndex(m.extent.findData("sample"))
    m.save()
    ensure(m.extent.findData("sample") < 0
           or m.extent.currentData() == "sample",
           "Check and save reset the Advanced choice")
    ensure(m._pending_adv.read_extent == m.extent.currentData(),
           "the choice on screen is not what is saved")
    t = p.map_page.status.text()
    ensure("Product settings saved" in t and "Choose the dataset" in t, t)
    p.set_mode(False)
    ensure(not p.save_btn.isHidden(), "plan mode lost its button")
    p.deleteLater()


def map_classes_on_step_2():
    """Land cover and Damage: a Classes table on step 2; a raster map hides
    the confidence rows and the field, and needs a map value per class."""
    from fairsample_qgis.core import map_classes as mc
    from fairsample_qgis.gui.pages.map_reference import MapReferencePage
    m = MapReferencePage(IFACE)
    m.set_study(fresh_study("cls_inst.yaml", COMPLETE_STUDY))
    m.set_task("instance")
    ensure(m.classes_wrap.isHidden(), "classes shown for Buildings")
    m.set_task("semantic")
    ensure(not m.classes_wrap.isHidden(), "classes hidden for Land cover")
    tif = os.path.join(WORK, "cover.tif")
    open(tif, "w").close()
    m.pred.setText(tif)
    ensure(m.conf_field.isHidden() and m.conf_min_label.isHidden()
           and m.class_field.isHidden(), "raster: confidence/field shown")
    ensure(not m.class_table.isColumnHidden(1), "raster: no value column")
    m.set_classes([mc.MapClass("tree", 10), mc.MapClass("crop", 40)])
    m._add_row("", None)
    m.class_table.item(2, 0).setText("water")
    m.class_table.item(2, 1).setText("80")
    got = [(c.name, c.value) for c in m.classes()]
    ensure(got == [("tree", 10), ("crop", 40), ("water", 80)], str(got))
    m.class_table.setCurrentCell(2, 0)
    m.up_class_btn.click()                  # water above crop
    m.class_table.setCurrentCell(0, 0)
    m.up_class_btn.click()                  # the first row stays first
    got = [(c.name, c.value) for c in m.classes()]
    ensure(got == [("tree", 10), ("water", 80), ("crop", 40)], str(got))
    ensure(m.class_table.currentRow() == 0, "selection moved")
    m.class_table.setCurrentCell(1, 0)
    m.down_class_btn.click()
    got = [c.name for c in m.classes()]
    ensure(got == ["tree", "crop", "water"], str(got))
    ensure(m.class_table.currentRow() == 2, "selection follows the row")
    mr = m.inputs()
    ensure(mr.values_needed and mr.classes and mr.confidence_field == "",
           "inputs for a raster")
    m.class_table.selectRow(0)
    m._remove_rows()
    ensure(m.class_table.rowCount() == 2, "remove row")
    m.pred.setText(os.path.join(WORK, "adv_pred.gpkg"))
    ensure(not m.conf_field.isHidden(), "vector: confidence hidden")
    m.deleteLater()


def label_step_view():
    """The Label step shows the places as outlines with the frame off (the
    points and background below must show); the Background list adds
    OpenStreetMap at the bottom and switches to the person's own layer; class buttons wrap onto rows."""
    from qgis.core import QgsProject, QgsSingleSymbolRenderer
    from qgis.PyQt.QtCore import Qt
    from fairsample_qgis.bridge import design_layers, imagery
    from fairsample_qgis.core import results as results_core
    from fairsample_qgis.gui.pages.field_labels import CLASS_COLS
    from fairsample_qgis.gui.pages.labels import LabelPage
    proj = QgsProject.instance()
    for lid, lyr in list(proj.mapLayers().items()):
        if lyr.customProperty(imagery.PROP):
            proj.removeMapLayer(lid)
    frame, sample = design_layers.show(results_core.locate(OUT, "testburg"))
    pg = LabelPage(IFACE)
    pg.enter()
    root = proj.layerTreeRoot()
    ensure(not root.findLayer(frame.id()).isVisible(), "frame still on")
    ensure(isinstance(sample.renderer(), QgsSingleSymbolRenderer)
           and sample.renderer().symbol().symbolLayer(0).brushStyle()
           == Qt.BrushStyle.NoBrush, "sampled places still filled")
    # the Background list: None first, then OpenStreetMap
    ensure(pg.background.itemData(0) == imagery.NONE
           and pg.background.findData("osm") == 1, "Background list")
    pg._background_chosen(pg.background.findData("osm"))
    osm = imagery._layer_for("osm", proj)
    if osm is None:
        raise Skip("no XYZ provider in this QGIS")
    ensure(root.children()[-1].layerId() == osm.id(), "background not last")
    ensure(imagery.current() == "osm"
           and pg.background.currentData() == "osm", "OSM not chosen")
    ensure(not pg.imagery_credit.isHidden()
           and "OpenStreetMap contributors" in pg.imagery_credit.text(),
           "credit: " + pg.imagery_credit.text())
    ensure("OpenStreetMap contributors" in "".join(osm.metadata().rights()),
           "credit in metadata")
    # the person's own XYZ layer is listed; choosing it hides OpenStreetMap
    from qgis.core import QgsRasterLayer
    own = QgsRasterLayer("type=xyz&url=https://example.invalid/{z}/{x}/{y}.png"
                         "&zmin=0&zmax=19", "My imagery", "wms")
    proj.addMapLayer(own)
    pg.enter()
    i = pg.background.findData(own.id())
    ensure(i > 1, "own layer not listed")
    pg._background_chosen(i)
    ensure(root.findLayer(own.id()).isVisible()
           and not root.findLayer(osm.id()).isVisible(), "own layer not shown alone")
    ensure(pg.imagery_credit.isHidden(), "credit shown for a layer without one")
    pg._background_chosen(0)
    ensure(not root.findLayer(own.id()).isVisible()
           and not root.findLayer(osm.id()).isVisible(), "None left a background on")
    proj.removeMapLayer(own.id())
    proj.removeMapLayer(osm.id())
    design_layers.release(os.path.join(OUT, "testburg_design.gpkg"))
    ensure(CLASS_COLS == 4, "class rows")
    pg.deleteLater()


def advanced_check():
    from fairsample_qgis.core import audit_fields as af
    from fairsample_qgis.gui.pages.map_reference import MapReferencePage
    for n in ("adv_pred.gpkg", "adv_ref.gpkg"):
        open(os.path.join(WORK, n), "w").close()   # existence is validated
    base = COMPLETE_STUDY + (
        "audit: {predicted: adv_pred.gpkg, reference: adv_ref.gpkg%s}\n")
    from fairsample_qgis.gui.pages import map_reference as mrp
    ensure("*.tif" in mrp._MAP_FLT and "*.tif" not in mrp._FLT,
           "the map may be a raster, the reference not")
    m = MapReferencePage(IFACE)
    ensure(m.adv_box.isHidden() and not m.adv.isChecked(), "check open")
    m.set_study(fresh_study("adv_check.yaml", base % ""))
    m.adv.setChecked(True)
    ensure(not m.adv_box.isHidden(), "drawer did not open")
    # the labels file's columns live on step 6 now, never on step 2
    ensure(not hasattr(m, "cols_wrap"), "label columns still on step 2")
    # buildings: two reference choices; a saved file -> 'I have a file'
    m.set_task(af.TASK_INSTANCE)
    ensure(not m.ref_box.isHidden() and m.ref_note.isHidden(), "ref box")
    ensure(m.ref_file_rb.isChecked() and not m.ref_row.isHidden(),
           "saved reference not shown as a file")
    m.ref_here.setChecked(True)
    ensure(m.ref_row.isHidden() and m.inputs().label_here, "draw choice")
    m.ref_file_rb.setChecked(True)
    ensure(not m.inputs().label_here, "file choice")
    # damage / land cover: no reference row, only the step 6 note
    m.set_task("classification")
    ensure(m.ref_box.isHidden() and m.ref_label.isHidden()
           and not m.ref_note.isHidden() and m.inputs().label_here,
           "damage reference")
    m.set_task(af.TASK_INSTANCE)
    # buildings: overlap shown, 'all' never offered
    ensure(not m.iou_wrap.isHidden(), "instance")
    ensure(m.iou.currentData() == 0.5 and m.iou.count() == 3, "iou default")
    ensure([m.extent.itemData(i) for i in range(m.extent.count())]
           == ["aoi", "sample"], "extent choices")
    ensure("25" in m.iou_hint.text() and "75" in m.iou_hint.text(), "hint")
    m.iou.setCurrentIndex(m.iou.findData(0.25))
    m.extent.setCurrentIndex(m.extent.findData("sample"))
    r = m.save_advanced()
    ensure(r.ok and "saved" in r.message, r.message)
    f = af.read_fields(m.study_path)
    ensure((f.iou, f.read_extent) == (0.25, "sample"), "not read back")
    m.set_study(m.study_path)
    ensure(m.iou.currentData() == 0.25, "not shown after reopen")
    # damage: overlap hidden; step 2 keeps the saved label columns as they are
    dmg = fresh_study("adv_check_dmg.yaml", (base % (
        ", classes: [a, b], map_label_col: dmg_map, ref_label_col: dmg_ref")
    ).replace("task: instance", "task: classification"))
    m.set_study(dmg)
    ensure(m.iou_wrap.isHidden(), "damage")
    r = m.save_advanced()
    ensure(r.ok, r.message)
    f = af.read_fields(dmg)
    ensure((f.map_col, f.ref_col) == ("dmg_map", "dmg_ref"),
           "step 2 changed the label columns")
    # land cover: no overlap either
    sem = fresh_study("adv_check_sem.yaml", (base % ", classes: [a, b]").replace(
        "task: instance", "task: semantic"))
    m.set_study(sem)
    ensure(m.iou_wrap.isHidden(), "semantic")
    m.deleteLater()


def reference_coverage_question():
    """Step 2: 'Does your reference cover the whole area?' only for
    Buildings with a reference file; details only for zones / partial."""
    from fairsample_qgis.core import audit_fields as af
    from fairsample_qgis.core import reference_coverage as rc
    from fairsample_qgis.gui.pages.map_reference import MapReferencePage
    for n in ("cov_pred.gpkg", "cov_ref.gpkg", "cov_zones.gpkg"):
        open(os.path.join(WORK, n), "w").close()
    m = MapReferencePage(IFACE)
    m.set_study(fresh_study("cov.yaml", COMPLETE_STUDY + (
        "audit: {predicted: cov_pred.gpkg, reference: cov_ref.gpkg}\n")))
    m.set_task(af.TASK_INSTANCE)
    ensure(not m.cov_box.isHidden() and m.cov_full.isChecked()
           and m.cov_detail.isHidden(), "file: question with 'whole area'")
    ensure(m.inputs().coverage == rc.Coverage(), "whole area -> full")
    m.cov_partial.setChecked(True)
    ensure(not m.cov_detail.isHidden() and "No lights" in
           m.cov_hint.text(), "partial details")
    m.cov_zones.setChecked(True)
    ensure("wholly inside" in m.cov_hint.text(), "zones hint")
    m.ref_here.setChecked(True)
    ensure(m.cov_box.isHidden() and m.inputs().coverage is None,
           "drawn here: no question")
    m.ref_file_rb.setChecked(True)
    m.set_task("classification")
    ensure(m.cov_box.isHidden(), "damage: no question")
    # a saved partial coverage is shown again
    p = fresh_study("cov_saved.yaml", COMPLETE_STUDY + (
        "audit: {predicted: cov_pred.gpkg, reference: cov_ref.gpkg, "
        "reference_coverage: partial, coverage: cov_zones.gpkg, "
        "coverage_description: field team 2025}\n"))
    m.set_study(p)
    m.set_task(af.TASK_INSTANCE)
    c = m.inputs().coverage
    ensure(m.cov_partial.isChecked() and c.mode == rc.PARTIAL
           and c.description == "field team 2025"
           and os.path.basename(c.path) == "cov_zones.gpkg",
           f"saved coverage not shown: {c}")
    m.deleteLater()


COMPLETE_STUDY = """
aoi: {path: aoi.geojson}
design: {audit_target: SAM3 roofs, task: instance, purpose: validation}
strata:
  layers:
    ghs_smod: {backend: ghsl, class_table: l1}
budget: {n_total: 100, method: equal}
"""


def reserve_places_labels():
    """'Could not reach this place' (library PR-10): shown only with
    reserves; opens the group's next reserve and says so."""
    from fairsample_qgis.gui.pages.labels import LabelPage
    from fairsample_qgis.gui.pages.size import SizePage
    dmg = fresh_study("fl_res.yaml", COMPLETE_STUDY.replace(
        "task: instance", "task: classification") +
        "audit: {classes: [none, minor, major]}\n")
    pg = LabelPage(IFACE)
    pg.set_study(dmg)
    pg.set_sample(OUT, "testburg")
    f = pg.field_page
    s = f.session
    ensure(s is not None and f.away_btn.isHidden(), "no reserves: hidden")
    first = f.current()
    here = f.index
    # the session given reserves as read_reserves would (no file written)
    s.set_reserves({u: "g" for u in s.order}, {"g": ["999001"]})
    f._refresh()
    ensure(not f.away_btn.isHidden(), "with reserves: button hidden")
    f.away_btn.click()
    ensure(s.is_inaccessible(first) and s.order[-1] == "999001",
           "reserve not opened")
    ensure("Reserve place 1 of its group was added as place" in
           f.status.text(), f.status.text())
    ensure("Reserve places in use: 1" in f.counter.text(), f.counter.text())
    f.index = len(s.order) - 1
    f._refresh()
    ensure("(reserve 1 of group" in f.place.text(), f.place.text())
    f.index = here
    f._refresh()
    ensure("could not reach" in f.place.text(), f.place.text())
    # Size step: the share sits in a closed Advanced drawer
    sp = SizePage(IFACE)
    sp.set_study(dmg)
    ensure(sp.res_box.isHidden() and sp.reserve.value() == 0,
           "reserve drawer")
    ensure(sp.fields().reserve is None, "untouched share must not be written")
    sp.reserve.setValue(20)
    ensure(abs(sp.fields().reserve - 0.2) < 1e-9, "share not read")


def field_labels_page():
    from fairsample_qgis.core import field_labels as fl
    from fairsample_qgis.gui.pages.labels import LabelPage
    dmg = fresh_study("fl_dmg.yaml", COMPLETE_STUDY.replace(
        "task: instance", "task: classification") +
        "audit: {classes: [none, minor, major]}\n")
    pg = LabelPage(IFACE)
    pg.set_study(dmg)
    pg.set_sample(OUT, "testburg")
    f = pg.field_page
    ensure(f.session is not None, "no session: " + f.intro.text())
    ensure([b.text() for b in f.class_buttons] == ["none", "minor", "major"],
           "class buttons")
    ensure(pg.label_cols() == ("map_label", "ref_label"), "label_cols")
    # 'Labels made elsewhere': the two columns are here (Damage only)
    ensure(not pg.cols_wrap.isHidden()
           and pg.map_col.currentText() == "map_label", "drawer columns")
    pg.map_col.setEditText("dmg_map")
    pg.ref_col.setEditText("dmg_map")
    cols, why = pg._save_cols()
    ensure(cols is None and "different" in why, why)
    pg.ref_col.setEditText("dmg_ref")
    cols, why = pg._save_cols()
    ensure(cols == ("dmg_map", "dmg_ref") and not why, why)
    pg.map_col.setEditText("map_label")
    pg.ref_col.setEditText("ref_label")
    pg._save_cols()
    ensure(f.away_btn.isHidden(), "no reserves: 'Could not reach' shown")
    total = len(f.session.order)
    ensure(f.counter.text().startswith(
        "done 0, skipped 0, remaining %d of %d" % (total, total)),
        f.counter.text())
    ensure("no class yet" in f.place.text(), f.place.text())
    first = f.current()
    f.class_buttons[1].click()
    ensure(f.session.labels[first] == "minor", "label not stored")
    f.skip_btn.click()
    c = f.session.counts()
    ensure((c.done, c.skipped) == (1, 1), "counts %s" % (c,))
    ensure("skipped 1" in f.counter.text()
           and "Unfinished: place 2, 3" in f.counter.text(), f.counter.text())
    f.back_btn.click()
    f.back_btn.click()
    ensure(f.current() == first and f.class_buttons[1].isChecked(),
           "back did not show the label")
    f.unfinished_btn.click()
    ensure(f.index == 1 and "Can't tell" in f.place.text(),
           "Next unfinished did not go to the Can't tell place")
    f.unfinished_btn.click()
    ensure(f.index == 2 and "no class yet" in f.place.text(),
           "Next unfinished did not go to the next open place")
    # the sampled places layer is added when it is not in the project
    from qgis.core import QgsProject
    for lyr in QgsProject.instance().mapLayersByName(f.sample_layer_name):
        QgsProject.instance().removeMapLayer(lyr.id())
    lyr = f._sample_layer()
    ensure(lyr is not None and QgsProject.instance().layerTreeRoot()
           .findLayer(lyr.id()).isVisible(), "places layer not loaded")
    ensure(os.path.exists(fl.labelling_path(dmg)), "progress not saved")
    out = os.path.join(WORK, "fl_labels.csv")
    ensure("copy" in f.save_btn.text()
           and "run the audit" in f.map_box.title(),
           "Damage: Run check writes the labels file, saving is a copy")
    ensure(f.export_to(out), f.status.text())
    ensure(open(out, encoding="utf-8").readline().strip()
           == "unit_id,ref_label,status", "export header")
    # a new page picks the saved progress up again
    pg2 = LabelPage(IFACE)
    pg2.set_study(dmg)
    pg2.set_sample(OUT, "testburg")
    ensure(pg2.field_page.session.counts().done == 1, "progress not reloaded")
    # Buildings: no class buttons, plain reason
    pg3 = LabelPage(IFACE)
    pg3.set_study(fresh_study("fl_inst.yaml", COMPLETE_STUDY))
    pg3.set_sample(OUT, "testburg")
    ensure(pg3.field_page.session is None and not pg3.field_page.class_buttons
           and "outlines" in pg3.field_page.intro.text(), "buildings page")
    ensure(pg3.label_cols() is None, "label_cols for buildings")
    ensure(pg3.cols_wrap.isHidden(), "drawer columns for buildings")



def building_labels_page():
    from fairsample_qgis.core import digitise as dg
    from fairsample_qgis.gui.pages.labels import LabelPage
    st = fresh_study("bld.yaml")
    stale = os.path.join(WORK, "inputs", "labelling.json")   # Damage test's
    if os.path.exists(stale):
        os.remove(stale)
    pg = LabelPage(IFACE)
    pg.set_study(st)
    pg.set_sample(OUT, "testburg")
    b = pg.building_page
    ensure(b.session is not None, "no session: " + b.intro.text())
    ensure(not b.isHidden(), "buildings section hidden for Buildings")
    ensure(os.path.exists(dg.reference_path(st)), "outlines file not made")
    ensure(b.layer is not None and b.layer.isValid(), "scratch layer")
    from qgis.core import Qgis
    ensure(b.layer.geometryType() == Qgis.GeometryType.Polygon
           and [f.name() for f in b.layer.fields()] in ([], ["fid"]),
           "layer is not a polygon layer without fields")
    ensure(b.layer.crs().isValid(), "layer has no CRS")
    ensure(dg.reference_state(st) == "other", "reference_state")
    ensure(b.use_btn.isVisibleTo(pg), "use-my-outlines button missing")
    total = len(b.session.order)
    ensure(b.counter.text() == "drawn 0, no buildings 0, can't tell 0, "
           "not yet %d of %d" % (total, total), b.counter.text())
    first = b.current()
    b.none_btn.click()                      # empty file: zero outlines
    ensure(b.session.kind(first) == "none", "no buildings not stored")
    ensure(dg.reference_state(st) == "other", "reference was overwritten")
    b.done_btn.click()                      # nothing drawn: refused
    ensure("No outline" in b.status.text(), "done with no outlines allowed")
    ensure(b.session.kind(b.current()) == "unvisited", "refused place stored")
    b.skip_btn.click()
    ensure(b.session.counts().skipped == 1, "can't tell not counted")
    b.back_btn.click()
    b.back_btn.click()
    ensure(b.current() == first and "no buildings here" in b.place.text(),
           "back did not show the status")
    ensure("not yet" in b.counter.text() and "no buildings 1" in
           b.counter.text(), b.counter.text())
    ensure(os.path.exists(dg.field_labels.labelling_path(st)),
           "progress not saved")
    # completeness rule: the check is refused until all places are finished
    b.use_btn.click()
    ensure(dg.reference_state(st) == "this", "reference not written")
    ensure("not finished yet" in dg.check_ready(st), "no completeness refusal")
    # drawing in the layer: start/stop editing keeps the file in step
    from qgis.core import QgsFeature, QgsGeometry
    x0, y0, x1, y1 = b.session.tiles[b.current()]
    b.edit_btn.click()
    ensure(b.layer.isEditable(), "start drawing did not start editing")
    f = QgsFeature(b.layer.fields())
    f.setGeometry(QgsGeometry.fromWkt(
        "POLYGON((%f %f,%f %f,%f %f,%f %f,%f %f))" % (
            x0 + 20, y0 + 20, x0 + 60, y0 + 20, x0 + 60, y0 + 60,
            x0 + 20, y0 + 60, x0 + 20, y0 + 20)))
    ensure(b.layer.addFeature(f), "could not add outline")
    b.done_btn.click()                      # commits, counts, marks, moves on
    ensure(not b.layer.isEditable(), "still editing after done")
    here = first      # revisited: was 'no buildings', now has an outline
    ensure(b.session.kind(here) == "outlines", "place not marked done")
    ensure(b.session.tally().counts[here] == 1, "outline not saved")
    # the layer removed from the project (QGIS deletes it): Start drawing
    # opens the file again instead of failing on the dead layer
    from qgis.core import QgsProject
    QgsProject.instance().removeMapLayer(b.layer.id())
    app.processEvents()
    b.edit_btn.click()
    ensure(b.layer is not None and b.layer.isEditable(),
           "start drawing after the layer was removed")
    ensure(b.layer.featureCount() >= 1, "reopened layer lost the outline")
    b.edit_btn.click()
    ensure(not b.layer.isEditable(), "stop drawing after reopen")
    # 'Show my outlines on the map' brings a removed layer back, ticked on
    QgsProject.instance().removeMapLayer(b.layer.id())
    app.processEvents()
    b.show_btn.click()
    node = QgsProject.instance().layerTreeRoot().findLayer(b.layer.id())
    ensure(node is not None and node.isVisible(), "outlines layer not shown")
    ensure("1 drawn" in b.status.text(), "show status: " + b.status.text())
    # Damage study: the buildings section stays hidden
    dmg = fresh_study("bld_dmg.yaml", COMPLETE_STUDY.replace(
        "task: instance", "task: classification") +
        "audit: {classes: [none, minor, major]}\n")
    pg2 = LabelPage(IFACE)
    pg2.set_study(dmg)
    ensure(pg2.building_page.isHidden(), "buildings section shown for Damage")


def land_cover_labels_page():
    from fairsample_qgis.core import point_grid as pg
    from fairsample_qgis.gui.pages.labels import LabelPage
    text = open(STUDY, encoding="utf-8").read().replace(
        "task: instance", "task: semantic").replace(
        "audit:", "audit:\n  classes: [trees, crops, built]", 1)
    st = fresh_study("lc.yaml", text)
    for n in ("labelling.json", "land_cover_points.gpkg"):
        stale = os.path.join(WORK, "inputs", n)
        if os.path.exists(stale):
            os.remove(stale)
    pg_ = LabelPage(IFACE)
    pg_.set_study(st)
    pg_.set_sample(OUT, "testburg")
    lc = pg_.land_page
    ensure(lc.session is not None, "no session: " + lc.intro.text())
    ensure(not lc.isHidden(), "land cover section hidden for Land cover")
    ensure(lc.layer is not None and lc.layer.isValid(), "points layer")
    ensure(lc.layer.featureCount() == 25, "layer shows more than one place: "
           + str(lc.layer.featureCount()))
    ensure(len(lc.class_buttons) == 3, "class buttons")
    total = len(lc.session.order)
    ensure(lc.counter.text().startswith(
        "done 0, can't tell 0, remaining %d of %d" % (total, total)),
        lc.counter.text())
    ensure("Unfinished: place 1," in lc.counter.text(), lc.counter.text())
    first = lc.current()
    # 24 points by class buttons / number keys, then the check is refused
    for _ in range(24):
        lc.choose("trees")
    ensure(lc.session.kind(first) == "partial", "24 points are not complete")
    ensure(lc.current() == first and lc.point == 25, "did not stay on 25")
    ensure("not finished yet" in pg.check_ready(st), "no completeness refusal")
    lc.class_buttons[2].click()             # the 25th point: place is done
    ensure(lc.session.status(first) == "done", "place not finished")
    ensure(lc.current() != first, "did not move to the next open place")
    ensure(lc.session.shares_of(first)["built"] == "0.040000", "share")
    ensure("done 1," in lc.counter.text(), lc.counter.text())
    # the map's classes are not shown: the label expression reads only our fields
    ensure("map" not in lc.intro.text().lower().replace("map's own answer", ""),
           "intro mentions the map")
    # click a point (by number), then a class
    lc.select_point(7)
    lc.choose("crops")
    ensure(lc.session.place_points(lc.current())[7] == "crops", "point 7")
    # the points layer removed from the project (QGIS deletes it): a class
    # button opens the file again instead of failing on the dead layer
    from qgis.core import QgsProject
    QgsProject.instance().removeMapLayer(lc.layer.id())
    app.processEvents()
    lc.select_point(8)
    lc.choose("crops")
    ensure(lc.session.place_points(lc.current())[8] == "crops",
           "class after the layer was removed: " + lc.status.text())
    ensure(QgsProject.instance().mapLayer(lc.layer.id()) is not None,
           "points layer not back in the project")
    lc.skip_btn.click()
    ensure(lc.session.counts().skipped == 1, "can't tell not counted")
    lc.back_btn.click()
    ensure(lc.session.kind(lc.current()) == "cant_tell", "back status")
    here = lc.index
    lc.unfinished_btn.click()               # the next place not complete
    ensure(lc.index != here and lc.session.kind(lc.current()) != "complete"
           and lc.point == 1, "next unfinished")
    lc.go_to_place(here)
    out = os.path.join(WORK, "lc_labels.csv")
    ensure(lc.export_to(out), "export failed: " + lc.status.text())
    ensure(open(out, encoding="utf-8").readline().strip()
           == "unit_id,ref_trees,ref_crops,ref_built,status",
           "export header")
    # a new page reloads the saved progress
    pg2 = LabelPage(IFACE)
    pg2.set_study(st)
    pg2.set_sample(OUT, "testburg")
    ensure(pg2.land_page.session.status(first) == "done", "not reloaded")
    # Buildings study: the section stays hidden
    pg3 = LabelPage(IFACE)
    pg3.set_study(fresh_study("lc_inst.yaml"))
    ensure(pg3.land_page.isHidden(), "land cover section shown for Buildings")


def sample_page():
    from fairsample_qgis.gui.pages.sample import SamplePage
    p = SamplePage(IFACE)
    p.set_study(None)
    ensure(not p.refresh().ready, "no study should not be ready")
    p.set_study(fresh_study("incomplete.yaml", "design:\n  task: instance\n"))
    ensure(not p.refresh().ready, "incomplete study reported ready")
    ensure(not p.run_btn.isEnabled(), "Run enabled on incomplete study")
    p.set_study(fresh_study("complete.yaml", COMPLETE_STUDY))
    s_ok = p.refresh()
    ensure(s_ok.ready, f"complete study not ready: {s_ok.reason}")
    ensure(p.run_btn.isEnabled(), "Run disabled on complete study")
    p.deleteLater()


def results_page():
    from fairsample_qgis.gui.pages.results import ResultsPage
    p = ResultsPage(IFACE)
    ensure(p.show_folder(OUT, "testburg"), "show_folder failed: " + p.message.text())
    ensure(p.axis.count() > 0, "no axes")
    ensure(p.table.rowCount() > 0, "headline table empty")
    ensure(p.show_design_only(OUT, "testburg"), "design-only failed")
    ensure(p.table.rowCount() > 0, "design table empty")
    ensure("Run audit" not in p.design_note.text(),
           "plan mode design table names Run check")
    ensure(p.show_design_only(OUT, "testburg", check=True)
           and "Label step" in p.design_note.text(),
           "check mode design table does not point to the Label step")
    ensure(not p.show_folder(os.path.join(TMP, "nope")), "missing folder accepted")
    p.deleteLater()


PARTIAL_REPORT = {
    "reference_coverage": "partial", "task": "instance",
    "context": {"aoi_name": "Testburg"},
    "coverage": {"description": "drawn 2025", "n_frame_tiles": 40,
                 "n_covered_tiles": 10, "area_share": 0.25},
    "representation": {"stratum": {
        "table": [{"group": "low", "pop_share": 0.75, "observed": 0,
                   "obs_share": 0.0},
                  {"group": "high", "pop_share": 0.25, "observed": 10,
                   "obs_share": 1.0}],
        "summary": {"empty_strata": ["low"]}}},
    "descriptive": {"by_axis": {"stratum": [
        {"group": "high", "tiles": 10, "omission_FNR": 0.2,
         "commission_FDR": 0.1}]}},
    "gap_plan": {"n_sampled": 8, "n_reference_already_there": 3,
                 "n_to_label": 5, "to_label_unit_ids": [1, 2, 3, 4, 5],
                 "by_axis": {"stratum": [
                     {"group": "low", "sampled": 5,
                      "reference_already_there": 0, "to_label": 5}]}},
}


def results_page_partial():
    """A partial reference: three sections, no lights, no legend."""
    import json
    from fairsample_qgis.gui.pages.results import ResultsPage
    folder = os.path.join(TMP, "partial_out")
    shutil.copytree(OUT, folder)
    with open(os.path.join(folder, "testburg_report.json"), "w",
              encoding="utf-8") as fh:
        json.dump(PARTIAL_REPORT, fh)
    p = ResultsPage(IFACE)
    ensure(p.show_folder(folder, "testburg"), p.message.text())
    ensure(not p.partial_box.isHidden(), "partial box hidden")
    for w in (p.table, p.headline, p.legend_btn, p.legend, p.words):
        ensure(w.isHidden(), "a lights widget is shown")
    ensure(p.p_banner.text().startswith("Not an audit."), "banner")
    ensure(p.p_where.rowCount() == 2 and p.p_shows.rowCount() == 1
           and p.p_gaps.rowCount() == 1, "tables")
    ensure(p.p_shows.item(0, 2).text() == "20 %"
           and p.p_shows.item(0, 3).text() == "10 %", "omission/commission")
    ensure("5 of the 8" in p.p_gap_words.text(), "gap words")
    ensure(not p.to_label_btn.isHidden() and p.fill_btn.isHidden(),
           "fill button without a partial study")
    got = []
    p.fill_available = lambda: True
    p.on_fill_gaps = got.append
    p.show_folder(folder, "testburg")
    ensure(not p.fill_btn.isHidden(), "fill button hidden")
    p.fill_btn.click()
    ensure(got == [["1", "2", "3", "4", "5"]], f"fill ids {got}")
    from qgis.core import QgsProject
    p.to_label_btn.click()
    lays = QgsProject.instance().mapLayersByName("Places to label")
    ensure(len(lays) == 1 and lays[0].subsetString()
           == '"unit_id" IN (1,2,3,4,5)', "places to label layer")
    from fairsample_qgis.bridge import design_layers
    design_layers.release(os.path.join(folder, "testburg_design.gpkg"))
    # a normal report again: lights back, partial gone
    ensure(p.show_folder(OUT, "testburg"), "normal")
    ensure(p.partial_box.isHidden() and not p.table.isHidden(), "back")
    p.deleteLater()


def notes_dialog():
    from fairsample_qgis.core import notes
    from fairsample_qgis.gui.dialogs.notes_dialog import NotesDialog
    res = results_core.locate(OUT, None)
    d = NotesDialog(res)
    ensure(d.key.count() > 0, "no groups to note")
    d.text.setPlainText("smoke note")
    ensure(d.save_note(), "save group note: " + d.message.text())
    ensure(d.listing.count() == 1, "note not listed")
    places = notes.places(res)
    if places:
        d.kind.setCurrentIndex(1)
        d.key.setEditText(str(places[0]))
        d.text.setPlainText("place note")
        ensure(d.save_note(), "save place note: " + d.message.text())
    d.kind.setCurrentIndex(0)
    ensure(d.remove_note(), "remove note")
    d.deleteLater()


def map_download_button():
    from fairsample_qgis.bridge import map_download_task as mdt
    from fairsample_qgis.core import map_download as md
    from fairsample_qgis.gui.dialogs import map_download_dialog as mdd
    from fairsample_qgis.gui.pages.product import ProductPage
    if not md.products_for("instance"):
        raise Skip("library in QGIS has no map download")
    p = ProductPage(IFACE)
    p.set_study(fresh_study("map_download.yaml"))
    for b in p.cards.buttons():
        b.setChecked(True)
        want = bool(md.products_for(b.property("task")))
        ensure(p.map_page.download_btn.isHidden() != want,
               f"download button for {b.property('task')}")
    p._set_task("instance")
    ensure(not p.map_page.download_btn.isHidden(), "hidden for buildings")
    # the dialog: size and warnings first, Download only after the plan
    old = mdt.start_plan
    mdt.start_plan = lambda *a, **kw: None   # no network in the smoke test
    try:
        d = mdd.MapDownloadDialog(p.study_path, md.products_for("instance"))
    finally:
        mdt.start_plan = old
    ensure(not d.go.isEnabled(), "Download before the size is known")
    d._planned(md.PlanResult(ok=True, product=d._pid(), release="r1",
                             n_tiles=2, size="117 MB",
                             warnings=["This download is large"]))
    ensure(d.go.isEnabled() and "117 MB" in d.info.text()
           and "large" in d.warn.text(), "plan not shown")
    d.reject()
    d.deleteLater()
    p.deleteLater()


def tasks_reuse_threads():
    """pyproj in QgsTasks on reused pool threads (crashed QGIS before
    bridge/fresh_thread): several tasks in a row each make a CRS."""
    import time
    from qgis.core import QgsApplication, QgsTask
    from fairsample_qgis.bridge import fresh_thread

    def crs():
        import pyproj
        return pyproj.CRS.from_epsg(3035).name

    class T(QgsTask):
        def __init__(self):
            super().__init__("smoke: pyproj in a task")
            self.name = None

        def run(self):
            self.name = fresh_thread.call(crs)
            return True

    for i in range(4):
        t = T()
        QgsApplication.taskManager().addTask(t)
        t0 = time.time()
        while t.status() not in (QgsTask.TaskStatus.Complete,
                                 QgsTask.TaskStatus.Terminated):
            app.processEvents()
            time.sleep(0.02)
            ensure(time.time() - t0 < 60, "task did not finish")
        ensure(t.name and "LAEA" in t.name, f"task {i}: {t.name}")


def health_dialog():
    from fairsample_qgis.gui.dialogs.health_dialog import HealthDialog
    d = HealthDialog(DEPS)
    ensure(d.reinstall_btn is not None and d.file_btn is not None)
    d.report_text()  # buttons deliberately not clicked (pip / network)
    d.deleteLater()


def health_dialog_official():
    """Official build: install modules absent (import blocked) -> no install buttons."""
    blocked = ["fairsample_qgis.core.deps_install",
               "fairsample_qgis.gui.dialogs.deps_dialog",
               "fairsample_qgis.gui.dialogs.health_install",
               "fairsample_qgis.gui.dialogs.health_dialog"]
    saved = {k: sys.modules.get(k, "absent") for k in blocked}
    try:
        for k in blocked:
            sys.modules[k] = None  # import raises ImportError, as if the file were gone
        del sys.modules["fairsample_qgis.gui.dialogs.health_dialog"]
        from qgis.PyQt.QtWidgets import QPushButton
        from fairsample_qgis.core import deps, health
        from fairsample_qgis.gui.dialogs.health_dialog import HealthDialog
        ensure(not deps.install_available(), "install_available() should be False")
        d = HealthDialog(DEPS)
        ensure(d.reinstall_btn is None and d.file_btn is None, "install buttons present")
        labels = [b.text() for b in d.findChildren(QPushButton)]
        ensure(not any("nstall" in t for t in labels), "button labels: %s" % labels)
        d.show_lines([health.Line("Package rasterio", health.FAIL, "not installed",
                                  health.REINSTALL)])
        ensure(not d.howto.isHidden() and "offline pack" in d.howto.text(),
               "instructions not shown")
        ensure(health.HOWTO in d.summary.text(), d.summary.text())
        d.deleteLater()
    finally:
        sys.modules.pop("fairsample_qgis.gui.dialogs.health_dialog", None)
        for k, v in saved.items():
            if v == "absent":
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v


def reserve_layer_on_the_map():
    """A design with reserve places (library PR-10): the layer 'Reserve
    places' sits between the sampled places and the frame, dashed and
    labelled R1, R2...; the labelling view keeps it."""
    from osgeo import ogr
    from qgis.core import QgsProject
    from fairsample_qgis.bridge import design_layers
    from fairsample_qgis.core import design_map, results
    # the fixture's design plus a 'reserve_tiles' layer as the library
    # writes it (a copy of a few tiles with 'reserve_rank'), made with OGR
    work = os.path.join(TMP, "reserve_layer")
    shutil.copytree(os.path.join(FIXTURES, "out"), work)
    ds = ogr.Open(os.path.join(work, "testburg_design.gpkg"), 1)
    src = ds.GetLayerByName("sample_tiles")
    lyr = ds.CopyLayer(src, "reserve_tiles")
    lyr.CreateField(ogr.FieldDefn("reserve_rank", ogr.OFTInteger))
    for i, feat in enumerate(list(lyr)):
        if i >= 3:
            lyr.DeleteFeature(feat.GetFID())
            continue
        feat.SetField("reserve_rank", i + 1)
        lyr.SetFeature(feat)
    ds = None
    res = results.locate(work, "testburg")
    proj = QgsProject.instance()
    design_layers.show(res, proj)
    dm = design_map.design_map(res)
    group = proj.layerTreeRoot().findGroup(dm.group)
    names = [proj.mapLayer(i).name() for i in group.findLayerIds()]
    ensure(names == ["Sampled places", design_map.RESERVE_TITLE,
                     "All places (by group)"], names)
    lyr = proj.mapLayersByName(design_map.RESERVE_TITLE)[0]
    ensure(lyr.labelsEnabled() and lyr.featureCount() > 0, "reserve labels")
    design_layers.label_view(proj)
    ensure(proj.layerTreeRoot().findLayer(lyr.id()).isVisible(),
           "label view hid the reserves")
    proj.removeMapLayers(group.findLayerIds())
    proj.layerTreeRoot().removeChildNode(group)


def real_design_task():
    """Start the real DesignTask on the local fixture and wait for it."""
    missing = [m for m in ("fairsample", "rasterio", "geopandas")
               if importlib.util.find_spec(m) is None]
    if missing:
        raise Skip("needs check 0 (install deps into QGIS): missing "
                   + ", ".join(missing))
    from fairsample_qgis.bridge import run_task
    work = os.path.join(TMP, "design_task")
    shutil.copytree(FIXTURES, work)
    shutil.rmtree(os.path.join(work, "out"), ignore_errors=True)
    study = os.path.join(work, "study.yaml")
    shown = []
    d = dock_mod.FairSampleDock(IFACE, DEPS)
    d._enter_study(MODE_PLAN, study, "study")
    d.show_design = lambda folder, name=None: shown.append((folder, name))
    task = run_task.start_design(d, study)
    import time
    end = time.time() + 120
    while not shown and time.time() < end:
        app.processEvents()
        time.sleep(0.05)
    ensure(task.result is not None and task.result.ok,
           "design task failed: " + (task.result.message if task.result
                                     else "no result"))
    ensure(shown, "dock.show_design was not reached (timeout)")
    ensure(os.path.isfile(os.path.join(work, "out", "testburg_design.gpkg")),
           "design gpkg not written")
    # again with the sampled places on the map: QGIS holds the GeoPackage
    # open, and Windows refuses to replace it unless the run lets go first
    from fairsample_qgis.bridge import design_layers
    from fairsample_qgis.core import results as results_core
    design_layers.show(results_core.locate(os.path.join(work, "out"),
                                           "testburg"))
    shown.clear()
    task = run_task.start_design(d, study)
    end = time.time() + 120
    while not shown and time.time() < end:
        app.processEvents()
        time.sleep(0.05)
    ensure(task.result is not None and task.result.ok,
           "second run with the layers on the map failed: "
           + (task.result.message if task.result else "no result"))
    d.deleteLater()


def start_page():
    from fairsample_qgis.gui.pages.start import StartPage
    p = StartPage()
    got = []
    p.newStudy.connect(got.append)
    p.new_buttons[MODE_PLAN].click()
    p.new_buttons[MODE_CHECK].click()
    ensure(got == [MODE_PLAN, MODE_CHECK], f"New buttons emit {got}")
    p.set_recent([{"path": "C:/a/x.yaml", "mode": MODE_PLAN, "name": "X"},
                  {"path": "C:/a/y.yaml", "mode": MODE_CHECK, "name": "Y"}])
    ensure("<a href='1'>Y</a>" in p.recent.text(), p.recent.text())
    ensure(p.mode_of("C:/a/x.yaml") == MODE_PLAN and p.mode_of("C:/b.yaml") is None,
           "mode_of")
    # each row offers both modes; the last one used is bold
    ensure("<b><a href='0:plan'>" in p.recent.text()
           and "<a href='0:check'>" in p.recent.text(), p.recent.text())
    opened = []
    p.openRecent.connect(lambda path, mode: opened.append(mode))
    p._recent_clicked("0")
    p._recent_clicked("0:check")
    p._recent_clicked("1:plan")
    ensure(opened == [MODE_PLAN, MODE_CHECK, MODE_PLAN], f"Recent opened {opened}")
    p.deleteLater()


def main():
    check("dock: start screen", dock_start_screen)
    check("dock: plan mode, every step", lambda: dock_walk(MODE_PLAN))
    check("dock: check mode, every step", lambda: dock_walk(MODE_CHECK))
    check("dock: design run loads the Label step",
          dock_design_run_loads_label)
    check("dock: check mode locks the sample settings",
          dock_check_mode_locks_sample_settings)
    check("dock: show_results opens Results", dock_show_results)
    check("run: lets go of the design file", run_lets_go_of_the_design_file)
    check_discovered()
    check("real DesignTask on the local fixture", real_design_task)
    check("map: reserve places layer", reserve_layer_on_the_map)
    check("start page: mode", start_page)
    check("product page: sizes select/read back", product_sizes)
    check("size page: own number, minutes", size_page)
    check("area page: add/remove keep-area row", area_page)
    check("groups page: cards", groups_page)
    check("advanced drawers: product and groups", advanced_drawers)
    check("advanced drawers: size and sample", advanced_size_sample)
    check("advanced drawer: check mode", advanced_check)
    check("step 2: does the reference cover the whole area",
          reference_coverage_question)
    check("step 2: the map's classes", map_classes_on_step_2)
    check("label step: outlines and imagery", label_step_view)
    check("check mode: one Check and save for step 2", check_one_save_button)
    check("label page: place-by-place labelling", field_labels_page)
    check("label page: could not reach, reserve places",
          reserve_places_labels)
    check("label page: buildings by digitising", building_labels_page)
    check("label page: land cover point grid", land_cover_labels_page)
    check("sample page: incomplete vs complete", sample_page)
    check("results page: headline and design-only", results_page)
    check("results page: partial reference, no lights",
          results_page_partial)
    check("notes dialog: save/remove", notes_dialog)
    check("map download: button and plan dialog", map_download_button)
    check("tasks: pyproj on reused pool threads", tasks_reuse_threads)
    check("health dialog: construct, report text", health_dialog)
    check("health dialog: official build has no install buttons", health_dialog_official)
    app.processEvents()
    n = {s: sum(1 for r in RESULTS if r[0] == s)
         for s in ("PASS", "FAIL", "SKIP", "XFAIL")}
    out(f"SKIPPED {n['SKIP']}, XFAIL {n['XFAIL']}")
    out(f"SMOKE: {n['PASS']} passed, {n['FAIL']} failed")


try:
    main()
except Exception:  # noqa: BLE001
    out(traceback.format_exc())
    out("SMOKE: 0 passed, 1 failed")
finally:
    _log.close()
    shutil.rmtree(TMP, ignore_errors=True)
    os._exit(0)  # skip the QGIS teardown crash
