"""
The send progress window.

Opens when a campaign is run. Shows a live log ("would send to …"), a
progress bar, and a running tally. While Test Mode is on, a clear banner
reminds the user nothing is actually being emailed.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
)

from sending_engine import SendWorker


class SendDialog(QDialog):
    def __init__(self, parent, token, campaign, test_mode=True):
        super().__init__(parent)
        self._campaign = campaign
        self._sent = self._skipped = self._failed = 0

        self.setWindowTitle(f"Campaign {campaign['number']} — {'Test run' if test_mode else 'Sending'}")
        self.resize(520, 460)

        layout = QVBoxLayout(self)
        layout.setSpacing(8)

        if test_mode:
            banner = QLabel("🧪  TEST MODE — nothing is actually emailed.")
            banner.setObjectName("banner")
            layout.addWidget(banner)

        info = QLabel(
            f"Campaign {campaign['number']} · people {campaign['lead_start']}–"
            f"{campaign['lead_end']} · sender {campaign.get('sender_email', '?')}"
        )
        info.setObjectName("info")
        info.setWordWrap(True)

        self.bar = QProgressBar()
        self.bar.setValue(0)

        self.tally = QLabel("Starting…")
        self.tally.setObjectName("tally")

        self.log = QTextEdit()
        self.log.setReadOnly(True)

        self.close_btn = QPushButton("Cancel")
        self.close_btn.clicked.connect(self._on_close)
        row = QHBoxLayout()
        row.addStretch()
        row.addWidget(self.close_btn)

        layout.addWidget(info)
        layout.addWidget(self.bar)
        layout.addWidget(self.tally)
        layout.addWidget(self.log, 1)
        layout.addLayout(row)

        self.setStyleSheet(_STYLE)

        # Start the engine.
        self._worker = SendWorker(token, campaign, test_mode=test_mode)
        self._worker.started.connect(self._on_started)
        self._worker.progress.connect(self._on_progress)
        self._worker.finished.connect(self._on_finished)
        self._worker.start()

    def _on_started(self, total):
        self._total = total
        self.bar.setMaximum(max(total, 1))
        self.tally.setText(f"0 of {total}")

    def _on_progress(self, index, email, status):
        self.bar.setValue(index)
        if status.startswith("skipped"):
            self._skipped += 1
        elif status.startswith("failed") or "error" in status:
            self._failed += 1
        else:  # "would send ✓" (test) or "sent ✓" (live)
            self._sent += 1
        self.log.append(f"[{index}] {email} — {status}")
        self.tally.setText(
            f"{index} of {self._total}   ·   {self._sent} ok · "
            f"{self._skipped} skipped · {self._failed} failed"
        )

    def _on_finished(self, summary):
        if summary.get("error"):
            self.log.append("\n⛔ " + summary["error"])
            self.tally.setText("Stopped.")
        else:
            kind = "would be sent" if summary.get("test") else "sent"
            self.tally.setText(
                f"Done. {summary['sent']} {kind} · "
                f"{summary['skipped']} skipped (duplicates) · {summary['failed']} failed."
            )
            self.log.append("\n✅ Finished.")
        self.close_btn.setText("Close")

    def _on_close(self):
        if self._worker.isRunning():
            self._worker.stop()
            self._worker.wait(2000)
        self.accept()

    def closeEvent(self, event):
        if self._worker.isRunning():
            self._worker.stop()
            self._worker.wait(2000)
        super().closeEvent(event)


_STYLE = """
    QDialog { background: #0f172a; color: #e2e8f0;
              font-family: -apple-system, "Segoe UI", Roboto, sans-serif; }
    QLabel { color: #cbd5e1; font-size: 13px; }
    #banner { background: #422006; border: 1px solid #92400e; color: #fde68a;
              font-weight: 700; padding: 8px 10px; border-radius: 8px; }
    #info { color: #94a3b8; font-size: 12px; }
    #tally { font-weight: 700; color: #e2e8f0; }
    QTextEdit { background: #1e293b; border: 1px solid #334155; border-radius: 8px;
                color: #cbd5e1; font-size: 12px; }
    QProgressBar { background: #1e293b; border: 1px solid #334155; border-radius: 6px;
                   text-align: center; color: #e2e8f0; }
    QProgressBar::chunk { background: #4f46e5; border-radius: 6px; }
    QPushButton { background: #4f46e5; color: #fff; border: 0; border-radius: 8px;
                  padding: 9px 18px; font-size: 13px; font-weight: 700; }
"""
