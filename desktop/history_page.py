"""
History page — light design (from sendblaster-user-app.jsx). NEW feature.

A permanent record of completed (live) campaign sends, with totals and an
Export to CSV.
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
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

import api_client
import theme
from worker import ApiWorker


class HistoryPage(QWidget):
    def __init__(self, token):
        super().__init__()
        self.setObjectName("lightPage")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._token = token
        self._worker = None
        self._runs = []
        self._build_ui()
        self.setStyleSheet(theme.HISTORY_STYLE)
        self.refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        head = QHBoxLayout()
        hcol = QVBoxLayout()
        hcol.setSpacing(4)
        title = QLabel("History")
        title.setObjectName("pageTitle")
        sub = QLabel("A permanent record of completed campaigns and totals.")
        sub.setObjectName("pageSub")
        hcol.addWidget(title)
        hcol.addWidget(sub)
        head.addLayout(hcol, 1)
        self.export_btn = QPushButton("⬇ Export CSV")
        self.export_btn.setObjectName("ghost")
        self.export_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.export_btn.clicked.connect(self._export)
        head.addWidget(self.export_btn, alignment=Qt.AlignmentFlag.AlignTop)
        layout.addLayout(head)

        stats = QHBoxLayout()
        stats.setSpacing(16)
        self.stat_sent = self._stat(stats, "TOTAL EMAIL SENT", "📤")
        self.stat_completed = self._stat(stats, "COMPLETED CAMPAIGNS", "✓")
        self.stat_rate = self._stat(stats, "AVG. SUCCESS RATE", "📈", "statValueGreen")
        layout.addLayout(stats)

        self.message = QLabel("")
        self.message.setObjectName("msg")
        self.message.hide()
        layout.addWidget(self.message)

        panel = QFrame()
        panel.setObjectName("panel")
        pv = QVBoxLayout(panel)
        pv.setContentsMargins(0, 0, 0, 6)
        ph = QHBoxLayout()
        ph.setContentsMargins(18, 15, 18, 10)
        t = QLabel("Completed Campaigns")
        t.setObjectName("cardTitle")
        ph.addWidget(t)
        ph.addStretch()
        pv.addLayout(ph)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(
            ["Range", "Account", "Sent", "Failed", "Date", "Success"])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setDefaultSectionSize(48)
        h = self.table.horizontalHeader()
        h.setStretchLastSection(False)
        h.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        h.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        h.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        h.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        h.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        h.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(0, 120)
        self.table.setColumnWidth(2, 90)
        self.table.setColumnWidth(3, 90)
        self.table.setColumnWidth(4, 120)
        self.table.setColumnWidth(5, 110)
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

    def _pill(self, text):
        cell = QWidget()
        lay = QHBoxLayout(cell)
        lay.setContentsMargins(8, 4, 8, 4)
        pill = QLabel(text)
        pill.setObjectName("pillGreen")
        lay.addWidget(pill)
        lay.addStretch()
        return cell

    def refresh(self):
        self._worker = ApiWorker(api_client.get_history, self._token)
        self._worker.done.connect(self._fill)
        self._worker.start()

    def _fill(self, ok, data):
        if not ok:
            return
        self.stat_sent.setText(f"{data.get('total_sent', 0):,}")
        self.stat_completed.setText(str(data.get("completed", 0)))
        self.stat_rate.setText(f"{data.get('avg_success', 0)}%")
        self._runs = data.get("runs", [])
        self.table.setRowCount(len(self._runs))
        for i, r in enumerate(self._runs):
            self.table.setItem(i, 0, QTableWidgetItem(r.get("range", "")))
            self.table.setItem(i, 1, QTableWidgetItem(r.get("account_email") or "—"))
            self.table.setItem(i, 2, QTableWidgetItem(str(r.get("sent_count", 0))))
            failed = QTableWidgetItem(str(r.get("failed_count", 0)))
            self.table.setItem(i, 3, failed)
            self.table.setItem(i, 4, QTableWidgetItem(r.get("date", "")))
            self.table.setCellWidget(i, 5, self._pill(r.get("success", "—")))

    def _export(self):
        if not self._runs:
            self._flash("Nothing to export yet.", False)
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Export history", "sendblaster-history.csv", "CSV files (*.csv)")
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["Range", "Account", "Sent", "Failed", "Date", "Success"])
            for r in self._runs:
                w.writerow([r.get("range"), r.get("account_email"), r.get("sent_count"),
                            r.get("failed_count"), r.get("date"), r.get("success")])
        self._flash(f"Exported to {path}", True)

    def _flash(self, text, ok):
        self.message.setText(text)
        self.message.setProperty("state", "ok" if ok else "err")
        self.message.style().unpolish(self.message)
        self.message.style().polish(self.message)
        self.message.show()
