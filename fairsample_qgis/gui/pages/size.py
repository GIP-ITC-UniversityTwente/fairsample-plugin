# SPDX-License-Identifier: GPL-2.0-or-later
"""Step 4: Size (plan mode). How many places can your team label, and how are
they shared between groups. Logic in ``core.budget_fields``; the table of
expected numbers is the library's budget (marked as an estimate). No fairness
score is shown and no non-probability option exists.
"""
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (QButtonGroup, QDoubleSpinBox, QHBoxLayout,
                                 QLabel, QPushButton, QRadioButton, QSlider,
                                 QSpinBox, QToolButton, QVBoxLayout, QWidget)

from ...core import budget_fields as bf
from ..i18n import tr
from ..widgets import make_drawer


class SizePage(QWidget):
    def __init__(self, iface=None, parent=None):
        super().__init__(parent)
        self.study_path = None
        self.on_saved = None
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel(tr("How many places can "
                             "your team label?")))
        self.auto_rb = QRadioButton(tr("Recommended (worked out from your "
                                    "settings)"))
        self.own_rb = QRadioButton(tr("Our own number"))
        self.n_choice = QButtonGroup(self)
        self.n_choice.addButton(self.auto_rb)
        self.n_choice.addButton(self.own_rb)
        self.auto_rb.setChecked(True)
        self.own_n = QSpinBox()
        self.own_n.setRange(1, 1000000)
        self.own_n.setValue(800)
        self.own_n.setEnabled(False)
        self.own_rb.toggled.connect(self.own_n.setEnabled)
        self.own_rb.toggled.connect(lambda *_: self._update_time())
        self.own_n.valueChanged.connect(lambda *_: self._update_time())
        lay.addWidget(self.auto_rb)
        orow = QHBoxLayout()
        orow.addWidget(self.own_rb)
        orow.addWidget(self.own_n)
        orow.addStretch(1)
        lay.addLayout(orow)

        mrow = QHBoxLayout()
        mrow.addWidget(QLabel(tr("Minutes per place (your estimate)")))
        self.minutes = QDoubleSpinBox()
        self.minutes.setRange(0.5, 600)
        self.minutes.setDecimals(1)
        self.minutes.setValue(3)
        self.minutes.valueChanged.connect(lambda *_: self._update_time())
        mrow.addWidget(self.minutes)
        mrow.addStretch(1)
        lay.addLayout(mrow)
        self.time_label = QLabel("")
        self.time_label.setWordWrap(True)
        lay.addWidget(self.time_label)

        lay.addWidget(
            QLabel(tr("How should places be shared between groups?")))
        self.methods = QButtonGroup(self)
        self.method_box = QWidget()
        vb = QVBoxLayout(self.method_box)
        vb.setContentsMargins(0, 0, 0, 0)
        self.adv_box = QWidget()
        ab = QVBoxLayout(self.adv_box)
        ab.setContentsMargins(0, 0, 0, 0)
        labels = dict(bf.METHOD_LABELS)
        try:
            allowed = bf.allowed_methods()
        except Exception:  # noqa: BLE001 - library missing: show the main two
            allowed = list(bf.MAIN_METHODS)
        for value in [m for m in labels if m in allowed]:
            rb = QRadioButton(tr(labels[value]))
            rb.setProperty("method_val", value)
            self.methods.addButton(rb)
            (vb if value in bf.MAIN_METHODS else ab).addWidget(rb)
        # A study that already weights some groups keeps that choice.
        self.priority_rb = QRadioButton(tr("Some groups get more (set in the "
                                        "settings file)"))
        self.priority_rb.setProperty("method_val", "priority")
        self.priority_rb.setVisible(False)
        self.methods.addButton(self.priority_rb)
        vb.addWidget(self.priority_rb)
        self._check_method("equal")
        lay.addWidget(self.method_box)
        self.adv = QToolButton()
        self.adv.setText(tr("Advanced: optimal allocation"))
        self.adv.setCheckable(True)
        self.adv.setAutoRaise(True)
        make_drawer(self.adv)
        self.adv_box.setVisible(False)
        self.adv.toggled.connect(self.adv_box.setVisible)
        lay.addWidget(self.adv)
        lay.addWidget(self.adv_box)

        self._build_precision(lay)
        self._build_reserve(lay)

        self.save_btn = QPushButton(tr("Check and save"))
        self.save_btn.clicked.connect(self.save)
        lay.addWidget(self.save_btn)
        self.table_btn = QPushButton(tr("Show expected numbers"))
        self.table_btn.setToolTip(tr("An estimate from the saved settings"))
        self.table_btn.clicked.connect(self.show_table)
        lay.addWidget(self.table_btn)
        self.status = QLabel("")
        self.status.setWordWrap(True)
        lay.addWidget(self.status)
        self.table = QLabel("")
        self.table.setWordWrap(True)
        lay.addWidget(self.table)
        lay.addStretch(1)
        self._update_time()

    def _slider(self, lo, hi, dflt_pct):
        sl = QSlider(Qt.Orientation.Horizontal)
        sl.setRange(lo, hi)
        sl.setValue(min(max(dflt_pct, lo), hi))
        return sl

    def _build_precision(self, lay):
        """Advanced drawer (closed): precision wanted and expected accuracy.
        Slider bounds are the plugin's own (TEMPORARY until library PR m)."""
        self._loading = False
        self._hw_touched = False
        self._acc_touched = False
        self.prec_adv = QToolButton()
        self.prec_adv.setText(tr("Advanced: precision and expected accuracy"))
        self.prec_adv.setCheckable(True)
        self.prec_adv.setAutoRaise(True)
        make_drawer(self.prec_adv)
        self.prec_box = QWidget()
        pb = QVBoxLayout(self.prec_box)
        pb.setContentsMargins(0, 0, 0, 0)
        hw_def = round(bf.halfwidth_default() * 100)
        acc_def = round(bf.accuracy_default() * 100)
        pb.addWidget(QLabel(tr("Precision wanted per group (plus or minus)")))
        hrow = QHBoxLayout()
        self.hw_slider = self._slider(bf.HALFWIDTH_MIN_PCT,
                                      bf.HALFWIDTH_MAX_PCT, hw_def)
        self.hw_value = QLabel("")
        hrow.addWidget(self.hw_slider, 1)
        hrow.addWidget(self.hw_value)
        pb.addLayout(hrow)
        self.hw_hint = QLabel(tr(bf.HALFWIDTH_HINT))
        self.hw_hint.setWordWrap(True)
        pb.addWidget(self.hw_hint)
        pb.addWidget(QLabel(tr("How accurate do you expect the dataset to be? "
                            "(a guess)")))
        arow = QHBoxLayout()
        self.acc_slider = self._slider(bf.ACCURACY_MIN_PCT,
                                       bf.ACCURACY_MAX_PCT, acc_def)
        self.acc_value = QLabel("")
        arow.addWidget(self.acc_slider, 1)
        arow.addWidget(self.acc_value)
        pb.addLayout(arow)
        self.acc_hint = QLabel(tr(bf.ACCURACY_HINT))
        self.acc_hint.setWordWrap(True)
        pb.addWidget(self.acc_hint)
        self.neyman_note = QLabel(tr(bf.NEYMAN_NOTE))
        self.neyman_note.setWordWrap(True)
        self.neyman_note.setVisible(False)
        pb.addWidget(self.neyman_note)
        self.hw_slider.valueChanged.connect(self._hw_changed)
        self.acc_slider.valueChanged.connect(self._acc_changed)
        self.methods.buttonToggled.connect(
            lambda *_: self._update_neyman_note())
        self._hw_changed(self.hw_slider.value())
        self._acc_changed(self.acc_slider.value())
        self.prec_box.setVisible(False)
        self.prec_adv.toggled.connect(self.prec_box.setVisible)
        lay.addWidget(self.prec_adv)
        lay.addWidget(self.prec_box)

    def _build_reserve(self, lay):
        """Advanced drawer (closed): reserve places, a share of each
        group's sample (``budget.reserve``, library PR-10)."""
        self.res_adv = QToolButton()
        self.res_adv.setText(tr("Advanced: reserve places"))
        self.res_adv.setCheckable(True)
        self.res_adv.setAutoRaise(True)
        make_drawer(self.res_adv)
        self.res_box = QWidget()
        rb = QVBoxLayout(self.res_box)
        rb.setContentsMargins(0, 0, 0, 0)
        row = QHBoxLayout()
        row.addWidget(QLabel(tr("Reserve places per group (share of its "
                                "sample)")))
        self.reserve = QSpinBox()
        self.reserve.setRange(0, bf.RESERVE_MAX_PCT)
        self.reserve.setSingleStep(bf.RESERVE_STEP_PCT)
        self.reserve.setSuffix(" %")
        row.addWidget(self.reserve)
        row.addStretch(1)
        rb.addLayout(row)
        note = QLabel(tr(bf.RESERVE_NOTE))
        note.setWordWrap(True)
        rb.addWidget(note)
        self._res_touched = False
        self.reserve.valueChanged.connect(self._res_changed)
        self.res_box.setVisible(False)
        self.res_adv.toggled.connect(self.res_box.setVisible)
        lay.addWidget(self.res_adv)
        lay.addWidget(self.res_box)

    def _res_changed(self, _v):
        if not self._loading:
            self._res_touched = True

    def _hw_changed(self, v):
        self.hw_value.setText(f"± {v} %")
        if not self._loading:
            self._hw_touched = True

    def _acc_changed(self, v):
        self.acc_value.setText(f"{v} %")
        if not self._loading:
            self._acc_touched = True

    def _update_neyman_note(self):
        self.neyman_note.setVisible(self._method() == "neyman")

    # -- study ---------------------------------------------------------
    def set_study(self, path):
        self.study_path = path
        self.status.setText("")
        self.table.setText("")
        if not path:
            return
        try:
            f = bf.read_fields(path)
        except OSError:
            return
        if f.n_total == bf.AUTO:
            self.auto_rb.setChecked(True)
        else:
            self.own_rb.setChecked(True)
            self.own_n.setValue(int(f.n_total))
        self._loading = True
        self.hw_slider.setValue(round(f.halfwidth * 100))
        self.acc_slider.setValue(round(f.accuracy * 100))
        self.reserve.setValue(round((f.reserve or 0) * 100))
        self._loading = False
        self._hw_touched = self._acc_touched = self._res_touched = False
        if f.reserve:
            self.res_adv.setChecked(True)
        self.priority_rb.setVisible(f.method == "priority")
        self._check_method(f.method)
        if f.method == "neyman":
            self.adv.setChecked(True)
        self._update_neyman_note()
        self._update_time()

    def _check_method(self, method):
        for b in self.methods.buttons():
            b.setChecked(b.property("method_val") == method)

    # -- values --------------------------------------------------------
    def _method(self):
        b = self.methods.checkedButton()
        return b.property("method_val") if b else "equal"

    def fields(self):
        n = self.own_n.value() if self.own_rb.isChecked() else bf.AUTO
        # A slider that was not moved leaves the file's value alone (it may
        # lie outside the slider range, or be the default).
        hw = self.hw_slider.value() / 100.0 if self._hw_touched else None
        acc = self.acc_slider.value() / 100.0 if self._acc_touched else None
        res = self.reserve.value() / 100.0 if self._res_touched else None
        return bf.BudgetFields(n_total=n, method=self._method(),
                               halfwidth=hw, accuracy=acc, reserve=res)

    def _update_time(self):
        if self.own_rb.isChecked():
            t = bf.hours_text(self.own_n.value(), self.minutes.value())
            self.time_label.setText(
                tr("Your own number: {n}").format(n=t) if t else "")
        else:
            self.time_label.setText(
                tr("Choose your own number to see the time it needs, or use "
                   "Show expected numbers below."))

    # -- actions -------------------------------------------------------
    def save(self):
        if not self.study_path:
            self._show(tr("Create or open a study first."), False)
            return
        res = bf.apply_fields(self.study_path, self.fields())
        self._show(res.message, res.ok)
        if res.ok and self.on_saved:
            self.on_saved(res)

    def show_table(self):
        if not self.study_path:
            self._show(tr("Create or open a study first."), False)
            return
        self.table.setText(tr("Working it out..."))
        from ...bridge import notes_task
        notes_task.start(self, "estimate", self.study_path, self._table_done)

    def _table_done(self, out):
        body = "<br>".join(_esc(x) for x in out.lines)
        self.table.setText(f"<b>{_esc(out.title)}</b><br>{body}")

    def _show(self, msg, ok):
        if ok:
            self.status.setText(f"<b>{_esc(tr(msg))}</b>")
        else:
            self.status.setText(f"<span style='color:#c62828'>{_esc(tr(msg))}"
                                "</span>")


def _esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))
