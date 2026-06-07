"""
"Send a real test email" dialog.

Lets the user pick one sender and one recipient address and send a single
REAL email — using the saved email body (personalized with sample values).
This is the safe way to confirm a sender actually works (correct App
Password, provider reachable) before any bulk send.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
)

import api_client
from sending_engine import TestSendWorker, UNSUBSCRIBE_TEXT, personalize

# Sample values used to fill merge fields for the test message.
SAMPLE_LEAD = {
    "full_name": "Test Recipient",
    "address": "123 Test Street",
    "gender": "N/A",
    "phone": "0000000000",
}


class TestSendDialog(QDialog):
    def __init__(self, parent, token, user_email=""):
        super().__init__(parent)
        self._token = token
        self._worker = None

        self.setWindowTitle("Send a real test email")
        self.resize(460, 280)

        layout = QVBoxLayout(self)
        layout.setSpacing(8)

        note = QLabel(
            "This sends ONE real email so you can check a sender works. "
            "Use your own address."
        )
        note.setObjectName("note")
        note.setWordWrap(True)

        layout.addWidget(note)
        layout.addSpacing(4)

        layout.addWidget(QLabel("Send from (sender)"))
        self.sender_box = QComboBox()
        layout.addWidget(self.sender_box)

        layout.addWidget(QLabel("Send to (your email)"))
        self.to_in = QLineEdit()
        self.to_in.setText(user_email)
        self.to_in.setPlaceholderText("you@example.com")
        layout.addWidget(self.to_in)

        self.result = QLabel("")
        self.result.setObjectName("result")
        self.result.setWordWrap(True)
        self.result.hide()
        layout.addWidget(self.result)

        layout.addStretch()

        row = QHBoxLayout()
        row.addStretch()
        self.cancel_btn = QPushButton("Close")
        self.cancel_btn.setObjectName("ghost")
        self.cancel_btn.clicked.connect(self.reject)
        self.send_btn = QPushButton("Send test email")
        self.send_btn.setObjectName("primary")
        self.send_btn.clicked.connect(self._send)
        row.addWidget(self.cancel_btn)
        row.addWidget(self.send_btn)
        layout.addLayout(row)

        self.setStyleSheet(_STYLE)

        self._load_senders_and_body()

    def _load_senders_and_body(self):
        ok, data = api_client.get_smtp(self._token)
        self._senders = data.get("accounts", []) if ok else []
        for sender in self._senders:
            self.sender_box.addItem(sender["email"], sender["id"])
        if not self._senders:
            self._show("Add a sender first (Email SMTP).", ok=False)
            self.send_btn.setEnabled(False)

        ok, body = api_client.get_email_body(self._token)
        self._body = body if ok else {}

    def _send(self):
        to_email = self.to_in.text().strip()
        sender_id = self.sender_box.currentData()
        if not to_email or sender_id is None:
            self._show("Choose a sender and enter a recipient.", ok=False)
            return

        # Build the message from the saved body, personalized with samples.
        sample = dict(SAMPLE_LEAD, email=to_email)
        subject = personalize(self._body.get("subject", "") or "TECMS test email", sample)
        is_html = (self._body.get("format", "html") == "html")
        body_text = personalize(self._body.get("body", "") or
                                "This is a test email from TECMS. Sending works!", sample)
        if self._body.get("include_unsubscribe", True):
            if is_html:
                body_text += f"<hr><p>{UNSUBSCRIBE_TEXT}</p>"
            else:
                body_text += "\n\n" + UNSUBSCRIBE_TEXT

        self.send_btn.setEnabled(False)
        self.send_btn.setText("Sending…")
        self._show("Sending… this can take a few seconds.", ok=True)

        self._worker = TestSendWorker(
            self._token, sender_id, to_email, subject, body_text, is_html,
            pdf_filename=self._body.get("pdf_filename"),
        )
        self._worker.done.connect(self._on_done)
        self._worker.start()

    def _on_done(self, ok, message):
        self.send_btn.setEnabled(True)
        self.send_btn.setText("Send test email")
        self._show(("✅ " if ok else "⛔ ") + message, ok=ok)

    def _show(self, text, ok):
        self.result.setText(text)
        self.result.setProperty("state", "ok" if ok else "err")
        self.result.style().unpolish(self.result)
        self.result.style().polish(self.result)
        self.result.show()


_STYLE = """
    QDialog { background: #0f172a; color: #e2e8f0;
              font-family: -apple-system, "Segoe UI", Roboto, sans-serif; }
    QLabel { color: #cbd5e1; font-size: 13px; }
    #note { color: #94a3b8; font-size: 13px; }
    QLineEdit, QComboBox { background: #1e293b; border: 1px solid #475569;
                           border-radius: 8px; padding: 9px 12px; color: #e2e8f0;
                           font-size: 14px; }
    #primary { background: #4f46e5; color: #fff; border: 0; border-radius: 8px;
               padding: 10px 18px; font-size: 13px; font-weight: 700; }
    #primary:disabled { background: #3730a3; color: #c7d2fe; }
    #ghost { background: transparent; color: #cbd5e1; border: 1px solid #475569;
             border-radius: 8px; padding: 10px 16px; font-size: 13px; }
    #result { font-size: 13px; font-weight: 600; padding: 10px; border-radius: 8px; }
    #result[state="ok"]  { background: #052e1a; color: #bbf7d0; }
    #result[state="err"] { background: #450a0a; color: #fecaca; }
"""
