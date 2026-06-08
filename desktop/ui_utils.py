"""
Small UI helpers. The light design wants soft shadows on cards for depth, but
Qt stylesheets can't do box-shadow — so we apply a QGraphicsDropShadowEffect
to card-like frames in code.
"""

from PySide6.QtGui import QColor
from PySide6.QtWidgets import QFrame, QGraphicsDropShadowEffect

# Frames (by objectName) that should get a soft card shadow.
_CARD_NAMES = {
    "panel", "statCard", "setupCard", "previewPanel", "loginCard", "dropzone",
    "card", "envelope",
    "tileCyan", "tileBlue", "tilePurple", "tileOrange", "tilePink", "tileGreen",
}


def add_shadow(widget, blur=26, dy=7, alpha=30):
    """Apply one soft blue-tinted drop shadow to a widget."""
    effect = QGraphicsDropShadowEffect(widget)
    effect.setBlurRadius(blur)
    effect.setXOffset(0)
    effect.setYOffset(dy)
    effect.setColor(QColor(47, 107, 255, alpha))  # subtle royal-blue shadow
    widget.setGraphicsEffect(effect)


def shadow_cards(root):
    """Give every card-like frame under `root` a soft shadow."""
    for frame in root.findChildren(QFrame):
        if frame.objectName() in _CARD_NAMES:
            add_shadow(frame)
