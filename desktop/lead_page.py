"""
Email List page — upload and view the recipients ("leads") for campaigns.

The team member picks a CSV file. Required columns: Full Name, Email,
Address, Gender. Phone is optional. Column names are matched flexibly
(case-insensitive, common variants), and the address may contain commas
because the file is parsed as a proper CSV.
"""

import csv

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

import api_client
from worker import ApiWorker

MAX_LEADS = 1000

# How each required/optional field may appear in the CSV header.
HEADER_ALIASES = {
    "full_name": ["full name", "fullname", "full_name", "name"],
    "email": ["email", "email address", "email_address", "e-mail", "mail"],
    "address": ["address", "location"],
    "gender": ["gender", "sex"],
    "phone": ["phone", "phone number", "phone_number", "mobile", "contact"],
}
REQUIRED = ["full_name", "email", "address", "gender"]


def _map_headers(fieldnames):
    """Map our field names to the actual CSV column names. Returns (mapping, missing)."""
    normalized = {(name or "").strip().lower(): name for name in fieldnames}
    mapping = {}
    for field, aliases in HEADER_ALIASES.items():
        for alias in aliases:
            if alias in normalized:
                mapping[field] = normalized[alias]
                break
    missing = [f for f in REQUIRED if f not in mapping]
    return mapping, missing


def parse_lead_file(path):
    """
    Read a CSV of recipients. Returns (leads, errors).
    """
    leads = []
    errors = []
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            return [], ["The file is empty or not a CSV."]

        mapping, missing = _map_headers(reader.fieldnames)
        if missing:
            pretty = ", ".join(m.replace("_", " ").title() for m in missing)
            return [], [f"Missing required column(s): {pretty}"]

        for line_no, raw in enumerate(reader, start=2):  # row 1 is the header
            record = {field: (raw.get(col) or "").strip() for field, col in mapping.items()}
            blanks = [f.replace("_", " ").title() for f in REQUIRED if not record.get(f)]
            if blanks:
                errors.append(f"Row {line_no}: missing {', '.join(blanks)}")
                continue
            record.setdefault("phone", record.get("phone", ""))
            leads.append(record)
    return leads, errors


class EmailListPage(QWidget):
    def __init__(self, token):
        super().__init__()
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._token = token
        self._worker = None
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(8)

        title = QLabel("Email List")
        title.setObjectName("h1")
        subtitle = QLabel(
            "The people your campaigns send to. Required: Full Name, Email, "
            "Address, Gender. Phone optional. The list clears tonight."
        )
        subtitle.setObjectName("sub")
        subtitle.setWordWrap(True)

        toolbar = QHBoxLayout()
        self.upload_btn = QPushButton("⬆  Upload CSV")
        self.upload_btn.setObjectName("primary")
        self.upload_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.upload_btn.clicked.connect(self._pick_file)

        self.count_label = QLabel("")
        self.count_label.setObjectName("count")

        toolbar.addWidget(self.upload_btn)
        toolbar.addStretch()
        toolbar.addWidget(self.count_label)

        hint = QLabel("Columns: Full Name, Email, Address, Gender, Phone (optional)")
        hint.setObjectName("hint")

        self.message = QLabel("")
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        self.message.hide()

        self.columns = ["Full Name", "Email", "Address", "Gender", "Phone"]
        self.table = QTableWidget(0, len(self.columns))
        self.table.setHorizontalHeaderLabels(self.columns)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(6)
        layout.addLayout(toolbar)
        layout.addWidget(hint)
        layout.addWidget(self.message)
        layout.addSpacing(4)
        layout.addWidget(self.table)

        self.setStyleSheet(_STYLE)

    # ── Loading the current list ────────────────────────────────────────
    def refresh(self):
        self._run(api_client.get_leads, self._token, on_done=self._fill_table)

    def _fill_table(self, ok, data):
        if not ok:
            self._show_message(data.get("message", "Could not load the list."), ok=False)
            return
        leads = data.get("leads", [])
        self.table.setRowCount(len(leads))
        for row, lead in enumerate(leads):
            values = [
                lead.get("full_name", ""),
                lead.get("email", ""),
                lead.get("address", ""),
                lead.get("gender", ""),
                lead.get("phone") or "—",
            ]
            for col, value in enumerate(values):
                self.table.setItem(row, col, QTableWidgetItem(value))
        self.count_label.setText(f"{len(leads)} / {MAX_LEADS} recipients")

    # ── Uploading a file ────────────────────────────────────────────────
    def _pick_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Choose an email list", "", "CSV files (*.csv);;All files (*)"
        )
        if not path:
            return

        leads, errors = parse_lead_file(path)

        if errors:
            self._show_message(
                "Could not read the file:\n• " + "\n• ".join(errors[:6]), ok=False
            )
            return
        if not leads:
            self._show_message("That file had no recipients in it.", ok=False)
            return
        if len(leads) > MAX_LEADS:
            self._show_message(
                f"That file has {len(leads)} recipients — the limit is {MAX_LEADS}.",
                ok=False,
            )
            return

        self._set_busy(True)
        self._run(api_client.upload_leads, self._token, leads, on_done=self._after_upload)

    def _after_upload(self, ok, data):
        self._set_busy(False)
        self._show_message(
            data.get("message", "Saved." if ok else "Upload failed."), ok=ok
        )
        if ok:
            self.refresh()

    # ── Helpers ─────────────────────────────────────────────────────────
    def _run(self, fn, *args, on_done):
        self._worker = ApiWorker(fn, *args)
        self._worker.done.connect(on_done)
        self._worker.start()

    def _set_busy(self, busy):
        self.upload_btn.setDisabled(busy)
        self.upload_btn.setText("Uploading…" if busy else "⬆  Upload CSV")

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
    #primary { background: #4f46e5; color: #fff; border: 0; border-radius: 8px;
               padding: 10px 16px; font-size: 13px; font-weight: 700; }
    #primary:disabled { background: #3730a3; color: #c7d2fe; }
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
