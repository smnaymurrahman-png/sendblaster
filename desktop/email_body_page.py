"""
Email Body page — light design (from tecms-user-app.jsx).

Template name + subject bar; an editor with HTML (Design / Code) and TEXT
modes and a Gmail-style toolbar; a live preview "envelope"; template + PDF
upload zones; and options (unsubscribe + merge-field chips).
"""

import os

from PySide6.QtGui import QColor, QFont, QTextCharFormat, QTextListFormat
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QColorDialog,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QStackedWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

import api_client
import theme
from sending_engine import UNSUBSCRIBE_TEXT, personalize
from worker import ApiWorker

MERGE_FIELDS = ["{full_name}", "{email}", "{address}", "{gender}", "{phone}"]
SAMPLE = {
    "full_name": "Aminul Islam", "email": "aminul@example.com",
    "address": "Mirpur, Dhaka", "gender": "Male", "phone": "017xxxxxxxx",
}
SIZES = {"Small": 10, "Normal": 13, "Large": 18, "Huge": 26}


class EmailBodyPage(QWidget):
    def __init__(self, token):
        super().__init__()
        self.setObjectName("lightPage")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._token = token
        self._worker = None
        self._fmt = "html"          # html | text
        self._view = "design"       # design | code (html only)
        self._new_pdf = None
        self._remove_pdf = False
        self._build_ui()
        self.setStyleSheet(theme.BODY_STYLE)
        self.refresh()

    # ── Build ───────────────────────────────────────────────────────────
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 22, 28, 22)
        layout.setSpacing(14)

        # Header
        head = QHBoxLayout()
        hcol = QVBoxLayout()
        hcol.setSpacing(4)
        title = QLabel("Email Body")
        title.setObjectName("pageTitle")
        sub = QLabel("Compose once. The system personalizes it for every recipient.")
        sub.setObjectName("pageSub")
        hcol.addWidget(title)
        hcol.addWidget(sub)
        head.addLayout(hcol, 1)
        self.preview_btn = QPushButton("👁 Preview")
        self.preview_btn.setObjectName("ghost")
        self.preview_btn.clicked.connect(self._update_preview)
        self.save_btn = QPushButton("💾 Save")
        self.save_btn.setObjectName("primary")
        self.save_btn.clicked.connect(self._save)
        for b in (self.preview_btn, self.save_btn):
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            head.addWidget(b, alignment=Qt.AlignmentFlag.AlignTop)
        layout.addLayout(head)

        # Template name + subject bar
        bar = QFrame()
        bar.setObjectName("panel")
        bl = QHBoxLayout(bar)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.setSpacing(0)
        # left: template name
        lcol = QVBoxLayout()
        lcol.setContentsMargins(18, 14, 18, 14)
        lcol.setSpacing(7)
        tnl = QLabel("TEMPLATE NAME")
        tnl.setObjectName("statLabel2")
        self.template_name = QLineEdit()
        self.template_name.setPlaceholderText("e.g. Spring Offer 2026")
        lcol.addWidget(tnl)
        lcol.addWidget(self.template_name)
        sep = QFrame()
        sep.setObjectName("sepV")
        sep.setFixedWidth(1)
        # right: subject
        rcol = QVBoxLayout()
        rcol.setContentsMargins(18, 14, 18, 14)
        rcol.setSpacing(7)
        srow = QHBoxLayout()
        sjl = QLabel("SUBJECT")
        sjl.setObjectName("statLabel2")
        pick = QPushButton("＋ Pick saved subject")
        pick.setObjectName("pickLink")
        pick.setCursor(Qt.CursorShape.PointingHandCursor)
        srow.addWidget(sjl)
        srow.addStretch()
        srow.addWidget(pick)
        self.subject = QLineEdit()
        self.subject.setPlaceholderText("A special message for you, {full_name}")
        self.subject.textChanged.connect(self._update_preview)
        rcol.addLayout(srow)
        rcol.addWidget(self.subject)
        bl.addLayout(lcol, 2)
        bl.addWidget(sep)
        bl.addLayout(rcol, 3)
        layout.addWidget(bar)

        # Editor + preview
        cols = QHBoxLayout()
        cols.setSpacing(14)
        cols.addWidget(self._editor_panel(), 1)
        cols.addWidget(self._preview_panel(), 1)
        layout.addLayout(cols, 1)

        # Bottom: drop zones + options
        bottom = QHBoxLayout()
        bottom.setSpacing(14)
        self.tpl_zone = self._dropzone("Upload Email Template", "❏",
                                       "Click to browse an HTML or TXT file", ".html .txt",
                                       self._load_template)
        self.pdf_zone = self._dropzone("Attach PDF", "📎",
                                       "Click to browse a PDF to attach", ".pdf",
                                       self._attach_pdf)
        bottom.addWidget(self.tpl_zone, 1)
        bottom.addWidget(self.pdf_zone, 1)
        bottom.addWidget(self._options_panel(), 1)
        layout.addLayout(bottom)

        self.message = QLabel("")
        self.message.setObjectName("msg")
        self.message.hide()
        layout.addWidget(self.message)

        self._apply_mode()

    def _editor_panel(self):
        panel = QFrame()
        panel.setObjectName("panel")
        v = QVBoxLayout(panel)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)

        head = QHBoxLayout()
        head.setContentsMargins(16, 13, 16, 12)
        t = QLabel("Editor")
        t.setObjectName("editorTitle")
        head.addWidget(t)
        head.addStretch()
        # Design/Code segmented (html only)
        self.view_seg = self._segmented(
            [("design", "✎ Design"), ("code", "</> Code")], self._set_view)
        head.addWidget(self.view_seg)
        head.addSpacing(8)
        # HTML/TEXT segmented
        self.fmt_seg = self._segmented(
            [("html", "HTML"), ("text", "TEXT")], self._set_fmt)
        head.addWidget(self.fmt_seg)
        v.addLayout(head)
        v.addWidget(self._hline())

        # Toolbar (design only)
        self.toolbar = self._toolbar()
        v.addWidget(self.toolbar)

        # Mode note (code/text)
        self.mode_note = QLabel("")
        self.mode_note.setObjectName("modeNote")
        self.mode_note.setWordWrap(True)
        v.addWidget(self.mode_note)

        # Surfaces: rich editor + raw code
        self.editor = QTextEdit()
        self.editor.setObjectName("editorSurface")
        self.editor.setPlaceholderText("Write your email here…")
        self.editor.textChanged.connect(self._update_preview)
        self.code = QTextEdit()
        self.code.setObjectName("codeArea")
        self.code.setPlaceholderText("<div>Your raw HTML…</div>")
        self.surface = QStackedWidget()
        self.surface.addWidget(self.editor)  # 0
        self.surface.addWidget(self.code)     # 1
        v.addWidget(self.surface, 1)
        return panel

    def _preview_panel(self):
        panel = QFrame()
        panel.setObjectName("previewPanel")
        v = QVBoxLayout(panel)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        head = QHBoxLayout()
        head.setContentsMargins(16, 13, 16, 12)
        t = QLabel("Live Preview")
        t.setObjectName("previewTitle")
        pill = QLabel("Showing: Aminul Islam")
        pill.setObjectName("pillBrand")
        head.addWidget(t)
        head.addStretch()
        head.addWidget(pill)
        v.addLayout(head)
        v.addWidget(self._hline())

        wrap = QVBoxLayout()
        wrap.setContentsMargins(18, 18, 18, 18)
        env = QFrame()
        env.setObjectName("envelope")
        ev = QVBoxLayout(env)
        ev.setContentsMargins(0, 0, 0, 0)
        ev.setSpacing(0)
        ehead = QVBoxLayout()
        ehead.setContentsMargins(16, 12, 16, 12)
        ehead.setSpacing(3)
        self.env_subject = QLabel("—")
        self.env_subject.setObjectName("envSubject")
        self.env_subject.setWordWrap(True)
        self.env_meta = QLabel("to aminul@example.com · from your sender")
        self.env_meta.setObjectName("envMeta")
        ehead.addWidget(self.env_subject)
        ehead.addWidget(self.env_meta)
        ev.addLayout(ehead)
        ev.addWidget(self._hline())
        self.env_body = QTextEdit()
        self.env_body.setObjectName("envBody")
        self.env_body.setReadOnly(True)
        ev.addWidget(self.env_body, 1)
        wrap.addWidget(env, 1)
        v.addLayout(wrap, 1)
        return panel

    def _options_panel(self):
        panel = QFrame()
        panel.setObjectName("panel")
        v = QVBoxLayout(panel)
        v.setContentsMargins(18, 16, 18, 16)
        v.setSpacing(8)
        t = QLabel("Options")
        t.setObjectName("optTitle")
        v.addWidget(t)
        self.unsub = QCheckBox("Add unsubscribe link")
        self.unsub.setChecked(True)
        self.unsub.stateChanged.connect(self._update_preview)
        v.addWidget(self.unsub)
        note = QLabel("Required by law — adds a one-click opt-out to the footer.")
        note.setObjectName("dzSub")
        note.setWordWrap(True)
        v.addWidget(note)
        v.addSpacing(6)
        ml = QLabel("MERGE VARIABLES")
        ml.setObjectName("statLabel2")
        v.addWidget(ml)
        chips = QHBoxLayout()
        chips.setSpacing(6)
        for tok in MERGE_FIELDS:
            chip = QPushButton(tok)
            chip.setObjectName("mergeChip")
            chip.setCursor(Qt.CursorShape.PointingHandCursor)
            chip.clicked.connect(lambda _=False, t=tok: self._insert(t))
            chips.addWidget(chip)
        chips.addStretch()
        v.addLayout(chips)
        v.addStretch()
        return panel

    # ── Small builders ──────────────────────────────────────────────────
    def _hline(self):
        line = QFrame()
        line.setObjectName("sepV")
        line.setFixedHeight(1)
        return line

    def _segmented(self, items, on_change):
        wrap = QFrame()
        wrap.setObjectName("segWrap")
        lay = QHBoxLayout(wrap)
        lay.setContentsMargins(3, 3, 3, 3)
        lay.setSpacing(3)
        group = QButtonGroup(wrap)
        group.setExclusive(True)
        for i, (key, label) in enumerate(items):
            b = QPushButton(label)
            b.setObjectName("segBtn")
            b.setCheckable(True)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            if i == 0:
                b.setChecked(True)
            b.clicked.connect(lambda _=False, k=key: on_change(k))
            group.addButton(b)
            lay.addWidget(b)
        return wrap

    def _toolbar(self):
        tb = QFrame()
        tb.setObjectName("toolBar")
        outer = QVBoxLayout(tb)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        row1 = QHBoxLayout()
        row1.setContentsMargins(12, 8, 12, 6)
        row1.setSpacing(6)
        self.font_sel = QComboBox()
        self.font_sel.setObjectName("toolSel")
        self.font_sel.addItems(["Sans Serif", "Serif", "Monospace"])
        self.font_sel.currentTextChanged.connect(self._set_font)
        self.font_sel.setFixedWidth(120)
        self.size_sel = QComboBox()
        self.size_sel.setObjectName("toolSel")
        self.size_sel.addItems(list(SIZES.keys()))
        self.size_sel.setCurrentText("Normal")
        self.size_sel.currentTextChanged.connect(self._set_size)
        self.size_sel.setFixedWidth(90)
        row1.addWidget(self.font_sel)
        row1.addWidget(self.size_sel)
        row1.addWidget(self._tool("A", self._color, "Text color"))
        row1.addStretch()
        outer.addLayout(row1)

        row2 = QHBoxLayout()
        row2.setContentsMargins(12, 4, 12, 8)
        row2.setSpacing(3)
        row2.addWidget(self._tool("B", self._bold, "Bold", bold=True))
        row2.addWidget(self._tool("I", self._italic, "Italic", italic=True))
        row2.addWidget(self._tool("U", self._underline, "Underline", underline=True))
        row2.addWidget(self._tool("S", self._strike, "Strikethrough"))
        row2.addWidget(self._vsep())
        row2.addWidget(self._tool("⯇", lambda: self._align(Qt.AlignmentFlag.AlignLeft), "Align left"))
        row2.addWidget(self._tool("≡", lambda: self._align(Qt.AlignmentFlag.AlignCenter), "Align center"))
        row2.addWidget(self._tool("⯈", lambda: self._align(Qt.AlignmentFlag.AlignRight), "Align right"))
        row2.addWidget(self._vsep())
        row2.addWidget(self._tool("•", self._bullets, "Bulleted list"))
        row2.addWidget(self._tool("1.", self._numbers, "Numbered list"))
        row2.addWidget(self._vsep())
        row2.addWidget(self._tool("⌫", self._clear, "Clear formatting"))
        row2.addStretch()
        outer.addLayout(row2)
        outer.addWidget(self._hline())
        return tb

    def _tool(self, text, slot, tip, bold=False, italic=False, underline=False):
        b = QPushButton(text)
        b.setObjectName("toolBtn")
        b.setToolTip(tip)
        b.setFixedSize(30, 28)
        b.setCursor(Qt.CursorShape.PointingHandCursor)
        f = b.font()
        f.setBold(bold)
        f.setItalic(italic)
        f.setUnderline(underline)
        b.setFont(f)
        b.clicked.connect(slot)
        return b

    def _vsep(self):
        s = QFrame()
        s.setObjectName("sepV")
        s.setFixedSize(1, 20)
        return s

    # ── Mode switching ──────────────────────────────────────────────────
    def _set_fmt(self, fmt):
        self._fmt = fmt
        if fmt == "html" and self._view == "code":
            pass
        self._apply_mode()

    def _set_view(self, view):
        # leaving code -> push raw HTML back into the rich editor
        if self._view == "code" and view == "design":
            self.editor.setHtml(self.code.toPlainText())
        # entering code -> show current HTML source
        if view == "code":
            self.code.setPlainText(self.editor.toHtml())
        self._view = view
        self._apply_mode()

    def _apply_mode(self):
        html = self._fmt == "html"
        self.view_seg.setVisible(html)
        design = html and self._view == "design"
        self.toolbar.setVisible(design)
        if design:
            self.mode_note.hide()
            self.surface.setCurrentWidget(self.editor)
        elif html and self._view == "code":
            self.mode_note.setText("Raw HTML — paste or write your own code. "
                                   "Merge fields like {full_name} still work.")
            self.mode_note.show()
            self.surface.setCurrentWidget(self.code)
        else:  # TEXT
            self.mode_note.setText("Plain-text mode — no formatting. Only text and "
                                   "merge fields are sent.")
            self.mode_note.show()
            self.surface.setCurrentWidget(self.editor)
        self._update_preview()

    # ── Formatting ──────────────────────────────────────────────────────
    def _merge(self, fmt):
        cur = self.editor.textCursor()
        cur.mergeCharFormat(fmt)
        self.editor.mergeCurrentCharFormat(fmt)
        self.editor.setFocus()

    def _bold(self):
        f = QTextCharFormat()
        f.setFontWeight(QFont.Weight.Normal if self.editor.fontWeight() > QFont.Weight.Normal
                        else QFont.Weight.Bold)
        self._merge(f)

    def _italic(self):
        f = QTextCharFormat()
        f.setFontItalic(not self.editor.fontItalic())
        self._merge(f)

    def _underline(self):
        f = QTextCharFormat()
        f.setFontUnderline(not self.editor.fontUnderline())
        self._merge(f)

    def _strike(self):
        f = QTextCharFormat()
        f.setFontStrikeOut(not self.editor.currentCharFormat().fontStrikeOut())
        self._merge(f)

    def _align(self, alignment):
        self.editor.setAlignment(alignment)
        self.editor.setFocus()

    def _bullets(self):
        self.editor.textCursor().createList(QTextListFormat.Style.ListDisc)
        self.editor.setFocus()

    def _numbers(self):
        self.editor.textCursor().createList(QTextListFormat.Style.ListDecimal)
        self.editor.setFocus()

    def _clear(self):
        cur = self.editor.textCursor()
        cur.setCharFormat(QTextCharFormat())
        self.editor.setFocus()

    def _set_font(self, name):
        family = {"Sans Serif": "Helvetica", "Serif": "Georgia", "Monospace": "Menlo"}.get(name, name)
        f = QTextCharFormat()
        f.setFontFamilies([family])
        self._merge(f)

    def _set_size(self, name):
        f = QTextCharFormat()
        f.setFontPointSize(SIZES.get(name, 13))
        self._merge(f)

    def _color(self):
        col = QColorDialog.getColor(QColor(theme.L_INK), self, "Text color")
        if col.isValid():
            f = QTextCharFormat()
            f.setForeground(col)
            self._merge(f)

    def _insert(self, token):
        target = self.code if (self._fmt == "html" and self._view == "code") else self.editor
        target.textCursor().insertText(token)
        target.setFocus()

    # ── Template + PDF ──────────────────────────────────────────────────
    def _dropzone(self, title, icon, hint, accept, on_click):
        zone = QFrame()
        zone.setObjectName("dropzone")
        v = QVBoxLayout(zone)
        v.setContentsMargins(18, 16, 18, 18)
        v.setSpacing(10)
        t = QLabel(title)
        t.setObjectName("dzTitle")
        v.addWidget(t)
        inner = QFrame()
        inner.setObjectName("dzInner")
        iv = QVBoxLayout(inner)
        iv.setContentsMargins(14, 18, 14, 18)
        iv.setSpacing(4)
        ic = QLabel(icon)
        ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ic.setStyleSheet("font-size: 26px;")
        h = QLabel(hint)
        h.setObjectName("dzHint")
        h.setAlignment(Qt.AlignmentFlag.AlignCenter)
        s = QLabel(accept)
        s.setObjectName("dzSub")
        s.setAlignment(Qt.AlignmentFlag.AlignCenter)
        filelab = QLabel("")
        filelab.setObjectName("dzFile")
        filelab.setAlignment(Qt.AlignmentFlag.AlignCenter)
        filelab.hide()
        iv.addWidget(ic)
        iv.addWidget(h)
        iv.addWidget(s)
        iv.addWidget(filelab, alignment=Qt.AlignmentFlag.AlignCenter)
        v.addWidget(inner)
        zone.mousePressEvent = lambda _e: on_click()
        zone.setCursor(Qt.CursorShape.PointingHandCursor)
        zone._file_label = filelab
        return zone

    def _load_template(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Choose a template", "", "Templates (*.html *.htm *.txt);;All files (*)")
        if not path:
            return
        with open(path, encoding="utf-8", errors="replace") as f:
            content = f.read()
        if path.lower().endswith(".txt"):
            self.fmt_seg.findChildren(QPushButton)[1].setChecked(True)
            self._set_fmt("text")
            self.editor.setPlainText(content)
        else:
            self.editor.setHtml(content)
        self.tpl_zone._file_label.setText("✓ " + os.path.basename(path))
        self.tpl_zone._file_label.show()

    def _attach_pdf(self):
        path, _ = QFileDialog.getOpenFileName(self, "Choose a PDF", "", "PDF files (*.pdf)")
        if not path:
            return
        self._new_pdf = path
        self._remove_pdf = False
        self.pdf_zone._file_label.setText("✓ " + os.path.basename(path))
        self.pdf_zone._file_label.show()

    # ── Live preview ────────────────────────────────────────────────────
    def _update_preview(self):
        if not hasattr(self, "env_body"):
            return
        is_html = self._fmt == "html"
        if is_html and self._view == "code":
            body = self.code.toPlainText()
        elif is_html:
            body = self.editor.toHtml()
        else:
            body = self.editor.toPlainText()
        subject = personalize(self.subject.text() or "(no subject)", SAMPLE)
        body = personalize(body, SAMPLE)
        if self.unsub.isChecked():
            body += (f"<hr><p style='color:#888;font-size:12px;'>You may "
                     f"<a href='#'>unsubscribe</a> to stop receiving our emails.</p>"
                     if is_html else "\n\n----\n" + UNSUBSCRIBE_TEXT)
        self.env_subject.setText(subject)
        if is_html:
            self.env_body.setHtml(body)
        else:
            self.env_body.setPlainText(body)

    # ── Load / Save ─────────────────────────────────────────────────────
    def refresh(self):
        self._worker = ApiWorker(api_client.get_email_body, self._token)
        self._worker.done.connect(self._fill)
        self._worker.start()

    def _fill(self, ok, data):
        if not ok:
            return
        self.subject.setText(data.get("subject", ""))
        fmt = data.get("format", "html")
        self._fmt = fmt
        body = data.get("body", "") or ""
        if fmt == "text":
            self.editor.setPlainText(body)
            self.fmt_seg.findChildren(QPushButton)[1].setChecked(True)
        else:
            self.editor.setHtml(body)
        self.unsub.setChecked(bool(data.get("include_unsubscribe", True)))
        pdf = data.get("pdf_filename")
        if pdf:
            self.pdf_zone._file_label.setText("✓ " + pdf)
            self.pdf_zone._file_label.show()
        self._apply_mode()

    def _save(self):
        is_html = self._fmt == "html"
        if is_html and self._view == "code":
            body = self.code.toPlainText()
        elif is_html:
            body = self.editor.toHtml()
        else:
            body = self.editor.toPlainText()
        fields = {
            "subject": self.subject.text(),
            "body": body,
            "format": "html" if is_html else "text",
            "include_unsubscribe": self.unsub.isChecked(),
        }
        self.save_btn.setDisabled(True)
        self.save_btn.setText("Saving…")
        self._worker = ApiWorker(
            api_client.save_email_body, self._token, fields,
            pdf_path=self._new_pdf, remove_pdf=self._remove_pdf)
        self._worker.done.connect(self._after_save)
        self._worker.start()

    def _after_save(self, ok, data):
        self.save_btn.setDisabled(False)
        self.save_btn.setText("💾 Save")
        self.message.setText(data.get("message", "Saved." if ok else "Save failed."))
        self.message.setProperty("state", "ok" if ok else "err")
        self.message.style().unpolish(self.message)
        self.message.style().polish(self.message)
        self.message.show()
        if ok:
            self._new_pdf = None
            self._remove_pdf = False
