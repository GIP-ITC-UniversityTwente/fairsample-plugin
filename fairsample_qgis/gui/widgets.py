# SPDX-License-Identifier: GPL-2.0-or-later
"""Small shared widget helpers."""
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QPalette

# Drawer toggles stay flat whether open or closed (a checked tool button is
# otherwise drawn pressed, with a frame, in some themes).
DRAWER_CSS = """
QToolButton { border: none; background: transparent; padding: 2px 0px; }
QToolButton:hover { color: palette(highlight); }
"""

# Radio buttons drawn the same in every theme: an empty ring when off, a
# ring with a dot in the theme's highlight colour when on. Some dark themes
# fill the off state, so it looked chosen too.
_RADIO_CSS = """
QRadioButton::indicator {{
    width: 10px; height: 10px; border-radius: 7px;
    border: 2px solid {ring}; background: transparent;
}}
QRadioButton::indicator:hover {{ border-color: {hi}; }}
QRadioButton::indicator:checked {{
    border-color: {hi};
    background: qradialgradient(cx: 0.5, cy: 0.5, radius: 0.5,
        fx: 0.5, fy: 0.5, stop: 0 {hi}, stop: 0.55 {hi},
        stop: 0.65 transparent, stop: 1 transparent);
}}
QRadioButton::indicator:disabled {{ border-color: {off}; }}
QRadioButton::indicator:checked:disabled {{
    background: qradialgradient(cx: 0.5, cy: 0.5, radius: 0.5,
        fx: 0.5, fy: 0.5, stop: 0 {off}, stop: 0.55 {off},
        stop: 0.65 transparent, stop: 1 transparent);
}}
"""


def radio_css(widget):
    """Radio button style in the colours of ``widget``'s palette."""
    pal = widget.palette()
    return _RADIO_CSS.format(
        ring=pal.color(QPalette.ColorRole.Text).name(),
        hi=pal.color(QPalette.ColorRole.Highlight).name(),
        off=pal.color(QPalette.ColorRole.Mid).name())


def make_drawer(button):
    """Make a checkable QToolButton look like a drawer toggle: an arrow
    (right when closed, down when open) and a hand cursor."""
    def arrow(on):
        button.setArrowType(Qt.ArrowType.DownArrow if on
                            else Qt.ArrowType.RightArrow)
    button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
    button.setStyleSheet(DRAWER_CSS)
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    arrow(button.isChecked())
    button.toggled.connect(arrow)
