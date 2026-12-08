# SPDX-License-Identifier: GPL-2.0-or-later
"""The dock's header: the study bar (name, mode chip, settings cog) and the
step bar (numbered circles joined by a line, with the current step's name
below). Colours come from the QGIS palette, so light and dark themes both
work; no traffic-light colours (they mean results elsewhere)."""
from qgis.PyQt.QtCore import QPointF, QRectF, Qt, pyqtSignal
from qgis.PyQt.QtGui import QPainter, QPainterPath, QPalette, QPen
from qgis.PyQt.QtWidgets import (QFrame, QHBoxLayout, QLabel, QMenu, QSizePolicy,
                                 QToolButton, QVBoxLayout, QWidget)

from .i18n import tr

STEP_CSS = """
QToolButton#fsStep {
    border: 2px solid palette(mid);
    border-radius: 14px;
    min-width: 24px; max-width: 24px;
    min-height: 24px; max-height: 24px;
    padding: 0px;
    background: palette(base);
    color: palette(text);
    font-weight: 600;
}
QToolButton#fsStep:hover { border-color: palette(highlight); }
QToolButton#fsStep[done="true"] {
    border-color: palette(highlight);
}
QToolButton#fsStep:checked {
    background: palette(highlight);
    border-color: palette(highlight);
    color: palette(highlighted-text);
}
QToolButton#fsStep:disabled {
    border-style: dashed;
    color: palette(mid);
    background: transparent;
}
QFrame#fsLink {
    background: palette(mid);
    border: none;
    min-height: 2px; max-height: 2px;
}
"""

CHIP_CSS = """
QToolButton#fsChip {
    border: 1px solid palette(highlight);
    border-radius: 9px;
    padding: 1px 8px;
    color: palette(highlight);
    font-weight: 600;
}
QToolButton#fsChip::menu-indicator { subcontrol-position: right center; }
"""


def _muted(widget):
    """A muted text colour from the palette (works in dark themes)."""
    return widget.palette().color(QPalette.ColorRole.PlaceholderText).name()


class StudyBar(QWidget):
    """'STUDY' caption, the study name, a 'Studies' button back to the start
    screen, a mode chip (a menu to switch the study to the other mode) and
    the settings cog."""
    settingsClicked = pyqtSignal()
    homeClicked = pyqtSignal()
    switchModeClicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(2, 2, 2, 2)
        texts = QVBoxLayout()
        texts.setSpacing(0)
        self.caption = QLabel(tr("STUDY"))
        self.caption.setStyleSheet(
            f"color: {_muted(self)}; font-size: 8pt; letter-spacing: 1px;")
        self.name = QLabel(tr("No study open"))
        f = self.name.font()
        f.setPointSizeF(f.pointSizeF() * 1.3)
        f.setBold(True)
        self.name.setFont(f)
        self.name.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse)
        self.name.setSizePolicy(QSizePolicy.Policy.Ignored,
                                QSizePolicy.Policy.Preferred)
        texts.addWidget(self.caption)
        texts.addWidget(self.name)
        lay.addLayout(texts, 1)
        self.home = QToolButton()
        self.home.setText(tr("Studies"))
        self.home.setArrowType(Qt.ArrowType.LeftArrow)
        self.home.setToolButtonStyle(
            Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.home.setAutoRaise(True)
        self.home.setCursor(Qt.CursorShape.PointingHandCursor)
        self.home.setToolTip(tr("Back to the start screen: open or create "
                                "another study"))
        self.home.clicked.connect(self.homeClicked)
        self.home.setVisible(False)
        lay.addWidget(self.home, 0, Qt.AlignmentFlag.AlignVCenter)
        self.chip = QToolButton()
        self.chip.setObjectName("fsChip")
        self.chip.setStyleSheet(CHIP_CSS)
        self.chip.setCursor(Qt.CursorShape.PointingHandCursor)
        self.chip.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        menu = QMenu(self.chip)
        self.switch_action = menu.addAction("")
        self.switch_action.triggered.connect(self.switchModeClicked)
        self.chip.setMenu(menu)
        self.chip.setVisible(False)
        lay.addWidget(self.chip, 0, Qt.AlignmentFlag.AlignVCenter)
        self.save_state = QLabel("")
        lay.addWidget(self.save_state)
        self.cog = QToolButton()
        self.cog.setText("⚙")
        self.cog.setAutoRaise(True)
        cf = self.cog.font()
        cf.setPointSizeF(cf.pointSizeF() * 1.4)
        self.cog.setFont(cf)
        self.cog.setToolTip(tr("Settings: check installation"))
        self.cog.clicked.connect(self.settingsClicked)
        lay.addWidget(self.cog, 0, Qt.AlignmentFlag.AlignVCenter)

    def set_study(self, name, mode_text, mode_tip, switch_text=""):
        """``name`` None = no study open. ``switch_text`` names the chip's
        menu entry that reopens the study in the other mode."""
        if name is None:
            self.caption.setVisible(False)
            self.name.setText(tr("No study open"))
            self.name.setToolTip("")
            self.chip.setVisible(False)
            self.home.setVisible(False)
            return
        self.caption.setVisible(True)
        self.name.setText(name)
        self.name.setToolTip(name)
        self.chip.setText(mode_text)
        self.chip.setToolTip(mode_tip)
        self.switch_action.setText(switch_text)
        self.chip.setVisible(True)
        self.home.setVisible(True)


class StepButton(QToolButton):
    """A step circle; a finished step keeps its number and gets a small
    tick badge on the top-right of the ring (drawn, not a font glyph)."""
    BADGE = 12

    def paintEvent(self, event):
        super().paintEvent(event)
        if not self.property("done"):
            return
        d = self.BADGE
        r = QRectF(self.width() - d - 0.5, 0.5, d, d)
        pal = self.palette()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QPen(pal.color(QPalette.ColorRole.Window), 1.5))
        p.setBrush(pal.color(QPalette.ColorRole.Highlight))
        p.drawEllipse(r)
        tick = QPainterPath(QPointF(r.left() + 0.27 * d, r.top() + 0.52 * d))
        tick.lineTo(QPointF(r.left() + 0.44 * d, r.top() + 0.70 * d))
        tick.lineTo(QPointF(r.left() + 0.75 * d, r.top() + 0.33 * d))
        pen = QPen(pal.color(QPalette.ColorRole.HighlightedText), 1.6)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPath(tick)
        p.end()


