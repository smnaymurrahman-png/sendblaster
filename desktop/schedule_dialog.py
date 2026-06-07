"""
A small dialog to pick when a campaign should run.

Returns the chosen time as a "YYYY-MM-DD HH:MM:SS" string (the app's local
time) via get_value(), or None if cancelled. The campaign auto-runs at that
time as long as the app is open.
"""

from PySide6.QtCore import QDateTime, Qt
from PySide6.QtWidgets import (
    QDateTimeEdit,
    QDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)


class ScheduleDialog(QDialog):
    def __init__(self, parent, campaign):
        super().__init__(parent)
        self.setWindowTitle(f"Schedule Campaign {campaign['number']}")
        self.resize(380, 200)
        self._value = None

        layout = QVBoxLayout(self)
        layout.setSpacing(8)

        info = QLabel(
            f"Campaign {campaign['number']} ({campaign['recipients']} recipients) "
            "will send automatically at the time you pick — as long as the app is "
            "open and logged in."
        )
        info.setObjectName("note")
        info.setWordWrap(True)

        self.picker = QDateTimeEdit()
        self.picker.setCalendarPopup(True)
        self.picker.setDisplayFormat("dd MMM yyyy  hh:mm AP")
        self.picker.setDateTime(QDateTime.currentDateTime().addSecs(3600))  # +1 hour
        self.picker.setMinimumDateTime(QDateTime.currentDateTime())

        layout.addWidget(info)
        layout.addSpacing(4)
        layout.addWidget(QLabel("Run at:"))
        layout.addWidget(self.picker)
        layout.addStretch()

        row = QHBoxLayout()
        row.addStretch()
        cancel = QPushButton("Cancel")
        cancel.setObjectName("ghost")
        cancel.clicked.connect(self.reject)
        ok = QPushButton("Schedule")
        ok.setObjectName("primary")
        ok.clicked.connect(self._accept)
        row.addWidget(cancel)
        row.addWidget(ok)
        layout.addLayout(row)

        self.setStyleSheet(_STYLE)

    def _accept(self):
        self._value = self.picker.dateTime().toString("yyyy-MM-dd HH:mm:ss")
        self.accept()

    def get_value(self):
        return self._value


_STYLE = """
    QDialog { background: #0f172a; color: #e2e8f0;
              font-family: -apple-system, "Segoe UI", Roboto, sans-serif; }
    QLabel { color: #cbd5e1; font-size: 13px; }
    #note { color: #94a3b8; font-size: 13px; }
    QDateTimeEdit { background: #1e293b; border: 1px solid #475569; border-radius: 8px;
                    padding: 9px 12px; color: #e2e8f0; font-size: 14px; }
    #primary { background: #4f46e5; color: #fff; border: 0; border-radius: 8px;
               padding: 10px 18px; font-size: 13px; font-weight: 700; }
    #ghost { background: transparent; color: #cbd5e1; border: 1px solid #475569;
             border-radius: 8px; padding: 10px 16px; font-size: 13px; }
"""
