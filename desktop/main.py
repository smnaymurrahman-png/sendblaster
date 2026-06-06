"""
TECMS Desktop App — entry point.

Shows the login screen first. After a successful login it remembers the
login token and switches to the home screen. Logging out returns to login.
"""

import sys

from PySide6.QtWidgets import QApplication, QMainWindow, QStackedWidget

from home_window import HomeWindow
from login_window import LoginWindow


class MainWindow(QMainWindow):
    """Holds the screens and switches between login and home."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("TECMS — Desktop App")
        self.resize(520, 560)

        self.token = None
        self.home = None

        # A stack lets us flip between login and home in the same window.
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.login = LoginWindow()
        self.login.logged_in.connect(self._on_logged_in)
        self.stack.addWidget(self.login)

    def _on_logged_in(self, token, user):
        self.token = token  # kept for later phases (sending requests to the server)

        self.home = HomeWindow(user)
        self.home.logged_out.connect(self._on_logged_out)
        self.stack.addWidget(self.home)
        self.stack.setCurrentWidget(self.home)

    def _on_logged_out(self):
        self.token = None
        self.stack.setCurrentWidget(self.login)
        self.login.reset()
        if self.home is not None:
            self.stack.removeWidget(self.home)
            self.home.deleteLater()
            self.home = None


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
