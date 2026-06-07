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
