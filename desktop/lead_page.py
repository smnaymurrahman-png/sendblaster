"""
Email List page — light design (from sendblaster-user-app.jsx).

Today's recipients. CSV upload with required Full Name, Email, Address,
Gender (+ optional Phone). Stat cards, a search box, and the recipients
table with a gender pill. Cleared automatically when the access code expires.
"""

import csv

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
from worker import ApiWorker

MAX_LEADS = 1000

HEADER_ALIASES = {
    "full_name": ["full name", "fullname", "full_name", "name"],
    "email": ["email", "email address", "email_address", "e-mail", "mail"],
    "address": ["address", "location"],
    "gender": ["gender", "sex"],
    "phone": ["phone", "phone number", "phone_number", "mobile", "contact"],
}
REQUIRED = ["full_name", "email", "address", "gender"]


def _map_headers(fieldnames):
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
    leads, errors = [], []
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            return [], ["The file is empty or not a CSV."]
        mapping, missing = _map_headers(reader.fieldnames)
        if missing:
            pretty = ", ".join(m.replace("_", " ").title() for m in missing)
            return [], [f"Missing required column(s): {pretty}"]
        for line_no, raw in enumerate(reader, start=2):
            record = {f: (raw.get(c) or "").strip() for f, c in mapping.items()}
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
        self.setObjectName("lightPage")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._token = token
        self._worker = None
        self._all = []  # cached leads for search filtering
        self._build_ui()
        self.setStyleSheet(theme.LEADS_STYLE)
        self.refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        head = QHBoxLayout()
        hcol = QVBoxLayout()
        hcol.setSpacing(4)
        title = QLabel("Email List")
        title.setObjectName("pageTitle")
        sub = QLabel("Today's recipients. Required: name, email, address, gender. "
                     "Cleared automatically at code expiry.")
        sub.setObjectName("pageSub")
        sub.setWordWrap(True)
        hcol.addWidget(title)
        hcol.addWidget(sub)
        head.addLayout(hcol, 1)
        self.upload_btn = QPushButton("⬆ Upload CSV")
        self.upload_btn.setObjectName("primary")
        self.upload_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.upload_btn.clicked.connect(self._pick_file)
        head.addWidget(self.upload_btn, alignment=Qt.AlignmentFlag.AlignTop)
        layout.addLayout(head)

        stats = QHBoxLayout()
        stats.setSpacing(16)
        self.stat_loaded = self._stat(stats, "LEADS LOADED", "≣")
        self.stat_valid = self._stat(stats, "VALID RECORDS", "✓", "statValueGreen")
        self.stat_missing = self._stat(stats, "MISSING FIELDS", "!", "statValueRed")
        layout.addLayout(stats)

        self.message = QLabel("")
        self.message.setObjectName("msg")
        self.message.setWordWrap(True)
        self.message.hide()
        layout.addWidget(self.message)

        panel = QFrame()
        panel.setObjectName("panel")
        pv = QVBoxLayout(panel)
        pv.setContentsMargins(0, 0, 0, 6)
        bar = QHBoxLayout()
        bar.setContentsMargins(14, 12, 14, 10)
        self.search = QLineEdit()
        self.search.setObjectName("search")
        self.search.setPlaceholderText("🔍   Search by name or email…")
        self.search.textChanged.connect(self._filter)
        flt = QPushButton("Filter ▾")
        flt.setObjectName("ghost")
        bar.addWidget(self.search, 1)
        bar.addWidget(flt)
        pv.addLayout(bar)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(
            ["#", "Full Name", "Email", "Address", "Gender", "Phone"])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setDefaultSectionSize(48)
        h = self.table.horizontalHeader()
        h.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        h.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        h.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        h.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        h.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        h.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(0, 48)
        self.table.setColumnWidth(1, 160)
        self.table.setColumnWidth(4, 100)
        self.table.setColumnWidth(5, 140)
        pv.addWidget(self.table)
        layout.addWidget(panel, 1)

    def _stat(self, parent, label, icon, value_obj="statValue2"):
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
        val.setObjectName(value_obj)
        v.addWidget(ic)
        v.addSpacing(6)
        v.addWidget(lab)
        v.addWidget(val)
        parent.addWidget(card)
        return val

    def _gender_cell(self, gender):
        cell = QWidget()
        lay = QHBoxLayout(cell)
        lay.setContentsMargins(8, 4, 8, 4)
        pill = QLabel(gender or "—")
        pill.setObjectName("pillSky" if (gender or "").lower().startswith("m") else "pillBrand")
        lay.addWidget(pill)
        lay.addStretch()
        return cell

    # ── Load + search ───────────────────────────────────────────────────
    def refresh(self):
        self._worker = ApiWorker(api_client.get_leads, self._token)
        self._worker.done.connect(self._fill)
        self._worker.start()

    def _fill(self, ok, data):
        if not ok:
            self._show_message(data.get("message", "Could not load the list."), ok=False)
            return
        self._all = data.get("leads", [])
        count = len(self._all)
        self.stat_loaded.setText(f"{count:,}")
        self.stat_valid.setText(f"{count:,}")
        self.stat_missing.setText("0")
        self._render(self._all)

    def _render(self, leads):
        self.table.setRowCount(len(leads))
        for row, lead in enumerate(leads):
            self.table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
            self.table.setItem(row, 1, QTableWidgetItem(lead.get("full_name", "")))
            self.table.setItem(row, 2, QTableWidgetItem(lead.get("email", "")))
            self.table.setItem(row, 3, QTableWidgetItem(lead.get("address", "")))
            self.table.setCellWidget(row, 4, self._gender_cell(lead.get("gender", "")))
            self.table.setItem(row, 5, QTableWidgetItem(lead.get("phone") or "—"))

    def _filter(self, text):
        text = text.strip().lower()
        if not text:
            self._render(self._all)
            return
        filtered = [
            l for l in self._all
            if text in (l.get("full_name", "") or "").lower()
            or text in (l.get("email", "") or "").lower()
        ]
        self._render(filtered)

    # ── Upload ──────────────────────────────────────────────────────────
    def _pick_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Choose an email list", "", "CSV files (*.csv);;All files (*)")
        if not path:
            return
        leads, errors = parse_lead_file(path)
        if errors:
            self._show_message("Could not read the file:\n• " + "\n• ".join(errors[:6]), ok=False)
            return
        if not leads:
            self._show_message("That file had no recipients in it.", ok=False)
            return
        if len(leads) > MAX_LEADS:
            self._show_message(
                f"That file has {len(leads)} recipients — the limit is {MAX_LEADS}.", ok=False)
            return
        self.upload_btn.setDisabled(True)
        self.upload_btn.setText("Uploading…")
        self._worker = ApiWorker(api_client.upload_leads, self._token, leads)
        self._worker.done.connect(self._after_upload)
        self._worker.start()

    def _after_upload(self, ok, data):
        self.upload_btn.setDisabled(False)
        self.upload_btn.setText("⬆ Upload CSV")
        self._show_message(data.get("message", "Saved." if ok else "Upload failed."), ok=ok)
        if ok:
            self.refresh()

    def _show_message(self, text, ok):
        self.message.setText(text)
        self.message.setProperty("state", "ok" if ok else "err")
        self.message.style().unpolish(self.message)
        self.message.style().polish(self.message)
        self.message.show()
