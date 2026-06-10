"""
Subjects page — light design (from sendblaster-user-app.jsx). NEW feature.

Saved subject lines, each with a generated reference code (SUB-001). Left:
a "New Subject" form. Right: the subject list. Subjects can use merge fields.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

import api_client
import theme
from worker import ApiWorker


class SubjectsPage(QWidget):
    def __init__(self, token):
        super().__init__()
        self.setObjectName("lightPage")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._token = token
        self._worker = None
        self._build_ui()
        self.setStyleSheet(theme.SUBJECTS_STYLE)
        self.refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        hcol = QVBoxLayout()
        hcol.setSpacing(4)
        title = QLabel("Subjects")
        title.setObjectName("pageTitle")
        sub = QLabel("Saved subject lines, each with a reference code for campaigns.")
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
        cols.addWidget(self._new_panel(), 2)
        cols.addWidget(self._list_panel(), 3)
        layout.addLayout(cols, 1)

    def _new_panel(self):
        panel = QFrame()
        panel.setObjectName("panel")
        v = QVBoxLayout(panel)
        v.setContentsMargins(18, 16, 18, 18)
        v.setSpacing(8)
        t = QLabel("New Subject")
        t.setObjectName("cardTitle")
        v.addWidget(t)
        v.addSpacing(6)

        v.addWidget(self._label("Subject name"))
        self.name_in = QLineEdit()
        self.name_in.setPlaceholderText("e.g. Spring Promo")
        v.addWidget(self.name_in)
        v.addSpacing(8)

        v.addWidget(self._label("Subject line"))
        self.line_in = QLineEdit()
        self.line_in.setPlaceholderText("A special message for you, {full_name}")
        self.line_in.returnPressed.connect(self._add)
        v.addWidget(self.line_in)
        hint = QLabel("You can use merge variables here too.")
        hint.setObjectName("fieldHint")
        v.addWidget(hint)
        v.addSpacing(10)

        self.add_btn = QPushButton("+ Add Subject")
        self.add_btn.setObjectName("primary")
        self.add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_btn.clicked.connect(self._add)
        v.addWidget(self.add_btn)
        v.addStretch()
        return panel

    def _list_panel(self):
        panel = QFrame()
        panel.setObjectName("panel")
        v = QVBoxLayout(panel)
        v.setContentsMargins(0, 0, 0, 6)
        head = QHBoxLayout()
        head.setContentsMargins(18, 15, 18, 12)
        t = QLabel("Subject List")
        t.setObjectName("cardTitle")
        head.addWidget(t)
        head.addStretch()
        v.addLayout(head)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Code", "Name", "Subject Line", ""])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setDefaultSectionSize(48)
        h = self.table.horizontalHeader()
        h.setStretchLastSection(False)
        h.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        h.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        h.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        h.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(0, 90)
        self.table.setColumnWidth(1, 140)
        self.table.setColumnWidth(3, 104)
        v.addWidget(self.table)
        return panel

    def _label(self, text):
        lab = QLabel(text)
        lab.setObjectName("fieldLabel")
        return lab

    def _cell(self, text, obj):
        cell = QWidget()
        lay = QHBoxLayout(cell)
        lay.setContentsMargins(8, 4, 8, 4)
        lab = QLabel(text)
        lab.setObjectName(obj)
        lay.addWidget(lab)
        lay.addStretch()
        return cell

    # ── Load + actions ──────────────────────────────────────────────────
    def refresh(self):
        self._worker = ApiWorker(api_client.get_subjects, self._token)
        self._worker.done.connect(self._fill)
        self._worker.start()

    def _fill(self, ok, data):
        if not ok:
            self._flash(data.get("message", "Could not load subjects."), False)
            return
        subjects = data.get("subjects", [])
        self.table.setRowCount(len(subjects))
        for row, s in enumerate(subjects):
            self.table.setCellWidget(row, 0, self._cell(s.get("code", ""), "codeText"))
            self.table.setCellWidget(row, 1, self._cell(s.get("name", ""), "subName"))
            self.table.setItem(row, 2, QTableWidgetItem(s.get("line", "")))
            delete = QPushButton("Delete")
            delete.setObjectName("remove")
            delete.setFixedSize(72, 30)
            delete.setCursor(Qt.CursorShape.PointingHandCursor)
            delete.clicked.connect(lambda _=False, i=s["id"]: self._delete(i))
            cell = QWidget()
            cl = QHBoxLayout(cell)
            cl.setContentsMargins(6, 5, 8, 5)
            cl.addWidget(delete)
            self.table.setCellWidget(row, 3, cell)

    def _add(self):
        name = self.name_in.text().strip()
        line = self.line_in.text().strip()
        if not name or not line:
            self._flash("Enter a subject name and line.", False)
            return
        self._worker = ApiWorker(api_client.create_subject, self._token, name, line)
        self._worker.done.connect(self._after_add)
        self._worker.start()

    def _after_add(self, ok, data):
        self._flash(data.get("message", "Added." if ok else "Could not add."), ok)
        if ok:
            self.name_in.clear()
            self.line_in.clear()
            self.refresh()

    def _delete(self, subject_id):
        self._worker = ApiWorker(api_client.delete_subject, self._token, subject_id)
        self._worker.done.connect(lambda ok, data: self.refresh())
        self._worker.start()

    def _flash(self, text, ok):
        self.message.setText(text)
        self.message.setProperty("state", "ok" if ok else "err")
        self.message.style().unpolish(self.message)
        self.message.style().polish(self.message)
        self.message.show()
