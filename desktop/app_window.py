"""
The main app shell shown after login — light design (from sendblaster-user-app.jsx).

A labeled left sidebar (grouped: SETUP / SEND) with a gradient active pill,
an access-code card and the user row at the bottom; a top bar with a
breadcrumb and a "Synced" pill; and the content area on the right.

Pages are converted to the light design one at a time; until then a page may
still show the older dark styling inside this light frame.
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
import theme
from campaign_page import CampaignPage
from dashboard_page import DashboardPage
from email_body_page import EmailBodyPage
from history_page import HistoryPage
from lead_page import EmailListPage
from profile_page import ProfilePage
from send_dialog import SendDialog
from smtp_page import SmtpPage
from subjects_page import SubjectsPage
from templates_page import TemplatesPage
from ui_utils import shadow_cards
from worker import ApiWorker

# Sidebar groups: (group title, [(kind, label, icon), ...]).
NAV_GROUPS = [
    ("", [("dashboard", "Dashboard", "▤")]),
    ("SETUP", [
        ("smtp", "Email SMTP", "✉"),
        ("leads", "Email List", "≣"),
        ("body", "Email Body", "✎"),
        ("templates", "Templates", "❏"),
        ("subjects", "Subjects", "#"),
    ]),
    ("SEND", [
        ("campaigns", "Campaigns", "◈"),
        ("history", "History", "↻"),
    ]),
    ("", [
        ("profile", "Profile", "○"),
    ]),
]


class AppWindow(QWidget):
    logged_out = Signal()

    def __init__(self, token, user):
        super().__init__()
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._token = token
        self._user = user or {}
        self._titles = {}     # stack index -> section label (for breadcrumb)
        self._index_of = {}   # kind -> stack index
        self._build_ui()
        self.setStyleSheet(theme.SHELL_STYLE)
        for i in range(self.stack.count()):
            shadow_cards(self.stack.widget(i))

        # Scheduling: every minute, run any due scheduled campaign live.
        self._running = set()
        self._sched_dialogs = []
        self._sched_worker = None
        self._sched_timer = QTimer(self)
        self._sched_timer.timeout.connect(self._check_due)
        self._sched_timer.start(60000)
        QTimer.singleShot(5000, self._check_due)

    def _initials(self):
        name = (self._user.get("name") or "U").strip()
        parts = [p for p in name.split() if p]
        return (parts[0][0] if parts else "U").upper()

    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._sidebar())
        root.addWidget(self._right_side(), 1)

        # Land on the Dashboard.
        self._nav_group.button(0).setChecked(True)
        self.stack.setCurrentIndex(0)
        self._crumb.setText(self._titles.get(0, "Dashboard"))

    # ── Sidebar ─────────────────────────────────────────────────────────
    def _sidebar(self):
        side = QWidget()
        side.setObjectName("sideNav")
        side.setFixedWidth(234)
        sl = QVBoxLayout(side)
        sl.setContentsMargins(14, 20, 14, 18)
        sl.setSpacing(0)

        # Logo + brand
        logo_row = QHBoxLayout()
        logo_row.setSpacing(11)
        logo = QLabel("N")
        logo.setObjectName("sideLogo")
        logo.setFixedSize(38, 38)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand = QLabel("SendBlaster")
        brand.setObjectName("sideBrandName")
        logo_row.addWidget(logo)
        logo_row.addWidget(brand)
        logo_row.addStretch()
        sl.addLayout(logo_row)
        sl.addSpacing(18)

        self.stack = QStackedWidget()
        self._nav_group = QButtonGroup(self)
        self._nav_group.setExclusive(True)

        index = 0
        for group, items in NAV_GROUPS:
            if group:
                gl = QLabel(group)
                gl.setObjectName("navGroup")
                gl.setContentsMargins(10, 12, 0, 6)
                sl.addWidget(gl)
            for kind, label, icon in items:
                self.stack.addWidget(self._make_page(kind, label))
                btn = QPushButton(f"{icon}    {label}")
                btn.setObjectName("navItem")
                btn.setCheckable(True)
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.clicked.connect(lambda _=False, i=index: self._go(i))
                self._nav_group.addButton(btn, index)
                sl.addWidget(btn)
                self._titles[index] = label
                self._index_of[kind] = index
                index += 1

        sl.addStretch()

        # Access-code card
        ac = QWidget()
        ac.setObjectName("acCard")
        acl = QVBoxLayout(ac)
        acl.setContentsMargins(13, 11, 13, 11)
        acl.setSpacing(3)
        ac_title = QLabel("⏱  Access code active")
        ac_title.setObjectName("acTitle")
        ac_sub = QLabel("Expires tonight")
        ac_sub.setObjectName("acSub")
        acl.addWidget(ac_title)
        acl.addWidget(ac_sub)
        sl.addWidget(ac)
        sl.addSpacing(12)

        # User row
        user_row = QHBoxLayout()
        user_row.setSpacing(10)
        avatar = QLabel(self._initials())
        avatar.setObjectName("userAvatar")
        avatar.setFixedSize(34, 34)
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ucol = QVBoxLayout()
        ucol.setSpacing(0)
        uname = QLabel(self._user.get("name", ""))
        uname.setObjectName("userName")
        urole = QLabel((self._user.get("role", "") or "").title())
        urole.setObjectName("userRole")
        ucol.addWidget(uname)
        ucol.addWidget(urole)
        logout = QPushButton("⤴")
        logout.setObjectName("userLogout")
        logout.setToolTip("Log out")
        logout.setCursor(Qt.CursorShape.PointingHandCursor)
        logout.clicked.connect(self.logged_out.emit)
        user_row.addWidget(avatar)
        user_row.addLayout(ucol, 1)
        user_row.addWidget(logout)
        sl.addLayout(user_row)

        return side

    def _make_page(self, kind, label):
        if kind == "dashboard":
            return DashboardPage(self._token, self._user.get("name", ""))
        if kind == "smtp":
            return SmtpPage(self._token, self._user.get("email", ""))
        if kind == "leads":
            return EmailListPage(self._token)
        if kind == "body":
            return EmailBodyPage(self._token)
        if kind == "campaigns":
            return CampaignPage(self._token)
        if kind == "templates":
            page = TemplatesPage(self._token)
            page.edit_requested.connect(self._edit_template)
            return page
        if kind == "subjects":
            return SubjectsPage(self._token)
        if kind == "history":
            return HistoryPage(self._token)
        if kind == "profile":
            return ProfilePage(self._token, self._user)
        return QWidget()

    def _edit_template(self, tpl):
        """Open a template in the Email Body editor (no refresh, to keep it loaded)."""
        idx = self._index_of.get("body")
        if idx is None:
            return
        body_page = self.stack.widget(idx)
        if hasattr(body_page, "load_template"):
            body_page.load_template(tpl)
        self.stack.setCurrentIndex(idx)
        self._crumb.setText(self._titles.get(idx, "Email Body"))
        btn = self._nav_group.button(idx)
        if btn:
            btn.setChecked(True)

    # ── Right side: top bar + content ───────────────────────────────────
    def _right_side(self):
        right = QWidget()
        rl = QVBoxLayout(right)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setSpacing(0)

        top = QWidget()
        top.setObjectName("topbar")
        top.setFixedHeight(52)
        tl = QHBoxLayout(top)
        tl.setContentsMargins(24, 0, 24, 0)
        crumb0 = QLabel("Workspace")
        crumb0.setObjectName("crumbMuted")
        sep = QLabel("/")
        sep.setObjectName("crumbMuted")
        self._crumb = QLabel("Dashboard")
        self._crumb.setObjectName("crumbCur")
        tl.addWidget(crumb0)
        tl.addSpacing(7)
        tl.addWidget(sep)
        tl.addSpacing(7)
        tl.addWidget(self._crumb)
        tl.addStretch()
        bell = QLabel("🔔")
        bell.setObjectName("bell")
        sync = QLabel("●  Synced")
        sync.setObjectName("syncPill")
        tl.addWidget(bell)
        tl.addSpacing(14)
        tl.addWidget(sync)

        rl.addWidget(top)
        rl.addWidget(self.stack, 1)
        return right

    def _go(self, index):
        self.stack.setCurrentIndex(index)
        self._crumb.setText(self._titles.get(index, ""))
        page = self.stack.widget(index)
        if hasattr(page, "refresh"):
            page.refresh()

    # ── Scheduled-send auto-runner ──────────────────────────────────────
    def _check_due(self):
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
        dialog.show()

    def _scheduled_done(self, number):
        self._running.discard(number)
        page = self.stack.currentWidget()
        if hasattr(page, "refresh"):
            page.refresh()
