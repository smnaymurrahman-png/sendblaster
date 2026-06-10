"""
Email SMTP page — light design (from sendblaster-user-app.jsx).

Sender accounts used to deliver campaigns. Upload a CSV/TXT (email;password)
or add by hand, up to 10. Shows stat cards (loaded, daily capacity, resets
in) and a "Loaded Senders" table with which campaign each is in use by.
Cleared daily when the access code expires.
"""

from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

import api_client
import theme
from test_send_dialog import TestSendDialog
from worker import ApiWorker

MAX_ACCOUNTS = 10
DAILY_LIMIT = 400


def parse_smtp_file(path):
    """Read a CSV/TXT of `email;password` lines. Returns (accounts, errors)."""
    accounts, errors = [], []
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line_no, raw in enumerate(handle, start=1):
            line = raw.strip()
            if not line:
                continue
            low = line.lower()
            if line_no == 1 and "email" in low and "password" in low:
                continue
            if ";" not in line:
                errors.append(f"Line {line_no}: missing \";\" (need email;password)")
                continue
            email, _, password = line.partition(";")
            email, password = email.strip(), password.strip()
            if not email or not password:
                errors.append(f"Line {line_no}: email or password is blank")
                continue
            accounts.append({"email": email, "password": password})
    return accounts, errors


