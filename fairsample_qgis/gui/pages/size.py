# SPDX-License-Identifier: GPL-2.0-or-later
"""Step 4: Size (plan mode). How many places can your team check, and how are
they shared between groups. Logic in ``core.budget_fields``; the table of
expected numbers is the library's budget (marked as an estimate). No fairness
score is shown and no non-probability option exists (#12, #19).
"""
from qgis.PyQt.QtWidgets import (QButtonGroup, QDoubleSpinBox, QHBoxLayout,
                                 QLabel, QPushButton, QRadioButton, QSpinBox,
                                 QToolButton, QVBoxLayout, QWidget)

from ...core import budget_fields as bf


class SizePage(QWidget):
    def __init__(self, iface=None, parent=None):
        super().__init__(parent)
        self.study_path = None
        self.on_saved = None
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel("<b>Step 4: Size</b><br>How many places can "
                             "your team check?"))
        self.auto_rb = QRadioButton("Recommended (worked out from your "
                                    "settings)")
        self.own_rb = QRadioButton("Our own number")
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
        mrow.addWidget(QLabel("Minutes per place (your estimate)"))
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

        lay.addWidget(QLabel("How should places be shared between groups?"))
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
            rb = QRadioButton(labels[value])
            rb.setProperty("method_val", value)
            self.methods.addButton(rb)
            (vb if value in bf.MAIN_METHODS else ab).addWidget(rb)
        # A study that already weights some groups keeps that choice.
        self.priority_rb = QRadioButton("Some groups get more (set in the "
                                        "settings file)")
        self.priority_rb.setProperty("method_val", "priority")
        self.priority_rb.setVisible(False)
        self.methods.addButton(self.priority_rb)
        vb.addWidget(self.priority_rb)
        self._check_method("equal")
        lay.addWidget(self.method_box)
        self.adv = QToolButton()
        self.adv.setText("Advanced: optimal allocation")
        self.adv.setCheckable(True)
        self.adv.setAutoRaise(True)
        self.adv_box.setVisible(False)
        self.adv.toggled.connect(self.adv_box.setVisible)
        lay.addWidget(self.adv)
        lay.addWidget(self.adv_box)

        self.save_btn = QPushButton("Check and save")
        self.save_btn.clicked.connect(self.save)
        lay.addWidget(self.save_btn)
        self.table_btn = QPushButton("Show expected numbers")
        self.table_btn.setToolTip("An estimate from the saved settings")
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
        self.priority_rb.setVisible(f.method == "priority")
        self._check_method(f.method)
        if f.method == "neyman":
            self.adv.setChecked(True)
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
        return bf.BudgetFields(n_total=n, method=self._method())

    def _update_time(self):
        if self.own_rb.isChecked():
            t = bf.hours_text(self.own_n.value(), self.minutes.value())
            self.time_label.setText(f"Your own number: {t}" if t else "")
        else:
            self.time_label.setText(
                "Choose your own number to see the time it needs, or use "
                "Show expected numbers below.")

    # -- actions -------------------------------------------------------
    def save(self):
        if not self.study_path:
            self._show("Create or open a study first.", False)
            return
        res = bf.apply_fields(self.study_path, self.fields())
        self._show(res.message, res.ok)
        if res.ok and self.on_saved:
            self.on_saved(res)

    def show_table(self):
        if not self.study_path:
            self._show("Create or open a study first.", False)
            return
        self.table.setText("Working it out...")
        from ...bridge import notes_task
        notes_task.start(self, "estimate", self.study_path, self._table_done)

    def _table_done(self, out):
        body = "<br>".join(_esc(x) for x in out.lines)
        self.table.setText(f"<b>{_esc(out.title)}</b><br>{body}")

    def _show(self, msg, ok):
        if ok:
            self.status.setText(f"<b>{_esc(msg)}</b>")
        else:
            self.status.setText(f"<span style='color:#c62828'>{_esc(msg)}"
                                "</span>")


def _esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))
