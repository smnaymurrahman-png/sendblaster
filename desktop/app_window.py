"""
The main app shell shown after login.

A left sidebar lists the sections (Dashboard, Email SMTP, Email List,
Email Body, Campaigns). The right side swaps to the chosen section. Right now
only Email SMTP is built; the rest are clearly-labelled placeholders that will
be filled in over the next steps.
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from campaign_page import CampaignPage
from dashboard_page import DashboardPage
from email_body_page import EmailBodyPage
from lead_page import EmailListPage
from smtp_page import SmtpPage

# Sidebar items: (label, builder). A builder that is None gets a placeholder.
SECTIONS = [
    ("Dashboard", "dashboard"),
    ("Email SMTP", "smtp"),
    ("Email List", "leads"),
    ("Email Body", "body"),
    ("Campaigns", "campaigns"),
]


def _placeholder(name):
    page = QWidget()
    page.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
    page.setObjectName("placeholder")
    layout = QVBoxLayout(page)
    layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
    title = QLabel(name)
    title.setObjectName("phTitle")
    title.setAlignment(Qt.AlignmentFlag.AlignCenter)
    soon = QLabel("Coming soon — we'll build this next.")
    soon.setObjectName("phSoon")
    soon.setAlignment(Qt.AlignmentFlag.AlignCenter)
    layout.addWidget(title)
    layout.addWidget(soon)
    page.setStyleSheet(
        "#placeholder { background: #0f172a; }"
        "#phTitle { color: #e2e8f0; font-size: 22px; font-weight: 700; }"
        "#phSoon { color: #94a3b8; font-size: 13px; }"
    )
    return page


class AppWindow(QWidget):
    logged_out = Signal()

    def __init__(self, token, user):
        super().__init__()
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._token = token
        self._user = user or {}
        self._build_ui()

    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Sidebar ─────────────────────────────────────────────────────
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(200)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(14, 18, 14, 18)
        side.setSpacing(6)

        brand = QLabel("TECMS")
        brand.setObjectName("brand")

        side.addWidget(brand)
        side.addSpacing(14)

        self.stack = QStackedWidget()
        self._nav_group = QButtonGroup(self)
        self._nav_group.setExclusive(True)

        for index, (label, kind) in enumerate(SECTIONS):
            if kind == "dashboard":
                page = DashboardPage(self._token)
            elif kind == "smtp":
                page = SmtpPage(self._token, self._user.get("email", ""))
            elif kind == "leads":
                page = EmailListPage(self._token)
            elif kind == "body":
                page = EmailBodyPage(self._token)
            elif kind == "campaigns":
                page = CampaignPage(self._token)
            else:
                page = _placeholder(label)
            self.stack.addWidget(page)

            btn = QPushButton(label)
            btn.setObjectName("nav")
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _=False, i=index: self._go(i))
            self._nav_group.addButton(btn, index)
            side.addWidget(btn)

        side.addStretch()

        who = QLabel(f"{self._user.get('name', '')}\n{self._user.get('role', '')}")
        who.setObjectName("who")

        logout = QPushButton("Log out")
        logout.setObjectName("logout")
        logout.setCursor(Qt.CursorShape.PointingHandCursor)
        logout.clicked.connect(self.logged_out.emit)

        side.addWidget(who)
        side.addSpacing(6)
        side.addWidget(logout)

        root.addWidget(sidebar)
        root.addWidget(self.stack, 1)

        # Start on the Dashboard.
        self._nav_group.button(0).setChecked(True)
        self.stack.setCurrentIndex(0)

        self.setStyleSheet(_STYLE)

    def _go(self, index):
        """Switch to a section AND reload its data, so it's never stale."""
        self.stack.setCurrentIndex(index)
        page = self.stack.widget(index)
        if hasattr(page, "refresh"):
            page.refresh()


_STYLE = """
    QWidget { font-family: -apple-system, "Segoe UI", Roboto, sans-serif; }
    #sidebar { background: #111827; border-right: 1px solid #1f2937; }
    #brand { color: #818cf8; font-weight: 700; letter-spacing: 2px; font-size: 15px; }
    #nav { text-align: left; background: transparent; color: #cbd5e1; border: 0;
           border-radius: 8px; padding: 10px 12px; font-size: 14px; }
    #nav:hover { background: #1f2937; }
    #nav:checked { background: #312e81; color: #e0e7ff; font-weight: 700; }
    #who { color: #64748b; font-size: 12px; }
    #logout { background: #1f2937; color: #e2e8f0; border: 0; border-radius: 8px;
              padding: 9px; font-size: 13px; font-weight: 600; }
    #logout:hover { background: #334155; }
"""
