"""
Campaigns page — light design (from sendblaster-user-app.jsx), expanded.

Create campaigns with a sending limit (1–350), an auto-suggested list range,
one or more templates, a subject, and one (locked-when-used) sender account;
send instantly or schedule. The list supports multi-select + run, edit and
delete; each campaign can be Test-run or sent live.
"""

from PySide6.QtCore import Qt, QDateTime
from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QDateTimeEdit,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMenu,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

import api_client
import theme
from send_dialog import SendDialog
from worker import ApiWorker

STATUS_PILL = {
    "draft": ("Draft", "pillNeutral"),
    "scheduled": ("Scheduled", "pillAmber"),
    "tested": ("Tested", "pillBrand"),
    "sent": ("Sent", "pillGreen"),
    "sending": ("Sending", "pillBrand"),
}


class CampaignPage(QWidget):
    def __init__(self, token):
        super().__init__()
        self.setObjectName("lightPage")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._token = token
        self._worker = None
        self._data = {}
        self._editing_id = None
        self._sel_templates = set()
        self._rows = {}     # campaign id -> row dict
        self._checks = {}   # campaign id -> QCheckBox
        self._build_ui()
        self.setStyleSheet(theme.CAMPAIGNS_STYLE)
        self.refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(14)

        head = QHBoxLayout()
        hcol = QVBoxLayout()
        hcol.setSpacing(4)
        title = QLabel("Campaigns")
        title.setObjectName("pageTitle")
        sub = QLabel("Set up, schedule and run your email campaigns.")
        sub.setObjectName("pageSub")
        hcol.addWidget(title)
        hcol.addWidget(sub)
        head.addLayout(hcol, 1)
        self.run_sel_btn = QPushButton("▶ Run selected")
        self.run_sel_btn.setObjectName("ghost")
        self.run_sel_btn.clicked.connect(self._run_selected)
        new_btn = QPushButton("+ New Campaign")
        new_btn.setObjectName("primary")
        new_btn.clicked.connect(self._open_new)
        for b in (self.run_sel_btn, new_btn):
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            head.addWidget(b, alignment=Qt.AlignmentFlag.AlignTop)
        layout.addLayout(head)

        self.warn = QLabel("")
        self.warn.setObjectName("warn")
        self.warn.setWordWrap(True)
        self.warn.hide()
        layout.addWidget(self.warn)

        self.message = QLabel("")
        self.message.setObjectName("msg")
        self.message.hide()
        layout.addWidget(self.message)

        layout.addWidget(self._setup_card())
        layout.addWidget(self._list_panel(), 1)

    # ── Setup form ──────────────────────────────────────────────────────
    def _setup_card(self):
        card = QFrame()
        card.setObjectName("setupCard")
        v = QVBoxLayout(card)
        v.setContentsMargins(20, 18, 20, 18)
        v.setSpacing(12)
        self.setup_title = QLabel("New Campaign Setup")
        self.setup_title.setObjectName("setupTitle")
        v.addWidget(self.setup_title)

        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(12)

        self.limit_in = QLineEdit()
        self.limit_in.setValidator(QIntValidator(1, 350))
        self.limit_in.textChanged.connect(self._update_range_note)
        grid.addLayout(self._field("Sending limit (1–350)", self.limit_in), 0, 0)

        self.start_in = QLineEdit()
        self.start_in.setValidator(QIntValidator(1, 1000000))
        self.start_in.textChanged.connect(self._update_range_note)
        start_box = self._field("Start from list #", self.start_in)
        self.range_note = QLabel("")
        self.range_note.setObjectName("rangeNote")
        start_box.addWidget(self.range_note)
        grid.addLayout(start_box, 0, 1)

        self.account_combo = QComboBox()
        grid.addLayout(self._field("Select account (one only)", self.account_combo), 0, 2)

        self.tpl_btn = QPushButton("Choose template(s)")
        self.tpl_btn.setObjectName("multiBtn")
        self.tpl_menu = QMenu(self.tpl_btn)
        self.tpl_btn.setMenu(self.tpl_menu)
        grid.addLayout(self._field("Choose template(s)", self.tpl_btn), 1, 0)

        self.subject_combo = QComboBox()
        grid.addLayout(self._field("Select subject", self.subject_combo), 1, 1)

        sched_box = QVBoxLayout()
        sched_box.setSpacing(7)
        self.sched_chk = QCheckBox("Schedule (otherwise sends when you run it)")
        self.sched_chk.stateChanged.connect(
            lambda: self.sched_dt.setEnabled(self.sched_chk.isChecked()))
        self.sched_dt = QDateTimeEdit(QDateTime.currentDateTime().addSecs(3600))
        self.sched_dt.setCalendarPopup(True)
        self.sched_dt.setDisplayFormat("dd MMM yyyy  hh:mm AP")
        self.sched_dt.setEnabled(False)
        sched_box.addWidget(self.sched_chk)
        sched_box.addWidget(self.sched_dt)
        grid.addLayout(sched_box, 1, 2)

        v.addLayout(grid)

        actions = QHBoxLayout()
        self.save_btn = QPushButton("Create Campaign")
        self.save_btn.setObjectName("primary")
        self.save_btn.clicked.connect(self._save)
        cancel = QPushButton("Cancel")
        cancel.setObjectName("ghost")
        cancel.clicked.connect(lambda: self.setup_card.hide())
        for b in (self.save_btn, cancel):
            b.setCursor(Qt.CursorShape.PointingHandCursor)
        actions.addWidget(self.save_btn)
        actions.addWidget(cancel)
        actions.addStretch()
        v.addLayout(actions)

        self.setup_card = card
        card.hide()
        return card

    def _field(self, label, widget):
        box = QVBoxLayout()
        box.setSpacing(7)
        lab = QLabel(label)
        lab.setObjectName("fieldLabel")
        box.addWidget(lab)
        box.addWidget(widget)
        return box

    def _list_panel(self):
        panel = QFrame()
        panel.setObjectName("panel")
        v = QVBoxLayout(panel)
        v.setContentsMargins(0, 0, 0, 6)
        head = QHBoxLayout()
        head.setContentsMargins(18, 14, 18, 10)
        t = QLabel("Campaign List")
        t.setObjectName("cardTitle")
        self.count_lab = QLabel("")
        self.count_lab.setObjectName("pageSub")
        head.addWidget(t)
        head.addStretch()
        head.addWidget(self.count_lab)
        v.addLayout(head)

        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels(
            ["", "#", "Range", "Recipients", "Account", "Subject", "Status", ""])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setDefaultSectionSize(50)
        h = self.table.horizontalHeader()
        h.setStretchLastSection(False)
        h.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        h.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        h.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        h.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        h.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        h.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        h.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)
        h.setSectionResizeMode(7, QHeaderView.ResizeMode.Fixed)
        for col, w in [(0, 40), (1, 44), (2, 110), (3, 100), (5, 120), (6, 110), (7, 60)]:
            self.table.setColumnWidth(col, w)
        v.addWidget(self.table)
        return panel

    # ── Load / render ───────────────────────────────────────────────────
    def refresh(self):
        self._worker = ApiWorker(api_client.get_campaigns, self._token)
        self._worker.done.connect(self._render)
        self._worker.start()

    def _render(self, ok, data):
        if not ok:
            self._flash(data.get("message", "Could not load campaigns."), False)
            return
        self._data = data
        problems = []
        if not data.get("total_leads"):
            problems.append("upload an email list")
        if not data.get("senders"):
            problems.append("add a sender (Email SMTP)")
        if not data.get("templates") and not data.get("has_body"):
            problems.append("write a message (Email Body) or save a template")
        if problems:
            self.warn.setText("Before creating campaigns: " + ", ".join(problems) + ".")
            self.warn.show()
        else:
            self.warn.hide()

        rows = data.get("campaigns", [])
        self._rows = {c["id"]: c for c in rows}
        self._checks = {}
        self.count_lab.setText(f"{len(rows)} campaign(s)")
        self.table.setRowCount(len(rows))
        for i, c in enumerate(rows):
            chk = QCheckBox()
            chk.setCursor(Qt.CursorShape.PointingHandCursor)
            self._checks[c["id"]] = chk
            self.table.setCellWidget(i, 0, self._wrap(chk))
            self.table.setItem(i, 1, QTableWidgetItem(str(c["number"])))
            self.table.setItem(i, 2, QTableWidgetItem(f"{c['lead_start']}–{c['lead_end']}"))
            self.table.setItem(i, 3, QTableWidgetItem(str(c["recipients"])))
            self.table.setItem(i, 4, QTableWidgetItem(c.get("sender_email") or "—"))
            self.table.setItem(i, 5, QTableWidgetItem(c.get("subject_code") or "—"))
            label, obj = STATUS_PILL.get(c.get("status"), ("Draft", "pillNeutral"))
            self.table.setCellWidget(i, 6, self._pill(label, obj))
            self.table.setCellWidget(i, 7, self._row_menu(c))

    def _wrap(self, widget):
        cell = QWidget()
        lay = QHBoxLayout(cell)
        lay.setContentsMargins(12, 0, 0, 0)
        lay.addWidget(widget)
        lay.addStretch()
        return cell

    def _pill(self, text, obj):
        cell = QWidget()
        lay = QHBoxLayout(cell)
        lay.setContentsMargins(8, 4, 8, 4)
        pill = QLabel(text)
        pill.setObjectName(obj)
        lay.addWidget(pill)
        lay.addStretch()
        return cell

    def _row_menu(self, c):
        btn = QPushButton("⋯")
        btn.setObjectName("rowMenu")
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        menu = QMenu(btn)
        menu.addAction("Test run", lambda: self._run(c, test=True))
        menu.addAction("Send live", lambda: self._run(c, test=False))
        menu.addSeparator()
        menu.addAction("Edit", lambda: self._open_edit(c))
        menu.addAction("Delete", lambda: self._delete(c["id"]))
        btn.setMenu(menu)
        cell = QWidget()
        lay = QHBoxLayout(cell)
        lay.setContentsMargins(4, 4, 10, 4)
        lay.addStretch()
        lay.addWidget(btn)
        return cell

    # ── Form open / populate ────────────────────────────────────────────
    def _open_new(self):
        self._editing_id = None
        self.setup_title.setText("New Campaign Setup")
        self.save_btn.setText("Create Campaign")
        self.limit_in.setText(str(min(self._data.get("max_limit", 350), 200)))
        self.start_in.setText(str(self._data.get("next_start", 1)))
        self._populate_options(current_account=None)
        self._sel_templates = set()
        self._refresh_tpl_btn()
        self.subject_combo.setCurrentIndex(0)
        self.sched_chk.setChecked(False)
        self._update_range_note()
        self.setup_card.show()

    def _open_edit(self, c):
        self._editing_id = c["id"]
        self.setup_title.setText(f"Edit Campaign {c['number']}")
        self.save_btn.setText("Update Campaign")
        self.limit_in.setText(str(c["email_limit"]))
        self.start_in.setText(str(c["lead_start"]))
        self._populate_options(current_account=c.get("smtp_account_id"))
        idx = self.account_combo.findData(c.get("smtp_account_id"))
        if idx >= 0:
            self.account_combo.setCurrentIndex(idx)
        self._sel_templates = set(c.get("template_ids") or [])
        self._refresh_tpl_btn()
        sidx = self.subject_combo.findData(c.get("subject_id"))
        self.subject_combo.setCurrentIndex(sidx if sidx >= 0 else 0)
        self.sched_chk.setChecked(c.get("status") == "scheduled")
        self._update_range_note()
        self.setup_card.show()

    def _populate_options(self, current_account):
        # Accounts: free senders (+ the current one when editing).
        self.account_combo.clear()
        self.account_combo.addItem("— choose account —", None)
        for s in self._data.get("senders", []):
            if s.get("locked") and s["id"] != current_account:
                continue
            self.account_combo.addItem(s["email"], s["id"])
        # Subjects.
        self.subject_combo.clear()
        self.subject_combo.addItem("— no subject —", None)
        for s in self._data.get("subjects", []):
            self.subject_combo.addItem(f"{s['code']} · {s['name']}", s["id"])
        # Templates menu (checkable).
        self.tpl_menu.clear()
        for t in self._data.get("templates", []):
            act = self.tpl_menu.addAction(t["name"])
            act.setCheckable(True)
            act.setChecked(t["id"] in self._sel_templates)
            act.toggled.connect(lambda on, i=t["id"]: self._toggle_tpl(i, on))

    def _toggle_tpl(self, tid, on):
        if on:
            self._sel_templates.add(tid)
        else:
            self._sel_templates.discard(tid)
        self._refresh_tpl_btn()

    def _refresh_tpl_btn(self):
        n = len(self._sel_templates)
        self.tpl_btn.setText("Choose template(s)" if n == 0
                             else f"{n} template{'s' if n > 1 else ''} selected")

    def _update_range_note(self):
        try:
            start = int(self.start_in.text() or 0)
            limit = int(self.limit_in.text() or 0)
        except ValueError:
            return
        total = self._data.get("total_leads", 0)
        end = min(start + limit - 1, total) if total else start + limit - 1
        self.range_note.setText(f"Range: {start}–{end}")

    # ── Save / delete ───────────────────────────────────────────────────
    def _save(self):
        try:
            limit = int(self.limit_in.text())
            start = int(self.start_in.text())
        except ValueError:
            self._flash("Enter a valid sending limit and start number.", False)
            return
        account = self.account_combo.currentData()
        if not account:
            self._flash("Choose a sender account.", False)
            return
        fields = {
            "email_limit": limit,
            "lead_start": start,
            "smtp_account_id": account,
            "subject_id": self.subject_combo.currentData(),
            "template_ids": list(self._sel_templates),
        }
        if self.sched_chk.isChecked():
            fields["scheduled_at"] = self.sched_dt.dateTime().toString("yyyy-MM-dd HH:mm:ss")

        fn = (api_client.update_campaign if self._editing_id else api_client.create_campaign)
        args = ((self._token, self._editing_id, fields) if self._editing_id
                else (self._token, fields))
        self._worker = ApiWorker(fn, *args)
        self._worker.done.connect(self._after_save)
        self._worker.start()

    def _after_save(self, ok, data):
        self._flash(data.get("message", "Saved." if ok else "Could not save."), ok)
        if ok:
            self.setup_card.hide()
            self.refresh()

    def _delete(self, campaign_id):
        self._worker = ApiWorker(api_client.delete_campaign, self._token, campaign_id)
        self._worker.done.connect(lambda ok, data: self.refresh())
        self._worker.start()

    # ── Run ─────────────────────────────────────────────────────────────
    def _run(self, c, test):
        if not test:
            reply = QMessageBox.question(
                self, "Send real emails?",
                f"Send {c['recipients']} REAL emails for Campaign {c['number']} "
                f"from {c.get('sender_email')}?\n\nThis cannot be undone.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No)
            if reply != QMessageBox.StandardButton.Yes:
                return
        SendDialog(self, self._token, c, test_mode=test).exec()
        self.refresh()

    def _run_selected(self):
        chosen = [self._rows[cid] for cid, chk in self._checks.items() if chk.isChecked()]
        if not chosen:
            self._flash("Tick one or more campaigns first.", False)
            return
        reply = QMessageBox.question(
            self, "Run selected campaigns?",
            f"Send {len(chosen)} campaign(s) LIVE now? This emails real recipients.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        if reply != QMessageBox.StandardButton.Yes:
            return
        for c in chosen:
            SendDialog(self, self._token, c, test_mode=False).exec()
        self.refresh()

    def _flash(self, text, ok):
        self.message.setText(text)
        self.message.setProperty("state", "ok" if ok else "err")
        self.message.style().unpolish(self.message)
        self.message.style().polish(self.message)
        self.message.show()
