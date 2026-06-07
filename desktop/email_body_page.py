"""
Email Body page — write the message that campaigns send.

Features:
  • Subject line
  • A simple formatting toolbar (bold / italic / underline / bullets)
  • HTML (rich) or Plain text mode
  • One-click personalization fields: {full_name}, {email}, {address},
    {gender}, {phone} — filled per person at send time
  • Load a template from an HTML or TXT file
  • Attach a PDF
  • Unsubscribe line (required) appended to every email
  • Preview: see the message with a sample person's details filled in
"""

import os

from PySide6.QtGui import QFont, QTextCharFormat, QTextListFormat
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

import api_client
from worker import ApiWorker

# Personalization fields shown as one-click buttons.
MERGE_FIELDS = [
    ("Full name", "{full_name}"),
    ("Email", "{email}"),
    ("Address", "{address}"),
    ("Gender", "{gender}"),
    ("Phone", "{phone}"),
]

# Example values used only for the Preview.
SAMPLE = {
    "{full_name}": "Rahim Uddin",
    "{email}": "rahim@example.com",
    "{address}": "House 12, Road 5, Dhaka",
    "{gender}": "Male",
    "{phone}": "01710000001",
}

UNSUBSCRIBE_TEXT = "You may unsubscribe to stop receiving our emails."


def fill_sample(text):
    """Replace merge fields with example values (for the preview)."""
    for token, value in SAMPLE.items():
        text = text.replace(token, value)
    return text


