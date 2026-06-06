"""
The TECMS desktop login screen.

Three boxes — email, password, today's access code — and a Log In button.
It calls the server's /api/login. On success it emits `logged_in` with the
login token and the user's details, which the main app uses to switch to the
home screen.

The actual network call runs on a background worker (LoginWorker) so the
window stays responsive while it waits for the server to answer.
"""

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtWidgets import (
    QFrame,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

import api_client


class LoginWorker(QThread):
    """Runs the login network call off the main thread."""

    done = Signal(bool, dict)  # (ok, data)

    def __init__(self, email, password, code):
        super().__init__()
        self._email = email
        self._password = password
        self._code = code

    def run(self):
        ok, data = api_client.login(self._email, self._password, self._code)
        self.done.emit(ok, data)


class LoginWindow(QWidget):
    """The login screen widget."""

    logged_in = Signal(str, dict)  # (token, user)

    def __init__(self):
        super().__init__()
        # Make this widget paint its stylesheet background across the whole
        # surface (a plain QWidget won't, by default).
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._worker = None
        self._build_ui()

    def _build_ui(self):
        # Outer layout centres a fixed-width "card" in the window.
        outer = QVBoxLayout(self)
        outer.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = QFrame()
        card.setObjectName("card")
        card.setFixedWidth(360)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(8)

        brand = QLabel("TECMS")
        brand.setObjectName("brand")
        brand.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel("Sign in")
        title.setObjectName("title")

        subtitle = QLabel("Email, password, and today's access code.")
        subtitle.setObjectName("subtitle")

        self.email = QLineEdit()
        self.email.setPlaceholderText("you@example.com")

        self.password = QLineEdit()
        self.password.setPlaceholderText("Your password")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)

        self.code = QLineEdit()
        self.code.setPlaceholderText("6-digit access code")
        self.code.setMaxLength(6)

        self.button = QPushButton("Log In")
        self.button.setObjectName("primary")
        self.button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.button.clicked.connect(self._submit)

        self.message = QLabel("")
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        self.message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.message.hide()

        layout.addWidget(brand)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(8)
        layout.addWidget(QLabel("Email"))
        layout.addWidget(self.email)
        layout.addSpacing(4)
        layout.addWidget(QLabel("Password"))
        layout.addWidget(self.password)
        layout.addSpacing(4)
        layout.addWidget(QLabel("Today's Access Code"))
        layout.addWidget(self.code)
        layout.addWidget(self.button)
        layout.addWidget(self.message)

        outer.addWidget(card)

        # Pressing Enter in any box submits the form.
        for box in (self.email, self.password, self.code):
            box.returnPressed.connect(self._submit)

        self.setStyleSheet(_STYLE)

    def _submit(self):
        email = self.email.text().strip()
        password = self.password.text()
        code = self.code.text().strip()

        if not email or not password or not code:
            self._show_message("Please fill in all three boxes.", ok=False)
            return

        self._set_busy(True)
        self._worker = LoginWorker(email, password, code)
        self._worker.done.connect(self._on_done)
        self._worker.start()

    def _on_done(self, ok, data):
        self._set_busy(False)
        if ok:
            self._show_message("Welcome! Signing you in…", ok=True)
            self.logged_in.emit(data.get("token", ""), data.get("user", {}))
        else:
            self._show_message(data.get("message", "Login failed."), ok=False)

    def _set_busy(self, busy):
        self.button.setDisabled(busy)
        self.button.setText("Checking…" if busy else "Log In")

    def _show_message(self, text, ok):
        self.message.setText(text)
        self.message.setProperty("state", "ok" if ok else "err")
        # Re-apply the stylesheet so the new state colour takes effect.
        self.message.style().unpolish(self.message)
        self.message.style().polish(self.message)
        self.message.show()

    def reset(self):
        """Clear the form (used after logging out)."""
        self.password.clear()
        self.code.clear()
        self.message.hide()


_STYLE = """
    QWidget { background: #0f172a; color: #e2e8f0;
              font-family: -apple-system, "Segoe UI", Roboto, sans-serif; }
    #card { background: #1e293b; border: 1px solid #334155; border-radius: 14px; }
    #brand { color: #818cf8; font-weight: 700; letter-spacing: 2px; font-size: 13px; }
    #title { font-size: 22px; font-weight: 700; }
    #subtitle { color: #94a3b8; font-size: 13px; }
    QLabel { color: #cbd5e1; font-size: 13px; font-weight: 600; }
    QLineEdit { background: #0f172a; border: 1px solid #475569; border-radius: 8px;
                padding: 10px 12px; font-size: 14px; color: #e2e8f0; }
    QLineEdit:focus { border: 1px solid #6366f1; }
    #primary { background: #4f46e5; color: #ffffff; border: 0; border-radius: 8px;
               padding: 12px; font-size: 14px; font-weight: 700; margin-top: 8px; }
    #primary:disabled { background: #3730a3; color: #c7d2fe; }
    #message { font-size: 13px; font-weight: 600; padding: 8px; border-radius: 8px; }
    #message[state="ok"]  { background: #052e1a; color: #bbf7d0; }
    #message[state="err"] { background: #450a0a; color: #fecaca; }
"""
