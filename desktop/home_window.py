"""
The screen shown after a successful login — for now, just a welcome and a
Log out button. In later phases this becomes the real work area (upload
senders + lists, compose, send).
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget


class HomeWindow(QWidget):
    """Placeholder home screen for a logged-in team member."""

    logged_out = Signal()

    def __init__(self, user):
        super().__init__()
        # Paint the stylesheet background across the whole surface.
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        name = user.get("name", "there")
        role = user.get("role", "member")

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(10)

        hello = QLabel(f"Welcome, {name}")
        hello.setObjectName("hello")
        hello.setAlignment(Qt.AlignmentFlag.AlignCenter)

        who = QLabel(f"Signed in as {role}")
        who.setObjectName("who")
        who.setAlignment(Qt.AlignmentFlag.AlignCenter)

        soon = QLabel("Your campaign tools will appear here.")
        soon.setObjectName("soon")
        soon.setAlignment(Qt.AlignmentFlag.AlignCenter)

        logout = QPushButton("Log out")
        logout.setObjectName("logout")
        logout.setCursor(Qt.CursorShape.PointingHandCursor)
        logout.clicked.connect(self.logged_out.emit)

        layout.addWidget(hello)
        layout.addWidget(who)
        layout.addSpacing(6)
        layout.addWidget(soon)
        layout.addSpacing(14)
        layout.addWidget(logout, alignment=Qt.AlignmentFlag.AlignCenter)

        self.setStyleSheet(_STYLE)


_STYLE = """
    QWidget { background: #0f172a; color: #e2e8f0;
              font-family: -apple-system, "Segoe UI", Roboto, sans-serif; }
    #hello { font-size: 24px; font-weight: 700; }
    #who { color: #818cf8; font-size: 14px; font-weight: 600; }
    #soon { color: #94a3b8; font-size: 13px; }
    #logout { background: #334155; color: #e2e8f0; border: 0; border-radius: 8px;
              padding: 10px 18px; font-size: 13px; font-weight: 600; }
"""