class SmtpPage(QWidget):
    def __init__(self, token, user_email=""):
        super().__init__()
        self.setObjectName("lightPage")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._token = token
        self._user_email = user_email
        self._worker = None
        self._build_ui()
        self.setStyleSheet(theme.SMTP_STYLE)
        self.refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        # Header
        head = QHBoxLayout()
        hcol = QVBoxLayout()
        hcol.setSpacing(4)
        title = QLabel("Email SMTP")
        title.setObjectName("pageTitle")
        sub = QLabel("Sender accounts used to deliver campaigns. Cleared daily "
                     "when your access code expires.")
        sub.setObjectName("pageSub")
        sub.setWordWrap(True)
        hcol.addWidget(title)
        hcol.addWidget(sub)
        head.addLayout(hcol, 1)

        self.add_btn = QPushButton("＋ Add sender")
        self.add_btn.setObjectName("ghost")
        self.add_btn.clicked.connect(self._toggle_add)
        self.test_btn = QPushButton("✉ Send test")
        self.test_btn.setObjectName("ghost")
        self.test_btn.clicked.connect(self._open_test)
        self.clear_btn = QPushButton("Clear all")
        self.clear_btn.setObjectName("ghost")
        self.clear_btn.clicked.connect(self._clear)
        self.upload_btn = QPushButton("⬆ Upload CSV / TXT")
        self.upload_btn.setObjectName("primary")
        self.upload_btn.clicked.connect(self._pick_file)
        for b in (self.add_btn, self.test_btn, self.clear_btn, self.upload_btn):
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            head.addWidget(b, alignment=Qt.AlignmentFlag.AlignTop)
        layout.addLayout(head)

        # Stat cards
        stats = QHBoxLayout()
        stats.setSpacing(16)
        self.stat_loaded = self._stat(stats, "SENDERS LOADED", "✉")
        self.stat_cap = self._stat(stats, "DAILY CAPACITY", "📊")
        self.stat_reset = self._stat(stats, "RESETS IN", "⏱", amber=True)
        layout.addLayout(stats)

        # Inline add form (hidden until "Add sender")
        self.add_panel = QFrame()
        self.add_panel.setObjectName("panel")
        ap = QHBoxLayout(self.add_panel)
        ap.setContentsMargins(16, 14, 16, 14)
        ap.setSpacing(10)
        self.email_in = QLineEdit()
        self.email_in.setPlaceholderText("sender@nebs-it.com")
        self.pass_in = QLineEdit()
        self.pass_in.setPlaceholderText("password")
        self.pass_in.setEchoMode(QLineEdit.EchoMode.Password)
        self.pass_in.returnPressed.connect(self._add_manual)
        save_btn = QPushButton("Add")
        save_btn.setObjectName("primary")
        save_btn.clicked.connect(self._add_manual)
        ap.addWidget(self.email_in, 2)
        ap.addWidget(self.pass_in, 1)
        ap.addWidget(save_btn)
        self.add_panel.hide()
        layout.addWidget(self.add_panel)

        self.message = QLabel("")
        self.message.setObjectName("msg")
        self.message.setWordWrap(True)
        self.message.hide()
        layout.addWidget(self.message)

        # Loaded senders panel
        panel = QFrame()
        panel.setObjectName("panel")
        pv = QVBoxLayout(panel)
        pv.setContentsMargins(0, 0, 0, 6)
        ph = QHBoxLayout()
        ph.setContentsMargins(18, 15, 18, 12)
        pt = QLabel("Loaded Senders")
        pt.setObjectName("panelTitle")
        fmt = QLabel("format: email;password")
        fmt.setObjectName("fmtChip")
        ph.addWidget(pt)
        ph.addStretch()
        ph.addWidget(fmt)
        pv.addLayout(ph)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(
            ["#", "Sender Email", "Password", "In Use", "Status", ""])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setDefaultSectionSize(50)
        h = self.table.horizontalHeader()
        h.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        h.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        h.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        h.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        h.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        h.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(0, 48)
        self.table.setColumnWidth(2, 120)
        self.table.setColumnWidth(3, 140)
        self.table.setColumnWidth(4, 110)
        self.table.setColumnWidth(5, 120)
        pv.addWidget(self.table)
        layout.addWidget(panel, 1)

    def _stat(self, parent, label, icon, amber=False):
        card = QFrame()
        card.setObjectName("statCard")
        v = QVBoxLayout(card)
        v.setContentsMargins(18, 16, 18, 18)
        v.setSpacing(6)
        ic = QLabel(icon)
        ic.setObjectName("statIcon")
        ic.setFixedSize(42, 42)
        ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lab = QLabel(label)
        lab.setObjectName("statLabel2")
        val = QLabel("—")
        val.setObjectName("statValueAmber" if amber else "statValue2")
        v.addWidget(ic)
        v.addSpacing(6)
        v.addWidget(lab)
        v.addWidget(val)
        parent.addWidget(card)
        return val

    def _pill_cell(self, text, obj):
        cell = QWidget()
        lay = QHBoxLayout(cell)
        lay.setContentsMargins(8, 4, 8, 4)
        pill = QLabel(text)
        pill.setObjectName(obj)
        lay.addWidget(pill)
        lay.addStretch()
        return cell

    # ── Load ────────────────────────────────────────────────────────────
    def refresh(self):
        self._worker = ApiWorker(api_client.get_smtp, self._token)
        self._worker.done.connect(self._fill)
        self._worker.start()

    def _fill(self, ok, data):
        if not ok:
            self._show_message(data.get("message", "Could not load senders."), ok=False)
            return
        accounts = data.get("accounts", [])
        limit = data.get("daily_limit", DAILY_LIMIT)
        count = len(accounts)

        self.stat_loaded.setText(f"{count} / {MAX_ACCOUNTS}")
        self.stat_cap.setText(f"{count * limit:,}")
        self.stat_reset.setText(self._time_to_midnight())

        self.table.setRowCount(len(accounts))
        for row, acc in enumerate(accounts):
            self.table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
            self.table.setItem(row, 1, QTableWidgetItem(acc["email"]))
            self.table.setItem(row, 2, QTableWidgetItem("••••••••"))
            in_use = acc.get("in_use")
            if in_use:
                self.table.setCellWidget(row, 3, self._pill_cell(f"Campaign {in_use}", "pillBrand"))
            else:
                self.table.setItem(row, 3, QTableWidgetItem("—"))
            self.table.setCellWidget(row, 4, self._pill_cell("● Active", "pillGreen"))
            remove = QPushButton("Remove")
            remove.setObjectName("remove")
            remove.setCursor(Qt.CursorShape.PointingHandCursor)
            remove.clicked.connect(lambda _=False, i=acc["id"]: self._remove(i))
            rc = QWidget()
            rl = QHBoxLayout(rc)
            rl.setContentsMargins(6, 4, 10, 4)
            rl.addWidget(remove)
            self.table.setCellWidget(row, 5, rc)

    def _time_to_midnight(self):
        now = datetime.now()
        end = now.replace(hour=23, minute=59, second=59)
        mins = max(0, int((end - now).total_seconds() // 60))
        return f"{mins // 60}h {mins % 60}m"

    # ── Add / upload / remove / clear ───────────────────────────────────
    def _toggle_add(self):
        self.add_panel.setVisible(not self.add_panel.isVisible())
        if self.add_panel.isVisible():
            self.email_in.setFocus()

    def _add_manual(self):
        email = self.email_in.text().strip()
        password = self.pass_in.text()
        if not email or not password:
            self._show_message("Enter both an email and a password.", ok=False)
            return
        self._run(api_client.add_smtp, self._token, email, password, on_done=self._after_change)

    def _pick_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Choose a sender file", "", "Lists (*.csv *.txt);;All files (*)")
        if not path:
            return
        accounts, errors = parse_smtp_file(path)
        if errors:
            self._show_message("Could not read the file:\n• " + "\n• ".join(errors[:5]), ok=False)
            return
        if not accounts:
            self._show_message("That file had no accounts in it.", ok=False)
            return
        self._run(api_client.upload_smtp, self._token, accounts, on_done=self._after_change)

    def _remove(self, account_id):
        self._run(api_client.remove_smtp, self._token, account_id, on_done=self._after_change)

    def _clear(self):
        self._run(api_client.clear_smtp, self._token, on_done=self._after_change)

    def _open_test(self):
        TestSendDialog(self, self._token, self._user_email).exec()

    def _after_change(self, ok, data):
        self._show_message(data.get("message", "Updated." if ok else "Failed."), ok=ok)
        if ok:
            self.email_in.clear()
            self.pass_in.clear()
            self.add_panel.hide()
            self._fill(True, data)
            self.stat_loaded.setText(f"{data.get('count', 0)} / {MAX_ACCOUNTS}")

    # ── Helpers ─────────────────────────────────────────────────────────
    def _run(self, fn, *args, on_done):
        self._worker = ApiWorker(fn, *args)
        self._worker.done.connect(on_done)
        self._worker.start()

    def _show_message(self, text, ok):
        self.message.setText(text)
        self.message.setProperty("state", "ok" if ok else "err")
        self.message.style().unpolish(self.message)
        self.message.style().polish(self.message)
        self.message.show()
