"""
Dashboard — a plain-language snapshot of today: how many emails have been
sent, how many recipients and senders are loaded, and the campaign status.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

import api_client
from worker import ApiWorker


class DashboardPage(QWidget):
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
        layout.setSpacing(10)

        title = QLabel("Dashboard")
        title.setObjectName("h1")
        subtitle = QLabel("Today at a glance.")
        subtitle.setObjectName("sub")

        # A grid of stat cards.
        self.grid = QGridLayout()
        self.grid.setSpacing(14)
        self._cards = {}
        specs = [
            ("emails_sent", "Emails sent", "tileCyan", 0, 0),
            ("emails_failed", "Failed", "tilePink", 0, 1),
            ("recipients", "Recipients", "tileBlue", 0, 2),
            ("campaigns_sent", "Campaigns sent", "tileGreen", 1, 0),
            ("campaigns_total", "Campaigns total", "tilePurple", 1, 1),
            ("senders", "Senders", "tileOrange", 1, 2),
        ]
        for key, label, tile, r, c in specs:
            card, value = self._stat_card(label, tile)
            self._cards[key] = value
            self.grid.addWidget(card, r, c)

        self.status = QLabel("")
        self.status.setObjectName("status")
        self.status.setWordWrap(True)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(6)
        layout.addLayout(self.grid)
        layout.addSpacing(8)
        layout.addWidget(self.status)
        layout.addStretch()

        # styling comes from the shared global theme (see theme.py)

    def _stat_card(self, label, tile="statcard"):
        card = QFrame()
        card.setObjectName(tile)
        v = QVBoxLayout(card)
        v.setContentsMargins(18, 16, 18, 16)
        value = QLabel("—")
        value.setObjectName("statvalue")
        name = QLabel(label)
        name.setObjectName("statname")
        v.addWidget(value)
        v.addWidget(name)
        return card, value

    def refresh(self):
        self._worker = ApiWorker(api_client.get_dashboard, self._token)
        self._worker.done.connect(self._render)
        self._worker.start()

    def _render(self, ok, data):
        if not ok:
            self.status.setText(data.get("message", "Could not load the dashboard."))
            return
        for key, label in self._cards.items():
            label.setText(str(data.get(key, 0)))

        # A friendly one-line readiness note.
        ready = data.get("senders") and data.get("recipients") and data.get("has_body")
        if ready:
            self.status.setText("✅ Everything's ready — you can run campaigns.")
            self.status.setProperty("state", "ok")
        else:
            missing = []
            if not data.get("recipients"):
                missing.append("an email list")
            if not data.get("senders"):
                missing.append("a sender")
            if not data.get("has_body"):
                missing.append("a message")
            self.status.setText("Still needed before sending: " + ", ".join(missing) + ".")
            self.status.setProperty("state", "warn")
        self.status.style().unpolish(self.status)
        self.status.style().polish(self.status)
