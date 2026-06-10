"""
SendBlaster Desktop App — entry point.

Shows the login screen first. After a successful login it remembers the
login token and switches to the home screen. Logging out returns to login.
"""

import sys

from PySide6.QtWidgets import QApplication, QMainWindow, QStackedWidget

import theme
from app_window import AppWindow
from login_window import LoginWindow


class MainWindow(QMainWindow):
    """Holds the screens and switches between login and home."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("SendBlaster — Desktop App")
        self.resize(1200, 780)

        self.token = None
        self.app_view = None

        # A stack lets us flip between login and the main app in one window.
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.login = LoginWindow()
        self.login.logged_in.connect(self._on_logged_in)
        self.stack.addWidget(self.login)

    def _on_logged_in(self, token, user):
        self.token = token  # used for all server requests after login

        self.app_view = AppWindow(token, user)
        self.app_view.logged_out.connect(self._on_logged_out)
        self.stack.addWidget(self.app_view)
        self.stack.setCurrentWidget(self.app_view)

    def _on_logged_out(self):
        self.token = None
        self.stack.setCurrentWidget(self.login)
        self.login.reset()
        if self.app_view is not None:
            self.stack.removeWidget(self.app_view)
            self.app_view.deleteLater()
            self.app_view = None


def main():
    app = QApplication(sys.argv)
    # Base styles + light popups (menus/dropdowns escape per-page styling).
    app.setStyleSheet(theme.STYLE + theme.POPUP_LIGHT)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
