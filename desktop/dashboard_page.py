"""
Dashboard — light design (from sendblaster-user-app.jsx).

A greeting header, three stat cards, a "Sending Activity" panel (weekly bar
chart) and a "Leads Status" panel (progress bars). Real numbers come from
GET /api/dashboard; the weekly chart is illustrative until we track daily
history.
"""

from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

import api_client
import theme
from worker import ApiWorker


class DashboardPage(QWidget):
    def __init__(self, token, name=""):
        super().__init__()
        self.setObjectName("dashPage")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._token = token
        self._name = (name or "there").split()[0] if name else "there"
        self._worker = None
        self._stat_values = {}
        self._lead_rows = {}
        self._build_ui()
        self.setStyleSheet(theme.DASH_STYLE)
        self.refresh()

    def _greeting(self):
        h = datetime.now().hour
        part = "morning" if h < 12 else "afternoon" if h < 18 else "evening"
        return f"Good {part}, {self._name}"

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        # Header
        head = QHBoxLayout()
        hcol = QVBoxLayout()
        hcol.setSpacing(4)
        title = QLabel(self._greeting())
        title.setObjectName("pageTitle")
        today = datetime.now().strftime("%A, %B %d")
        sub = QLabel(f"{today} · Your access code is active until 11:59 PM.")
        sub.setObjectName("pageSub")
        hcol.addWidget(title)
        hcol.addWidget(sub)
        head.addLayout(hcol)
        head.addStretch()
        wk = QPushButton("This Week  ▾")
        wk.setObjectName("wkBtn")
        head.addWidget(wk, alignment=Qt.AlignmentFlag.AlignTop)
        layout.addLayout(head)

        # Stat cards
        stats = QHBoxLayout()
        stats.setSpacing(16)
        for key, label, icon in [
            ("emails_sent", "TOTAL SENT EMAIL", "📤"),
            ("campaigns_total", "ACTIVE CAMPAIGNS", "◈"),
            ("recipients", "LEADS IN SYSTEM", "≣"),
        ]:
            stats.addWidget(self._stat_card(key, label, icon))
        layout.addLayout(stats)

        # Two panels: Sending Activity (wider) + Leads Status
        panels = QHBoxLayout()
        panels.setSpacing(16)
        panels.addWidget(self._activity_panel(), 3)
        panels.addWidget(self._leads_panel(), 2)
        layout.addLayout(panels)
        layout.addStretch()

    def _stat_card(self, key, label, icon):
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
        val.setObjectName("statValue2")
        self._stat_values[key] = val
        v.addWidget(ic)
        v.addSpacing(6)
        v.addWidget(lab)
        v.addWidget(val)
        return card

    def _activity_panel(self):
        panel = QFrame()
        panel.setObjectName("panel")
        v = QVBoxLayout(panel)
        v.setContentsMargins(20, 18, 20, 18)
        head = QHBoxLayout()
        t = QLabel("Sending Activity")
        t.setObjectName("panelTitle")
        pill = QLabel("Last 7 days")
        pill.setObjectName("pill7")
        head.addWidget(t)
        head.addStretch()
        head.addWidget(pill)
        v.addLayout(head)
        v.addSpacing(16)

        chart = QHBoxLayout()
        chart.setSpacing(12)
        data = [("Mon", 60), ("Tue", 85), ("Wed", 45), ("Thu", 95),
                ("Fri", 70), ("Sat", 100), ("Sun", 38)]
        for day, pct in data:
            col = QVBoxLayout()
            col.setSpacing(8)
            col.addStretch()
            bar = QFrame()
            bar.setObjectName("bar")
            bar.setFixedHeight(int(pct / 100 * 150))
            bar.setMaximumWidth(34)
            day_lab = QLabel(day)
            day_lab.setObjectName("barDay")
            day_lab.setAlignment(Qt.AlignmentFlag.AlignCenter)
            col.addWidget(bar)
            col.addWidget(day_lab)
            chart.addLayout(col)
        v.addLayout(chart)
        return panel

    def _leads_panel(self):
        panel = QFrame()
        panel.setObjectName("panel")
        v = QVBoxLayout(panel)
        v.setContentsMargins(20, 18, 20, 18)
        v.setSpacing(0)
        t = QLabel("Leads Status")
        t.setObjectName("panelTitle")
        v.addWidget(t)
        v.addSpacing(14)

        for key, label, color in [
            ("total", "Total in list", theme.L_INK),
            ("sent", "Sent", theme.L_GREEN),
            ("pending", "Pending", theme.L_AMBER),
            ("skipped", "Skipped (duplicate)", theme.L_RED),
        ]:
            row = QVBoxLayout()
            row.setSpacing(6)
            top = QHBoxLayout()
            lab = QLabel(label)
            lab.setObjectName("lsLabel")
            val = QLabel("—")
            val.setStyleSheet(
                f"color:{color}; font-family:{theme.L_DISPLAY}; font-weight:700; font-size:14px;"
            )
            top.addWidget(lab)
            top.addStretch()
            top.addWidget(val)
            bar = QProgressBar()
            bar.setTextVisible(False)
            bar.setRange(0, 100)
            bar.setValue(0)
            bar.setFixedHeight(6)
            bar.setStyleSheet(
                f"QProgressBar{{background:{theme.L_INSET};border:0;border-radius:999px;}}"
                f"QProgressBar::chunk{{background:{color};border-radius:999px;}}"
            )
            self._lead_rows[key] = (val, bar)
            row.addLayout(top)
            row.addWidget(bar)
            container = QWidget()
            container.setLayout(row)
            v.addWidget(container)
            v.addSpacing(8)
        v.addStretch()
        return panel

    def refresh(self):
        self._worker = ApiWorker(api_client.get_dashboard, self._token)
        self._worker.done.connect(self._render)
        self._worker.start()

    def _render(self, ok, data):
        if not ok:
            return
        self._stat_values["emails_sent"].setText(f"{data.get('emails_sent', 0):,}")
        self._stat_values["campaigns_total"].setText(str(data.get("campaigns_total", 0)))
        self._stat_values["recipients"].setText(f"{data.get('recipients', 0):,}")

        total = data.get("recipients", 0)
        sent = data.get("emails_sent", 0)
        pending = max(0, total - sent)
        values = {"total": total, "sent": sent, "pending": pending, "skipped": 0}
        for key, (val, bar) in self._lead_rows.items():
            v = values[key]
            val.setText(f"{v:,}")
            bar.setValue(int(v / total * 100) if total else 0)