class EmailBodyPage(QWidget):
    def __init__(self, token):
        super().__init__()
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._token = token
        self._worker = None
        self._new_pdf_path = None   # a freshly chosen PDF to upload
        self._remove_pdf = False    # detach the existing PDF on save
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(8)

        title = QLabel("Email Body")
        title.setObjectName("h1")
        subtitle = QLabel(
            "Write the message your campaigns send. Use the personalize "
            "buttons to drop in each person's details."
        )
        subtitle.setObjectName("sub")
        subtitle.setWordWrap(True)

        # Subject.
        self.subject = QLineEdit()
        self.subject.setPlaceholderText("Subject line")

        # Format + formatting toolbar.
        bar = QHBoxLayout()
        self.format_box = QComboBox()
        self.format_box.addItem("HTML (rich text)", "html")
        self.format_box.addItem("Plain text", "text")
        self.format_box.currentIndexChanged.connect(self._format_changed)

        self.bold_btn = self._tool("B", self._toggle_bold, bold=True)
        self.italic_btn = self._tool("i", self._toggle_italic, italic=True)
        self.underline_btn = self._tool("U", self._toggle_underline, underline=True)
        self.bullet_btn = self._tool("• List", self._bullet)

        bar.addWidget(self.format_box)
        bar.addSpacing(10)
        bar.addWidget(self.bold_btn)
        bar.addWidget(self.italic_btn)
        bar.addWidget(self.underline_btn)
        bar.addWidget(self.bullet_btn)
        bar.addStretch()

        # Merge-field buttons.
        fields_row = QHBoxLayout()
        fields_row.addWidget(QLabel("Personalize:"))
        for label, token in MERGE_FIELDS:
            btn = QPushButton(label)
            btn.setObjectName("chip")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _=False, t=token: self._insert_field(t))
            fields_row.addWidget(btn)
        fields_row.addStretch()

        # The editor.
        self.editor = QTextEdit()
        self.editor.setPlaceholderText("Write your email here…")

        # File row: template + PDF.
        files_row = QHBoxLayout()
        self.template_btn = QPushButton("Load template (HTML/TXT)")
        self.template_btn.setObjectName("ghost")
        self.template_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.template_btn.clicked.connect(self._load_template)

        self.pdf_btn = QPushButton("Attach PDF")
        self.pdf_btn.setObjectName("ghost")
        self.pdf_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.pdf_btn.clicked.connect(self._attach_pdf)

        self.pdf_label = QLabel("No PDF attached")
        self.pdf_label.setObjectName("hint")

        self.pdf_remove = QPushButton("Remove")
        self.pdf_remove.setObjectName("link")
        self.pdf_remove.setCursor(Qt.CursorShape.PointingHandCursor)
        self.pdf_remove.clicked.connect(self._detach_pdf)
        self.pdf_remove.hide()

        files_row.addWidget(self.template_btn)
        files_row.addWidget(self.pdf_btn)
        files_row.addWidget(self.pdf_label)
        files_row.addWidget(self.pdf_remove)
        files_row.addStretch()

        # Unsubscribe.
        self.unsub = QCheckBox(f"Add unsubscribe line:  \"{UNSUBSCRIBE_TEXT}\"")
        self.unsub.setChecked(True)

        # Actions.
        actions = QHBoxLayout()
        self.save_btn = QPushButton("Save")
        self.save_btn.setObjectName("primary")
        self.save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.save_btn.clicked.connect(self._save)

        self.preview_btn = QPushButton("Preview (sample)")
        self.preview_btn.setObjectName("ghost")
        self.preview_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.preview_btn.clicked.connect(self._preview)

        self.message = QLabel("")
        self.message.setObjectName("message")
        self.message.hide()

        actions.addWidget(self.save_btn)
        actions.addWidget(self.preview_btn)
        actions.addWidget(self.message, 1)
        actions.addStretch()

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(4)
        layout.addWidget(QLabel("Subject"))
        layout.addWidget(self.subject)
        layout.addSpacing(4)
        layout.addLayout(bar)
        layout.addLayout(fields_row)
        layout.addWidget(self.editor, 1)
        layout.addLayout(files_row)
        layout.addWidget(self.unsub)
        layout.addSpacing(4)
        layout.addLayout(actions)

        self.setStyleSheet(_STYLE)

    # ── Formatting ──────────────────────────────────────────────────────
    def _tool(self, text, slot, bold=False, italic=False, underline=False):
        btn = QPushButton(text)
        btn.setObjectName("fmt")
        btn.setFixedWidth(56 if "List" in text else 34)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        font = btn.font()
        font.setBold(bold)
        font.setItalic(italic)
        font.setUnderline(underline)
        btn.setFont(font)
        btn.clicked.connect(slot)
        return btn

    def _merge(self, fmt):
        cursor = self.editor.textCursor()
        cursor.mergeCharFormat(fmt)
        self.editor.mergeCurrentCharFormat(fmt)
        self.editor.setFocus()

    def _toggle_bold(self):
        fmt = QTextCharFormat()
        is_bold = self.editor.fontWeight() > QFont.Weight.Normal
        fmt.setFontWeight(QFont.Weight.Normal if is_bold else QFont.Weight.Bold)
        self._merge(fmt)

    def _toggle_italic(self):
        fmt = QTextCharFormat()
        fmt.setFontItalic(not self.editor.fontItalic())
        self._merge(fmt)

    def _toggle_underline(self):
        fmt = QTextCharFormat()
        fmt.setFontUnderline(not self.editor.fontUnderline())
        self._merge(fmt)

    def _bullet(self):
        self.editor.textCursor().createList(QTextListFormat.Style.ListDisc)
        self.editor.setFocus()

    def _format_changed(self):
        rich = self.format_box.currentData() == "html"
        for btn in (self.bold_btn, self.italic_btn, self.underline_btn, self.bullet_btn):
            btn.setEnabled(rich)

    # ── Merge fields ────────────────────────────────────────────────────
    def _insert_field(self, token):
        self.editor.textCursor().insertText(token)
        self.editor.setFocus()

    # ── Template + PDF ──────────────────────────────────────────────────
    def _load_template(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Choose a template", "", "Templates (*.html *.htm *.txt);;All files (*)"
        )
        if not path:
            return
        with open(path, encoding="utf-8", errors="replace") as handle:
            content = handle.read()
        if path.lower().endswith(".txt"):
            self.format_box.setCurrentIndex(1)  # plain text
            self.editor.setPlainText(content)
        else:
            self.format_box.setCurrentIndex(0)  # html
            self.editor.setHtml(content)
        self._show_message(f"Loaded template: {os.path.basename(path)}", ok=True)

    def _attach_pdf(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Choose a PDF", "", "PDF files (*.pdf)"
        )
        if not path:
            return
        self._new_pdf_path = path
        self._remove_pdf = False
        self.pdf_label.setText("Attached: " + os.path.basename(path))
        self.pdf_remove.show()

    def _detach_pdf(self):
        self._new_pdf_path = None
        self._remove_pdf = True
        self.pdf_label.setText("No PDF attached")
        self.pdf_remove.hide()

    # ── Preview ─────────────────────────────────────────────────────────
    def _preview(self):
        is_html = self.format_box.currentData() == "html"
        body = self.editor.toHtml() if is_html else self.editor.toPlainText()
        body = fill_sample(body)

        dialog = QDialog(self)
        dialog.setWindowTitle("Preview — for Rahim Uddin")
        dialog.resize(560, 480)
        v = QVBoxLayout(dialog)
        subj = QLabel("Subject: " + fill_sample(self.subject.text()))
        subj.setStyleSheet("font-weight:700; padding:6px;")
        view = QTextEdit()
        view.setReadOnly(True)
        if is_html:
            extra = f"<hr><p style='color:#666'>{UNSUBSCRIBE_TEXT}</p>" if self.unsub.isChecked() else ""
            view.setHtml(body + extra)
        else:
            extra = "\n\n----\n" + UNSUBSCRIBE_TEXT if self.unsub.isChecked() else ""
            view.setPlainText(body + extra)
        v.addWidget(subj)
        v.addWidget(view)
        dialog.exec()

    # ── Load / Save ─────────────────────────────────────────────────────
    def refresh(self):
        self._worker = ApiWorker(api_client.get_email_body, self._token)
        self._worker.done.connect(self._fill)
        self._worker.start()

    def _fill(self, ok, data):
        if not ok:
            self._show_message(data.get("message", "Could not load the draft."), ok=False)
            return
        self.subject.setText(data.get("subject", ""))
        fmt = data.get("format", "html")
        self.format_box.setCurrentIndex(1 if fmt == "text" else 0)
        body = data.get("body", "") or ""
        if fmt == "text":
            self.editor.setPlainText(body)
        else:
            self.editor.setHtml(body)
        self.unsub.setChecked(bool(data.get("include_unsubscribe", True)))
        pdf = data.get("pdf_filename")
        if pdf:
            self.pdf_label.setText("Attached: " + pdf)
            self.pdf_remove.show()
        else:
            self.pdf_label.setText("No PDF attached")
            self.pdf_remove.hide()

    def _save(self):
        is_html = self.format_box.currentData() == "html"
        fields = {
            "subject": self.subject.text(),
            "body": self.editor.toHtml() if is_html else self.editor.toPlainText(),
            "format": "html" if is_html else "text",
            "include_unsubscribe": self.unsub.isChecked(),
        }
        self.save_btn.setDisabled(True)
        self.save_btn.setText("Saving…")
        self._worker = ApiWorker(
            api_client.save_email_body,
            self._token,
            fields,
            pdf_path=self._new_pdf_path,
            remove_pdf=self._remove_pdf,
        )
        self._worker.done.connect(self._after_save)
        self._worker.start()

    def _after_save(self, ok, data):
        self.save_btn.setDisabled(False)
        self.save_btn.setText("Save")
        self._show_message(data.get("message", "Saved." if ok else "Save failed."), ok=ok)
        if ok:
            self._new_pdf_path = None
            self._remove_pdf = False

    def _show_message(self, text, ok):
        self.message.setText(text)
        self.message.setProperty("state", "ok" if ok else "err")
        self.message.style().unpolish(self.message)
        self.message.style().polish(self.message)
        self.message.show()


