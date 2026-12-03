# SPDX-License-Identifier: GPL-2.0-or-later
"""Small shared widget helpers."""
from qgis.PyQt.QtCore import Qt


def make_drawer(button):
    """Make a checkable QToolButton look like a drawer toggle: an arrow
    (right when closed, down when open) and a hand cursor."""
    def arrow(on):
        button.setArrowType(Qt.ArrowType.DownArrow if on
                            else Qt.ArrowType.RightArrow)
    button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    arrow(button.isChecked())
    button.toggled.connect(arrow)
