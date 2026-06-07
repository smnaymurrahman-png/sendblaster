"""
Campaigns page — build campaigns 1–10.

Each campaign covers a 100-person slice of the uploaded list (1–100,
101–200, …) and is sent from one chosen sender account using the saved
email body. This screen lets the user assign a sender to each campaign and
see whether it's ready. (Actual sending + scheduling come in the next steps.)
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

import api_client
from worker import ApiWorker


class CampaignPage(QWidget):
    def __init__(self, token):
        super().__init__()
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._token = token
        self._worker = None
        self._senders = []
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(8)

        title = QLabel("Campaigns")
        title.setObjectName("h1")
        subtitle = QLabel(
            "Each campaign sends to 100 people from your list, from one sender, "
            "using your saved email body. Personalized — one email per person."
        )
        subtitle.setObjectName("sub")
        subtitle.setWordWrap(True)

        self.summary = QLabel("")
        self.summary.setObjectName("count")

        self.warning = QLabel("")
        self.warning.setObjectName("warn")
        self.warning.setWordWrap(True)
        self.warning.hide()

        # Scrollable list of campaign cards.
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.cards_host = QWidget()
        self.cards_host.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.cards_layout = QVBoxLayout(self.cards_host)
        self.cards_layout.setContentsMargins(0, 0, 0, 0)
        self.cards_layout.setSpacing(10)
        self.cards_layout.addStretch()
        self.scroll.setWidget(self.cards_host)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(self.summary)
        layout.addWidget(self.warning)
        layout.addSpacing(4)
        layout.addWidget(self.scroll, 1)

        self.setStyleSheet(_STYLE)

    # ── Load ────────────────────────────────────────────────────────────
    def refresh(self):
        self._worker = ApiWorker(api_client.get_campaigns, self._token)
        self._worker.done.connect(self._render)
        self._worker.start()

    def _clear_cards(self):
        while self.cards_layout.count() > 1:  # keep the trailing stretch
            item = self.cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def _render(self, ok, data):
        if not ok:
            self.warning.setText(data.get("message", "Could not load campaigns."))
            self.warning.show()
            return

        self._senders = data.get("senders", [])
        total = data.get("total_leads", 0)
        campaigns = data.get("campaigns", [])

        self.summary.setText(
            f"{total} recipient(s) · {len(campaigns)} campaign(s) · "
            f"{len(self._senders)} sender(s)"
        )

        # Show any blocking gaps in plain language.
        problems = []
        if total == 0:
            problems.append("Upload an email list (Email List) to create campaigns.")
        if not self._senders:
            problems.append("Upload at least one sender (Email SMTP).")
        if not data.get("has_body"):
            problems.append("Write your message (Email Body).")
        if problems:
            self.warning.setText("To get campaigns ready:\n• " + "\n• ".join(problems))
            self.warning.show()
        else:
            self.warning.hide()

        self._clear_cards()
        for c in campaigns:
            self.cards_layout.insertWidget(self.cards_layout.count() - 1, self._card(c))

    # ── One campaign card ───────────────────────────────────────────────
    def _card(self, c):
        card = QFrame()
        card.setObjectName("card")
        row = QHBoxLayout(card)
        row.setContentsMargins(16, 14, 16, 14)
        row.setSpacing(14)

        left = QVBoxLayout()
        left.setSpacing(2)
        name = QLabel(f"Campaign {c['number']}")
        name.setObjectName("cName")
        people = QLabel(
            f"People {c['lead_start']}–{c['lead_end']}  ·  {c['recipients']} recipients"
        )
        people.setObjectName("cMeta")
        left.addWidget(name)
        left.addWidget(people)

        # Sender picker.
        picker = QComboBox()
        picker.setFixedWidth(220)
        picker.addItem("— choose sender —", None)
        for s in self._senders:
            picker.addItem(s["email"], s["id"])
        # Select the saved sender without firing the change handler.
        if c.get("smtp_account_id"):
            idx = picker.findData(c["smtp_account_id"])
            if idx >= 0:
                picker.blockSignals(True)
                picker.setCurrentIndex(idx)
                picker.blockSignals(False)
        picker.currentIndexChanged.connect(
            lambda _=0, num=c["number"], box=picker: self._assign(num, box)
        )

        status = QLabel("Ready" if c.get("ready") else "Draft")
        status.setObjectName("ready" if c.get("ready") else "draft")
        status.setFixedWidth(70)
        status.setAlignment(Qt.AlignmentFlag.AlignCenter)

        row.addLayout(left, 1)
        row.addWidget(picker)
        row.addWidget(status)
        return card

    def _assign(self, number, box):
        sender_id = box.currentData()
        self._worker = ApiWorker(
            api_client.set_campaign_sender, self._token, number, sender_id
        )
        self._worker.done.connect(lambda ok, data: self.refresh())
        self._worker.start()


_STYLE = """
    QWidget { background: #0f172a; color: #e2e8f0;
              font-family: -apple-system, "Segoe UI", Roboto, sans-serif; }
    #h1 { font-size: 22px; font-weight: 700; }
    #sub { color: #94a3b8; font-size: 13px; }
    #count { color: #94a3b8; font-size: 13px; font-weight: 600; }
    #warn { background: #422006; border: 1px solid #92400e; color: #fde68a;
            font-size: 13px; padding: 10px; border-radius: 8px; }
    #card { background: #1e293b; border: 1px solid #334155; border-radius: 10px; }
    #cName { font-size: 15px; font-weight: 700; color: #e2e8f0; }
    #cMeta { font-size: 12px; color: #94a3b8; }
    QComboBox { background: #0f172a; border: 1px solid #475569; border-radius: 8px;
                padding: 7px 10px; color: #e2e8f0; }
    #ready { background: #14532d; color: #bbf7d0; border-radius: 14px;
             padding: 5px; font-size: 12px; font-weight: 700; }
    #draft { background: #334155; color: #cbd5e1; border-radius: 14px;
             padding: 5px; font-size: 12px; font-weight: 700; }
    QScrollArea { background: transparent; }
"""