class Stepper(QWidget):
    """Numbered circles joined by a line; the current step's name and
    'Step n of N' below. Any unlocked step is clickable; ``buttons`` (one
    QToolButton per step) is what the dock checks for hidden/locked."""

    def __init__(self, steps, locked_until_sample, on_select, parent=None):
        super().__init__(parent)
        self.steps = list(steps)
        self.locked = set(locked_until_sample)
        self.setStyleSheet(STEP_CSS)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(4, 4, 4, 0)
        outer.setSpacing(6)
        row = QHBoxLayout()
        row.setSpacing(0)
        self.buttons, self.links = [], []
        for i, name in enumerate(self.steps):
            if i:
                link = QFrame()
                link.setObjectName("fsLink")
                link.setSizePolicy(QSizePolicy.Policy.Expanding,
                                   QSizePolicy.Policy.Fixed)
                row.addWidget(link, 1, Qt.AlignmentFlag.AlignVCenter)
                self.links.append(link)
            b = StepButton()
            b.setObjectName("fsStep")
            b.setText(str(i + 1))
            b.setCheckable(True)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setToolTip(tr(name))
            b.clicked.connect(lambda _=False, i=i: on_select(i))
            row.addWidget(b)
            self.buttons.append(b)
        outer.addLayout(row)
        self.title = QLabel("")
        self.title.setTextFormat(Qt.TextFormat.RichText)
        outer.addWidget(self.title)
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        outer.addWidget(line)
        self.current = 0
        self.done = set()
        self.set_sample_ready(False)
        self.set_current(0)

    def set_current(self, index):
        self.current = index
        for i, b in enumerate(self.buttons):
            b.setChecked(i == index)
        self.set_done(self.done)
        shown = [i for i, b in enumerate(self.buttons) if not b.isHidden()]
        n = shown.index(index) + 1 if index in shown else index + 1
        size = self.title.font().pointSizeF() * 1.35
        self.title.setText(
            f"<span style='font-size:{size:.1f}pt; font-weight:600'>"
            f"{_esc(tr(self.steps[index]))}</span>"
            f"&nbsp;&nbsp;<span style='color:{_muted(self)}'>"
            + _esc(tr("Step {n} of {total}").format(n=n, total=len(shown)))
            + "</span>")

    def set_done(self, done):
        """Mark finished steps (a set of indices): highlight ring and a tick
        badge; the number stays. The current step gets no badge."""
        for i, b in enumerate(self.buttons):
            on = i in done and i != self.current
            if bool(b.property("done")) != on:
                b.setProperty("done", on)
                b.style().unpolish(b)
                b.style().polish(b)
                b.update()
        self.done = set(done)

    def set_sample_ready(self, ready):
        for name, b in zip(self.steps, self.buttons):
            if name in self.locked:
                b.setEnabled(ready)
                b.setToolTip(tr(name) if ready else
                             tr("{step}: create a sample first.").format(
                                 step=tr(name)))

    def set_step_visible(self, index, visible):
        """Hide a step in a mode (or state) that has none. A line is shown
        only between two shown steps, so hiding the first step leaves no
        loose line; the "Step n of m" title counts shown steps only."""
        self.buttons[index].setVisible(visible)
        seen = False
        for i, b in enumerate(self.buttons):
            if i and i - 1 < len(self.links):
                self.links[i - 1].setVisible(seen and not b.isHidden())
            seen = seen or not b.isHidden()
        # the shown steps are numbered 1..m, as in "Step n of m"
        n = 0
        for b in self.buttons:
            if not b.isHidden():
                n += 1
                b.setText(str(n))
        self.set_current(self.current)


def _esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))
