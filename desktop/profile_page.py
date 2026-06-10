"""
Profile page — light design (from sendblaster-user-app.jsx). NEW feature.

Left: profile details (name, email) + Save. Right: change password.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

import api_client
import theme
from worker import ApiWorker


class ProfilePage(QWidget):
    def __init__(self, token, user=None):
        super().__init__()
        self.setObjectName("lightPage")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._token = token
        self._user = user or {}
        self._worker = None
        self._build_ui()
        self.setStyleSheet(theme.PROFILE_STYLE)
        self.refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        hcol = QVBoxLayout()
        hcol.setSpacing(4)
        title = QLabel("Profile Settings")
        title.setObjectName("pageTitle")
        sub = QLabel("Manage your account details.")
        sub.setObjectName("pageSub")
        hcol.addWidget(title)
        hcol.addWidget(sub)
        layout.addLayout(hcol)

        self.message = QLabel("")
        self.message.setObjectName("msg")
        self.message.hide()
        layout.addWidget(self.message)

        cols = QHBoxLayout()
        cols.setSpacing(16)
        cols.addWidget(self._details_card(), 1)
        cols.addWidget(self._password_card(), 1)
        cols.addStretch()
        layout.addLayout(cols)
        layout.addStretch()

    def _details_card(self):
        card = QFrame()
        card.setObjectName("panel")
        v = QVBoxLayout(card)
        v.setContentsMargins(20, 18, 20, 18)
        v.setSpacing(10)

        row = QHBoxLayout()
        row.setSpacing(16)
        self.avatar = QLabel("U")
        self.avatar.setObjectName("bigAvatar")
        self.avatar.setFixedSize(60, 60)
        self.avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        who = QVBoxLayout()
        who.setSpacing(4)
        self.name_lbl = QLabel("")
        self.name_lbl.setObjectName("profName")
        self.role_pill = QLabel("")
        self.role_pill.setObjectName("pillBrand")
        who.addWidget(self.name_lbl)
        who.addWidget(self.role_pill, alignment=Qt.AlignmentFlag.AlignLeft)
        row.addWidget(self.avatar)
        row.addLayout(who)
        row.addStretch()
        v.addLayout(row)
        v.addSpacing(8)

        v.addWidget(self._label("Profile name"))
        self.name_in = QLineEdit()
        v.addWidget(self.name_in)
        v.addSpacing(6)
        v.addWidget(self._label("Email address"))
        self.email_in = QLineEdit()
        v.addWidget(self.email_in)
        v.addSpacing(10)
        save = QPushButton("Save Changes")
        save.setObjectName("primary")
        save.setCursor(Qt.CursorShape.PointingHandCursor)
        save.clicked.connect(self._save_details)
        v.addWidget(save, alignment=Qt.AlignmentFlag.AlignLeft)
        v.addStretch()
        return card

    def _password_card(self):
        card = QFrame()
        card.setObjectName("panel")
        v = QVBoxLayout(card)
        v.setContentsMargins(20, 18, 20, 18)
        v.setSpacing(10)
        t = QLabel("Change Password")
        t.setObjectName("cardTitle")
        v.addWidget(t)
        v.addSpacing(6)

        v.addWidget(self._label("Current password"))
        self.cur_pw = self._pw_field()
        v.addWidget(self.cur_pw)
        v.addSpacing(6)
        v.addWidget(self._label("New password"))
        self.new_pw = self._pw_field("At least 8 characters")
        v.addWidget(self.new_pw)
        v.addSpacing(6)
        v.addWidget(self._label("Confirm new password"))
        self.conf_pw = self._pw_field("Re-enter new password")
        v.addWidget(self.conf_pw)
        v.addSpacing(10)
        upd = QPushButton("Update Password")
        upd.setObjectName("soft")
        upd.setCursor(Qt.CursorShape.PointingHandCursor)
        upd.clicked.connect(self._change_pw)
        v.addWidget(upd, alignment=Qt.AlignmentFlag.AlignLeft)
        v.addStretch()
        return card

    def _label(self, text):
        lab = QLabel(text)
        lab.setObjectName("fieldLabel")
        return lab

    def _pw_field(self, placeholder=""):
        f = QLineEdit()
        f.setEchoMode(QLineEdit.EchoMode.Password)
        f.setPlaceholderText(placeholder)
        return f

    # ── Load / save ─────────────────────────────────────────────────────
    def refresh(self):
        self._worker = ApiWorker(api_client.get_profile, self._token)
        self._worker.done.connect(self._fill)
        self._worker.start()

    def _fill(self, ok, data):
        if not ok:
            return
        name = data.get("name", "")
        self.name_in.setText(name)
        self.email_in.setText(data.get("email", ""))
        self.name_lbl.setText(name)
        self.role_pill.setText((data.get("role", "") or "").title())
        self.avatar.setText((name[:1] or "U").upper())

    def _save_details(self):
        name = self.name_in.text().strip()
        email = self.email_in.text().strip()
        if not name or not email:
            self._flash("Name and email are required.", False)
            return
        self._worker = ApiWorker(api_client.update_profile, self._token, name, email)
        self._worker.done.connect(self._after_details)
        self._worker.start()

    def _after_details(self, ok, data):
        self._flash(data.get("message", "Saved." if ok else "Could not save."), ok)
        if ok:
            self.refresh()

    def _change_pw(self):
        cur, new, conf = self.cur_pw.text(), self.new_pw.text(), self.conf_pw.text()
        if not cur or not new:
            self._flash("Fill in your current and new password.", False)
            return
        if new != conf:
            self._flash("The new passwords do not match.", False)
            return
        if len(new) < 8:
            self._flash("New password must be at least 8 characters.", False)
            return
        self._worker = ApiWorker(api_client.change_password, self._token, cur, new)
        self._worker.done.connect(self._after_pw)
        self._worker.start()

    def _after_pw(self, ok, data):
        self._flash(data.get("message", "Password updated." if ok else "Could not update."), ok)
        if ok:
            self.cur_pw.clear()
            self.new_pw.clear()
            self.conf_pw.clear()

    def _flash(self, text, ok):
        self.message.setText(text)
        self.message.setProperty("state", "ok" if ok else "err")
        self.message.style().unpolish(self.message)
        self.message.style().polish(self.message)
        self.message.show()
