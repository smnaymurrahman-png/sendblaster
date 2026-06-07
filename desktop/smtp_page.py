"""
Email SMTP page — add and view the sender accounts used to send emails.

Senders can be added two ways (up to 10 total):
  • by hand — type an email + password and click Add
  • from a file — a CSV/TXT with one `email;password` per line

Both add to the list (duplicates are skipped). Each sender has a Remove
button, and Clear all empties the list. Passwords are stored encrypted on
the server and never shown back — only the email addresses.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFileDialog,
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
from test_send_dialog import TestSendDialog
from worker import ApiWorker

MAX_ACCOUNTS = 10


def parse_smtp_file(path):
    """
    Read a CSV/TXT file of `email;password` lines.
    Returns (accounts, errors) where accounts is a list of dicts.
    """
    accounts = []
    errors = []
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line_no, raw in enumerate(handle, start=1):
            line = raw.strip()
            if not line:
                continue
            # Skip an optional header row like "email;password".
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
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._token = token
        self._user_email = user_email
        self._worker = None
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(8)

        title = QLabel("Email SMTP")
        title.setObjectName("h1")
        subtitle = QLabel(
            "Sender accounts used to send your campaigns. Up to 10. "
            "They clear automatically tonight."
        )
        subtitle.setObjectName("sub")
        subtitle.setWordWrap(True)

        # Manual add: email + password + Add.
        addrow = QHBoxLayout()
        self.email_in = QLineEdit()
        self.email_in.setPlaceholderText("sender@example.com")
        self.pass_in = QLineEdit()
        self.pass_in.setPlaceholderText("password")
        self.pass_in.setEchoMode(QLineEdit.EchoMode.Password)
        self.pass_in.returnPressed.connect(self._add_manual)
        self.email_in.returnPressed.connect(lambda: self.pass_in.setFocus())

        self.add_btn = QPushButton("Add sender")
        self.add_btn.setObjectName("primary")
        self.add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_btn.clicked.connect(self._add_manual)

        addrow.addWidget(self.email_in, 2)
        addrow.addWidget(self.pass_in, 1)
        addrow.addWidget(self.add_btn)

        # Secondary toolbar: file upload + clear all + count.
        toolbar = QHBoxLayout()
        self.upload_btn = QPushButton("⬆  Upload CSV / TXT")
        self.upload_btn.setObjectName("ghost")
        self.upload_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.upload_btn.clicked.connect(self._pick_file)

        self.clear_btn = QPushButton("Clear all")
        self.clear_btn.setObjectName("ghost")
        self.clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_btn.clicked.connect(self._clear)

        self.test_btn = QPushButton("✉  Send test email")
        self.test_btn.setObjectName("ghost")
        self.test_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.test_btn.clicked.connect(self._open_test)

        self.count_label = QLabel("")
        self.count_label.setObjectName("count")

        toolbar.addWidget(self.upload_btn)
        toolbar.addWidget(self.clear_btn)
        toolbar.addWidget(self.test_btn)
        toolbar.addStretch()
        toolbar.addWidget(self.count_label)

        hint = QLabel("Or upload a file: one account per line  →  email;password")
        hint.setObjectName("hint")

        self.message = QLabel("")
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        self.message.hide()

        # Table of saved senders (email + masked password + remove).
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Sender email", "Password", ""])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )
        self.table.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        self.table.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeMode.Fixed
        )
        self.table.setColumnWidth(2, 120)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(6)
        layout.addWidget(QLabel("Add a sender"))
        layout.addLayout(addrow)
        layout.addLayout(toolbar)
        layout.addWidget(hint)
        layout.addWidget(self.message)
        layout.addSpacing(4)
        layout.addWidget(self.table)

        self.setStyleSheet(_STYLE)

    # ── Loading the current list ────────────────────────────────────────
    def refresh(self):
        self._run(api_client.get_smtp, self._token, on_done=self._fill_table)

    def _fill_table(self, ok, data):
        if not ok:
            self._show_message(data.get("message", "Could not load senders."), ok=False)
            return
        accounts = data.get("accounts", [])
        self.table.setRowCount(len(accounts))
        for row, acc in enumerate(accounts):
            self.table.setItem(row, 0, QTableWidgetItem(acc["email"]))
            self.table.setItem(row, 1, QTableWidgetItem("••••••••"))
            remove = QPushButton("Remove")
            remove.setObjectName("remove")
            remove.setFixedWidth(90)
            remove.setCursor(Qt.CursorShape.PointingHandCursor)
            remove.clicked.connect(lambda _=False, i=acc["id"]: self._remove(i))
            self.table.setCellWidget(row, 2, remove)
        self.count_label.setText(f"{len(accounts)} / {MAX_ACCOUNTS} senders")

    # ── Add one by hand ─────────────────────────────────────────────────
    def _add_manual(self):
        email = self.email_in.text().strip()
        password = self.pass_in.text()
        if not email or not password:
            self._show_message("Enter both an email and a password.", ok=False)
            return
        self.add_btn.setDisabled(True)
        self.add_btn.setText("Adding…")
        self._run(api_client.add_smtp, self._token, email, password, on_done=self._after_add)

    def _after_add(self, ok, data):
        self.add_btn.setDisabled(False)
        self.add_btn.setText("Add sender")
        self._show_message(data.get("message", "Added." if ok else "Could not add."), ok=ok)
        if ok:
            self.email_in.clear()
            self.pass_in.clear()
            self.email_in.setFocus()
            self._fill_table(True, data)

    # ── Remove / clear ──────────────────────────────────────────────────
    def _remove(self, account_id):
        self._run(api_client.remove_smtp, self._token, account_id, on_done=self._after_change)

    def _clear(self):
        self._run(api_client.clear_smtp, self._token, on_done=self._after_change)

    def _open_test(self):
        TestSendDialog(self, self._token, self._user_email).exec()

    def _after_change(self, ok, data):
        self._show_message(data.get("message", "Updated." if ok else "Failed."), ok=ok)
        if ok:
            self._fill_table(True, data)

    # ── Uploading a file ────────────────────────────────────────────────
    def _pick_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Choose a sender file", "", "Lists (*.csv *.txt);;All files (*)"
        )
        if not path:
            return

        accounts, errors = parse_smtp_file(path)

        if errors:
            self._show_message(
                "Could not read the file:\n• " + "\n• ".join(errors[:5]), ok=False
            )
            return
        if not accounts:
            self._show_message("That file had no accounts in it.", ok=False)
            return
        if len(accounts) > MAX_ACCOUNTS:
            self._show_message(
                f"That file has {len(accounts)} accounts — the limit is {MAX_ACCOUNTS}.",
                ok=False,
            )
            return

        self._set_busy(True)
        self._run(
            api_client.upload_smtp, self._token, accounts, on_done=self._after_upload
        )

    def _after_upload(self, ok, data):
        self._set_busy(False)
        self._show_message(
            data.get("message", "Saved." if ok else "Upload failed."), ok=ok
        )
        if ok:
            self._fill_table(True, data)

    # ── Helpers ─────────────────────────────────────────────────────────
    def _run(self, fn, *args, on_done):
        self._worker = ApiWorker(fn, *args)
        self._worker.done.connect(on_done)
        self._worker.start()

    def _set_busy(self, busy):
        self.upload_btn.setDisabled(busy)
        self.upload_btn.setText("Uploading…" if busy else "⬆  Upload CSV / TXT")

    def _show_message(self, text, ok):
        self.message.setText(text)
        self.message.setProperty("state", "ok" if ok else "err")
        self.message.style().unpolish(self.message)
        self.message.style().polish(self.message)
        self.message.show()


_STYLE = """
    QWidget { background: #0f172a; color: #e2e8f0;
              font-family: -apple-system, "Segoe UI", Roboto, sans-serif; }
    #h1 { font-size: 22px; font-weight: 700; }
    #sub { color: #94a3b8; font-size: 13px; }
    #hint { color: #64748b; font-size: 12px; }
    #count { color: #94a3b8; font-size: 13px; font-weight: 600; }
    QLabel { color: #cbd5e1; font-size: 13px; }
    QLineEdit { background: #1e293b; border: 1px solid #475569; border-radius: 8px;
                padding: 9px 12px; font-size: 14px; color: #e2e8f0; }
    QLineEdit:focus { border: 1px solid #6366f1; }
    #primary { background: #4f46e5; color: #fff; border: 0; border-radius: 8px;
               padding: 10px 16px; font-size: 13px; font-weight: 700; }
    #primary:disabled { background: #3730a3; color: #c7d2fe; }
    #ghost { background: transparent; color: #cbd5e1; border: 1px solid #475569;
             border-radius: 8px; padding: 9px 14px; font-size: 13px; }
    #ghost:hover { background: #1e293b; }
    #remove { background: #7f1d1d; color: #fecaca; border: 0;
              border-radius: 6px; padding: 6px 10px; font-size: 12px; font-weight: 600; }
    #remove:hover { background: #991b1b; }
    #message { font-size: 13px; font-weight: 600; padding: 10px; border-radius: 8px; }
    #message[state="ok"]  { background: #052e1a; color: #bbf7d0; }
    #message[state="err"] { background: #450a0a; color: #fecaca; }
    QTableWidget { background: #1e293b; border: 1px solid #334155; border-radius: 10px;
                   gridline-color: #273449; }
    QHeaderView::section { background: #1e293b; color: #94a3b8; border: 0;
                           border-bottom: 1px solid #334155; padding: 10px;
                           font-size: 12px; font-weight: 700; }
    QTableWidget::item { padding: 10px; color: #e2e8f0; }
"""
