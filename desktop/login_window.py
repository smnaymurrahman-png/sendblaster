"""
The SendBlaster desktop login screen — two-panel light design.

Left: the sign-in form (logo, Welcome back, email/password/access-code,
gradient "Sign in" button). Right: the blue gradient marketing panel with a
headline and three stats. Matches sendblaster-user-app.jsx.

The network call runs on a background worker so the window stays responsive.
"""

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

import api_client
import theme
from ui_utils import shadow_cards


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
    """The login screen widget (two-panel light layout)."""

    logged_in = Signal(str, dict)  # (token, user)

    def __init__(self):
        super().__init__()
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._worker = None
        self._build_ui()
        # This screen uses the new light design (overrides the dark global theme).
        self.setStyleSheet(theme.LOGIN_STYLE)
        shadow_cards(self)

    def _build_ui(self):
        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        outer.addWidget(self._left_panel(), 1)
        outer.addWidget(self._right_panel(), 1)

    # ── Left: the sign-in form ──────────────────────────────────────────
    def _left_panel(self):
        left = QWidget()
        left.setObjectName("loginLeft")
        left.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        wrap = QVBoxLayout(left)
        wrap.setAlignment(Qt.AlignmentFlag.AlignCenter)

        form = QWidget()
        form.setFixedWidth(360)
        v = QVBoxLayout(form)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)

        # Logo + brand
        logo_row = QHBoxLayout()
        logo_row.setSpacing(12)
        logo_row.setContentsMargins(0, 0, 0, 0)
        mark = QLabel("N")
        mark.setObjectName("logoMark")
        mark.setFixedSize(46, 46)
        mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand_col = QVBoxLayout()
        brand_col.setSpacing(0)
        brand_name = QLabel("SendBlaster")
        brand_name.setObjectName("brandName")
        brand_sub = QLabel("Nebs-IT Solution")
        brand_sub.setObjectName("brandSub")
        brand_col.addWidget(brand_name)
        brand_col.addWidget(brand_sub)
        logo_row.addWidget(mark)
        logo_row.addLayout(brand_col)
        logo_row.addStretch()
        v.addLayout(logo_row)
        v.addSpacing(28)

        welcome = QLabel("Welcome back")
        welcome.setObjectName("welcome")
        welcome_sub = QLabel("Sign in to your campaign workspace.")
        welcome_sub.setObjectName("welcomeSub")
        v.addWidget(welcome)
        v.addSpacing(6)
        v.addWidget(welcome_sub)
        v.addSpacing(24)

        # Fields
        self.email = QLineEdit()
        self.email.setPlaceholderText("you@nebs-it.com")
        self.password = QLineEdit()
        self.password.setPlaceholderText("Your password")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.code = QLineEdit()
        self.code.setPlaceholderText("Enter today's one-time code")
        self.code.setMaxLength(6)

        self._add_field(v, "Email address", self.email)
        self._add_field(v, "Password", self.password)
        self._add_field(v, "Access code", self.code,
                        "Issued daily by your admin or manager.")

        self.button = QPushButton("Sign in  →")
        self.button.setObjectName("signinBtn")
        self.button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.button.clicked.connect(self._submit)
        v.addWidget(self.button)

        self.message = QLabel("")
        self.message.setObjectName("loginMsg")
        self.message.setWordWrap(True)
        self.message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.message.hide()
        v.addSpacing(8)
        v.addWidget(self.message)

        foot = QLabel("v1.0 · Windows & Linux · secured by JWT")
        foot.setObjectName("loginFoot")
        foot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v.addSpacing(14)
        v.addWidget(foot)

        for box in (self.email, self.password, self.code):
            box.returnPressed.connect(self._submit)

        wrap.addWidget(form, alignment=Qt.AlignmentFlag.AlignCenter)
        return left

    def _add_field(self, layout, label_text, widget, hint_text=None):
        label = QLabel(label_text)
        label.setObjectName("fieldLabel")
        layout.addWidget(label)
        layout.addSpacing(7)
        layout.addWidget(widget)
        if hint_text:
            hint = QLabel(hint_text)
            hint.setObjectName("fieldHint")
            hint.setWordWrap(True)
            layout.addSpacing(6)
            layout.addWidget(hint)
        layout.addSpacing(16)

    # ── Right: the gradient marketing panel ─────────────────────────────
    def _right_panel(self):
        right = QWidget()
        right.setObjectName("loginRight")
        right.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        wrap = QVBoxLayout(right)
        wrap.setAlignment(Qt.AlignmentFlag.AlignCenter)
        wrap.setContentsMargins(48, 48, 48, 48)

        hero = QWidget()
        hero.setFixedWidth(400)
        v = QVBoxLayout(hero)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)

        title = QLabel("Run your daily email campaigns, beautifully.")
        title.setObjectName("heroTitle")
        title.setWordWrap(True)
        para = QLabel(
            "Upload senders and lists, personalize every message, and launch "
            "scheduled campaigns — all under full admin oversight."
        )
        para.setObjectName("heroPara")
        para.setWordWrap(True)
        v.addWidget(title)
        v.addSpacing(16)
        v.addWidget(para)
        v.addSpacing(36)

        stats = QHBoxLayout()
        stats.setSpacing(26)
        for num, label in [("350", "Emails/campaign"), ("10", "SMTP senders"),
                           ("20k", "Leads/list")]:
            col = QVBoxLayout()
            col.setSpacing(2)
            n = QLabel(num)
            n.setObjectName("statNum")
            lab = QLabel(label)
            lab.setObjectName("statLabel")
            col.addWidget(n)
            col.addWidget(lab)
            stats.addLayout(col)
        stats.addStretch()
        v.addLayout(stats)

        wrap.addWidget(hero, alignment=Qt.AlignmentFlag.AlignCenter)
        return right

    # ── Behaviour (unchanged) ───────────────────────────────────────────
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
        self.button.setText("Checking…" if busy else "Sign in  →")

    def _show_message(self, text, ok):
        self.message.setText(text)
        self.message.setProperty("state", "ok" if ok else "err")
        self.message.style().unpolish(self.message)
        self.message.style().polish(self.message)
        self.message.show()

    def reset(self):
        """Clear the form (used after logging out)."""
        self.password.clear()
        self.code.clear()
        self.message.hide()
