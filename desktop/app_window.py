"""
The main app shell shown after login.

A left sidebar lists the sections (Dashboard, Email SMTP, Email List,
Email Body, Campaigns). The right side swaps to the chosen section. Right now
only Email SMTP is built; the rest are clearly-labelled placeholders that will
be filled in over the next steps.
"""

from datetime import datetime

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

import api_client
from send_dialog import SendDialog
from worker import ApiWorker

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

# Simple monochrome glyphs for the sidebar (render consistently cross-platform).
ICONS = {
    "dashboard": "▦",
    "smtp": "✉",
    "leads": "☰",
    "body": "✎",
    "campaigns": "✈",
}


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

        # Scheduling: every minute, look for due scheduled campaigns and run
        # them live automatically (works while the app is open).
        self._running = set()       # campaign numbers currently sending
        self._sched_dialogs = []    # keep dialog refs alive
        self._sched_worker = None
        self._sched_timer = QTimer(self)
        self._sched_timer.timeout.connect(self._check_due)
        self._sched_timer.start(60000)
        QTimer.singleShot(5000, self._check_due)  # first check soon after login

    def _initials(self):
        name = (self._user.get("name") or "U").strip()
        parts = [p for p in name.split() if p]
        if len(parts) >= 2:
            return (parts[0][0] + parts[-1][0]).upper()
        return (parts[0][:2] if parts else "U").upper()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Top header (full width) ──────────────────────────────────────
        header = QWidget()
        header.setObjectName("header")
        header.setFixedHeight(72)
        h = QHBoxLayout(header)
        h.setContentsMargins(20, 0, 22, 0)

        brandbox = QVBoxLayout()
        brandbox.setSpacing(1)
        brand = QLabel("TECMS")
        brand.setObjectName("headBrand")
        tag = QLabel("CAMPAIGN MANAGER")
        tag.setObjectName("headTag")
        brandbox.addWidget(brand)
        brandbox.addWidget(tag)

        who = QLabel(f"{self._user.get('name', '')}\n{self._user.get('role', '')}")
        who.setObjectName("headWho")
        who.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        avatar = QLabel(self._initials())
        avatar.setObjectName("avatar")
        avatar.setFixedSize(42, 42)
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)

        h.addLayout(brandbox)
        h.addStretch()
        h.addWidget(who)
        h.addSpacing(12)
        h.addWidget(avatar)

        # ── Collapsible sidebar ──────────────────────────────────────────
        self.sidebar = QWidget()
        self.sidebar.setObjectName("sidebar")
        side = QVBoxLayout(self.sidebar)
        side.setContentsMargins(10, 14, 10, 14)
        side.setSpacing(4)

        # Toggle between short (icons) and long (icons + labels).
        self._toggle_btn = QPushButton("«")
        self._toggle_btn.setObjectName("navToggle")
        self._toggle_btn.setFixedHeight(40)
        self._toggle_btn.setToolTip("Collapse / expand menu")
        self._toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._toggle_btn.clicked.connect(self._toggle_sidebar)
        side.addWidget(self._toggle_btn)
        side.addSpacing(8)

        self.stack = QStackedWidget()
        self._nav_group = QButtonGroup(self)
        self._nav_group.setExclusive(True)
        self._nav_buttons = []  # (button, icon, label)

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

            btn = QPushButton()
            btn.setObjectName("nav")
            btn.setCheckable(True)
            btn.setToolTip(label)
            btn.setFixedHeight(46)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _=False, i=index: self._go(i))
            self._nav_group.addButton(btn, index)
            self._nav_buttons.append((btn, ICONS.get(kind, "•"), label))
            side.addWidget(btn)

        side.addStretch()
        self._logout_btn = QPushButton()
        self._logout_btn.setObjectName("logoutIcon")
        self._logout_btn.setToolTip("Log out")
        self._logout_btn.setFixedHeight(40)
        self._logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._logout_btn.clicked.connect(self.logged_out.emit)
        side.addWidget(self._logout_btn)

        # ── Assemble: header on top, [sidebar | content] below ───────────
        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)
        body.addWidget(self.sidebar)
        body.addWidget(self.stack, 1)

        root.addWidget(header)
        root.addLayout(body, 1)

        # Start on the Dashboard, with the sidebar expanded (long).
        self._nav_group.button(0).setChecked(True)
        self.stack.setCurrentIndex(0)
        self._collapsed = False
        self._apply_sidebar()

    def _toggle_sidebar(self):
        self._collapsed = not self._collapsed
        self._apply_sidebar()

    def _apply_sidebar(self):
        collapsed = self._collapsed
        self.sidebar.setFixedWidth(70 if collapsed else 212)
        self._toggle_btn.setText("»" if collapsed else "«")
        for btn, icon, label in self._nav_buttons:
            btn.setText(icon if collapsed else f"{icon}    {label}")
            btn.setProperty("collapsed", "true" if collapsed else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        self._logout_btn.setText("Out" if collapsed else "Log out")

    def _go(self, index):
        """Switch to a section AND reload its data, so it's never stale."""
        self.stack.setCurrentIndex(index)
        page = self.stack.widget(index)
        if hasattr(page, "refresh"):
            page.refresh()

    # ── Scheduled-send auto-runner ──────────────────────────────────────
    def _check_due(self):
        """Ask the server for campaigns and run any that are scheduled + due."""
        self._sched_worker = ApiWorker(api_client.get_campaigns, self._token)
        self._sched_worker.done.connect(self._on_campaigns_for_schedule)
        self._sched_worker.start()

    def _on_campaigns_for_schedule(self, ok, data):
        if not ok:
            return
        now = datetime.now()
        for c in data.get("campaigns", []):
            if c.get("status") != "scheduled" or not c.get("scheduled_at"):
                continue
            if not c.get("ready") or c["number"] in self._running:
                continue
            try:
                when = datetime.strptime(c["scheduled_at"], "%Y-%m-%d %H:%M:%S")
            except (ValueError, TypeError):
                continue
            if when <= now:
                self._run_scheduled(c)

    def _run_scheduled(self, campaign):
        number = campaign["number"]
        self._running.add(number)
        dialog = SendDialog(self, self._token, campaign, test_mode=False)
        dialog.finished.connect(lambda _=0, n=number: self._scheduled_done(n))
        self._sched_dialogs.append(dialog)
        dialog.show()  # non-modal, so other scheduled sends can still fire

    def _scheduled_done(self, number):
        self._running.discard(number)
        # Refresh whatever section is open so counts/status update.
        page = self.stack.currentWidget()
        if hasattr(page, "refresh"):
            page.refresh()