_STYLE = """
    QWidget { background: #0f172a; color: #e2e8f0;
              font-family: -apple-system, "Segoe UI", Roboto, sans-serif; }
    #h1 { font-size: 22px; font-weight: 700; }
    #sub { color: #94a3b8; font-size: 13px; }
    #hint { color: #94a3b8; font-size: 12px; }
    QLabel { color: #cbd5e1; font-size: 13px; }
    QLineEdit, QTextEdit { background: #1e293b; border: 1px solid #475569;
                           border-radius: 8px; padding: 10px; font-size: 14px;
                           color: #e2e8f0; }
    QLineEdit:focus, QTextEdit:focus { border: 1px solid #6366f1; }
    QComboBox { background: #1e293b; border: 1px solid #475569; border-radius: 8px;
                padding: 7px 10px; color: #e2e8f0; }
    #fmt { background: #1e293b; color: #e2e8f0; border: 1px solid #475569;
           border-radius: 6px; padding: 6px; }
    #fmt:disabled { color: #475569; }
    #chip { background: #312e81; color: #c7d2fe; border: 0; border-radius: 14px;
            padding: 5px 12px; font-size: 12px; font-weight: 600; }
    #chip:hover { background: #3730a3; }
    #primary { background: #4f46e5; color: #fff; border: 0; border-radius: 8px;
               padding: 10px 22px; font-size: 13px; font-weight: 700; }
    #primary:disabled { background: #3730a3; color: #c7d2fe; }
    #ghost { background: transparent; color: #cbd5e1; border: 1px solid #475569;
             border-radius: 8px; padding: 8px 14px; font-size: 13px; }
    #ghost:hover { background: #1e293b; }
    #link { background: transparent; color: #fca5a5; border: 0; font-size: 12px; }
    QCheckBox { color: #cbd5e1; font-size: 13px; }
    #message { font-size: 13px; font-weight: 600; padding: 8px 10px; border-radius: 8px; }
    #message[state="ok"]  { background: #052e1a; color: #bbf7d0; }
    #message[state="err"] { background: #450a0a; color: #fecaca; }
    QDialog { background: #0f172a; }
"""
