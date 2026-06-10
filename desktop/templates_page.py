"""
Templates page — light design (from sendblaster-user-app.jsx). NEW feature.

Saved, reusable email templates. Upload an HTML/TXT template or save one from
the Email Body page. Each row has an Edit button that opens it in Email Body.
"""

import os

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

import api_client
import theme
from worker import ApiWorker


class TemplatesPage(QWidget):
    edit_requested = Signal(dict)  # emitted when "Edit" is clicked

    def __init__(self, token):
        super().__init__()
        self.setObjectName("lightPage")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._token = token
        self._worker = None
        self._build_ui()
        self.setStyleSheet(theme.TEMPLATES_STYLE)
        self.refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        head = QHBoxLayout()
        hcol = QVBoxLayout()
        hcol.setSpacing(4)
        title = QLabel("Templates")
        title.setObjectName("pageTitle")
        sub = QLabel("Saved email templates you can reuse across campaigns.")
        sub.setObjectName("pageSub")
        hcol.addWidget(title)
        hcol.addWidget(sub)
        head.addLayout(hcol, 1)
        up = QPushButton("+ Upload Template (HTML / TXT)")
        up.setObjectName("primary")
        up.setCursor(Qt.CursorShape.PointingHandCursor)
        up.clicked.connect(self._upload)
        head.addWidget(up, alignment=Qt.AlignmentFlag.AlignTop)
        layout.addLayout(head)

        self.message = QLabel("")
        self.message.setObjectName("msg")
        self.message.hide()
        layout.addWidget(self.message)

        panel = QFrame()
        panel.setObjectName("panel")
        pv = QVBoxLayout(panel)
        pv.setContentsMargins(0, 0, 0, 6)
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(
            ["Template Name", "Format", "Used In", "Updated", "Action", ""])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setDefaultSectionSize(52)
        h = self.table.horizontalHeader()
        h.setStretchLastSection(False)
        h.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for col in (1, 2, 3, 4, 5):
            h.setSectionResizeMode(col, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(1, 100)
        self.table.setColumnWidth(2, 110)
        self.table.setColumnWidth(3, 110)
        self.table.setColumnWidth(4, 86)
        self.table.setColumnWidth(5, 100)
        pv.addWidget(self.table)
        layout.addWidget(panel, 1)

    # ── Load ────────────────────────────────────────────────────────────
    def refresh(self):
        self._worker = ApiWorker(api_client.get_templates, self._token)
        self._worker.done.connect(self._fill)
        self._worker.start()

    def _fill(self, ok, data):
        if not ok:
            self._flash(data.get("message", "Could not load templates."), False)
            return
        templates = data.get("templates", [])
        self.table.setRowCount(len(templates))
        for row, tpl in enumerate(templates):
            # name with icon
            name_cell = QWidget()
            nl = QHBoxLayout(name_cell)
            nl.setContentsMargins(8, 6, 8, 6)
            nl.setSpacing(10)
            icon = QLabel("❏")
            icon.setObjectName("tplIcon")
            icon.setFixedSize(30, 30)
            icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
            name = QLabel(tpl.get("name", ""))
            name.setObjectName("tplName")
            nl.addWidget(icon)
            nl.addWidget(name)
            nl.addStretch()
            self.table.setCellWidget(row, 0, name_cell)

            fmt = (tpl.get("format") or "html").upper()
            self.table.setCellWidget(row, 1, self._pill(fmt, "pillBrand" if fmt == "HTML" else "pillText"))
            self.table.setItem(row, 2, QTableWidgetItem("—"))
            self.table.setItem(row, 3, QTableWidgetItem(tpl.get("updated_at", "")))

            edit = QPushButton("Edit")
            edit.setObjectName("soft")
            edit.setFixedSize(62, 30)
            edit.setCursor(Qt.CursorShape.PointingHandCursor)
            edit.clicked.connect(lambda _=False, t=tpl: self.edit_requested.emit(t))
            self.table.setCellWidget(row, 4, self._btn_cell(edit))

            delete = QPushButton("Delete")
            delete.setObjectName("remove")
            delete.setFixedSize(72, 30)
            delete.setCursor(Qt.CursorShape.PointingHandCursor)
            delete.clicked.connect(lambda _=False, i=tpl["id"]: self._delete(i))
            self.table.setCellWidget(row, 5, self._btn_cell(delete))

    def _btn_cell(self, button):
        cell = QWidget()
        lay = QHBoxLayout(cell)
        lay.setContentsMargins(6, 5, 8, 5)
        lay.addWidget(button)
        return cell

    def _pill(self, text, obj):
        cell = QWidget()
        lay = QHBoxLayout(cell)
        lay.setContentsMargins(8, 4, 8, 4)
        pill = QLabel(text)
        pill.setObjectName(obj)
        lay.addWidget(pill)
        lay.addStretch()
        return cell

    # ── Actions ─────────────────────────────────────────────────────────
    def _upload(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Choose a template", "", "Templates (*.html *.htm *.txt);;All files (*)")
        if not path:
            return
        with open(path, encoding="utf-8", errors="replace") as f:
            body = f.read()
        fmt = "text" if path.lower().endswith(".txt") else "html"
        name = os.path.splitext(os.path.basename(path))[0]
        self._worker = ApiWorker(
            api_client.save_template, self._token, {"name": name, "format": fmt, "body": body})
        self._worker.done.connect(self._after_change)
        self._worker.start()

    def _delete(self, template_id):
        self._worker = ApiWorker(api_client.delete_template, self._token, template_id)
        self._worker.done.connect(self._after_change)
        self._worker.start()

    def _after_change(self, ok, data):
        self._flash(data.get("message", "Done." if ok else "Failed."), ok)
        if ok:
            self.refresh()

    def _flash(self, text, ok):
        self.message.setText(text)
        self.message.setProperty("state", "ok" if ok else "err")
        self.message.style().unpolish(self.message)
        self.message.style().polish(self.message)
        self.message.show()
