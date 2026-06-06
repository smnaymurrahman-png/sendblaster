"""
TECMS Desktop App — Phase 3, Step 1.

The smallest possible window. Right now this only proves that Python +
PySide6 work on this machine and that a window opens. No login, no server
talk yet — those come in the next steps.
"""

import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QLabel, QMainWindow


class MainWindow(QMainWindow):
    """The single app window the team member will eventually log in to."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("TECMS — Desktop App")
        self.resize(520, 360)

        # A friendly placeholder message, centred in the window.
        message = QLabel("TECMS Desktop App\n\nIt works! 🎉\n\n(Login comes next.)")
        message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setCentralWidget(message)


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    # Hand control to Qt; the app runs until the window is closed.
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
