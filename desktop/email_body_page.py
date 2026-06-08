"""
Email Body page — light design (refined, from the latest reference).

Template name + subject bar; an editor card (Design/Code + HTML/TEXT,
Gmail-style toolbar, an "Insert field" dropdown, and a footer with Upload
template / Attach PDF / Unsubscribe toggle); and a live preview envelope.
"""

import os

from PySide6.QtGui import QColor, QFont, QPainter, QTextCharFormat, QTextListFormat
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QColorDialog,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMenu,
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


class ToggleSwitch(QWidget):
    """A small on/off switch (blue when on)."""

    toggled = Signal(bool)

    def __init__(self, checked=True):
        super().__init__()
        self._checked = checked
        self.setFixedSize(44, 24)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def isChecked(self):
        return self._checked

    def setChecked(self, value):
        self._checked = bool(value)
        self.update()

    def mousePressEvent(self, _event):
        self._checked = not self._checked
        self.update()
        self.toggled.emit(self._checked)

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#2f6bff") if self._checked else QColor("#cdd7e6"))
        p.drawRoundedRect(0, 0, 44, 24, 12, 12)
        p.setBrush(QColor("#ffffff"))
        p.drawEllipse(22 if self._checked else 2, 2, 20, 20)


class EmailBodyPage(QWidget):
    def __init__(self, token):
        super().__init__()
        self.setObjectName("lightPage")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._token = token
        self._worker = None
        self._fmt = "html"
        self._view = "design"
        self._new_pdf = None
        self._remove_pdf = False
        self._template_id = None  # set when editing an existing template
        self._build_ui()
        self.setStyleSheet(theme.BODY_STYLE)
        self.refresh()

    # ── Build ───────────────────────────────────────────────────────────
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 22, 28, 22)
        layout.setSpacing(14)

        head = QHBoxLayout()
        hcol = QVBoxLayout()
        hcol.setSpacing(4)
        title = QLabel("Email Body")
        title.setObjectName("pageTitle")
        sub = QLabel("Compose once. The system personalizes it for every recipient automatically.")
        sub.setObjectName("pageSub")
        hcol.addWidget(title)
        hcol.addWidget(sub)
        head.addLayout(hcol, 1)
        undo = QPushButton("↩ Undo")
        undo.setObjectName("ghost")
        undo.clicked.connect(lambda: self.editor.undo())
        self.save_btn = QPushButton("💾 Save Template")
        self.save_btn.setObjectName("primary")
        self.save_btn.clicked.connect(self._save)
        for b in (undo, self.save_btn):
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            head.addWidget(b, alignment=Qt.AlignmentFlag.AlignTop)
        layout.addLayout(head)

        layout.addWidget(self._subject_bar())

        cols = QHBoxLayout()
        cols.setSpacing(14)
        cols.addWidget(self._editor_panel(), 1)
        cols.addWidget(self._preview_panel(), 1)
        layout.addLayout(cols, 1)

        self.message = QLabel("")
        self.message.setObjectName("msg")
        self.message.hide()
        layout.addWidget(self.message)

        self._apply_mode()

    def _subject_bar(self):
        bar = QFrame()
        bar.setObjectName("panel")
        bl = QHBoxLayout(bar)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.setSpacing(0)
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
        return bar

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
        self.view_seg = self._segmented([("design", "✎ Design"), ("code", "</> Code")], self._set_view)
        head.addWidget(self.view_seg)
        head.addSpacing(8)
        self.fmt_seg = self._segmented([("html", "HTML"), ("text", "TEXT")], self._set_fmt)
        head.addWidget(self.fmt_seg)
        v.addLayout(head)
        v.addWidget(self._hline())

        self.toolbar = self._toolbar()
        v.addWidget(self.toolbar)

        self.mode_note = QLabel("")
        self.mode_note.setObjectName("modeNote")
        self.mode_note.setWordWrap(True)
        v.addWidget(self.mode_note)

        self.editor = QTextEdit()
        self.editor.setObjectName("editorSurface")
        self.editor.setPlaceholderText("Write your email here…")
        self.editor.textChanged.connect(self._update_preview)
        self.code = QTextEdit()
        self.code.setObjectName("codeArea")
        self.surface = QStackedWidget()
        self.surface.addWidget(self.editor)
        self.surface.addWidget(self.code)
        v.addWidget(self.surface, 1)

        v.addWidget(self._footer())
        return panel

    def _footer(self):
        footer = QFrame()
        footer.setObjectName("footerBar")
        fl = QHBoxLayout(footer)
        fl.setContentsMargins(14, 12, 14, 12)
        fl.setSpacing(8)
        up = QPushButton("Upload template")
        up.setObjectName("footBtn")
        up.clicked.connect(self._load_template)
        pdf = QPushButton("Attach PDF")
        pdf.setObjectName("footBtn")
        pdf.clicked.connect(self._attach_pdf)
        for b in (up, pdf):
            b.setCursor(Qt.CursorShape.PointingHandCursor)
        # PDF chip
        self.pdf_chip = QFrame()
        self.pdf_chip.setObjectName("pdfChip")
        cl = QHBoxLayout(self.pdf_chip)
        cl.setContentsMargins(8, 0, 4, 0)
        cl.setSpacing(4)
        self.pdf_name = QLabel("")
        self.pdf_name.setStyleSheet("color:#0ea05a; font-weight:600; background:transparent;")
        x = QPushButton("✕")
        x.setObjectName("pdfX")
        x.setCursor(Qt.CursorShape.PointingHandCursor)
        x.clicked.connect(self._detach_pdf)
        cl.addWidget(self.pdf_name)
        cl.addWidget(x)
        self.pdf_chip.hide()

        unsub_label = QLabel("Unsubscribe")
        unsub_label.setObjectName("unsubLabel")
        self.unsub = ToggleSwitch(True)
        self.unsub.toggled.connect(self._update_preview)

        fl.addWidget(up)
        fl.addWidget(pdf)
        fl.addWidget(self.pdf_chip)
        fl.addStretch()
        fl.addWidget(unsub_label)
        fl.addWidget(self.unsub)
        return footer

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

    # ── Small builders ──────────────────────────────────────────────────
    def _hline(self):
        line = QFrame()
        line.setObjectName("sepV")
        line.setFixedHeight(1)
        return line

    def _vsep(self):
        s = QFrame()
        s.setObjectName("sepV")
        s.setFixedSize(1, 20)
        return s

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

        # fonts row
        r1 = QHBoxLayout()
        r1.setContentsMargins(12, 8, 12, 4)
        r1.setSpacing(6)
        self.font_sel = QComboBox()
        self.font_sel.setObjectName("toolSel")
        self.font_sel.addItems(["Sans Serif", "Serif", "Monospace"])
        self.font_sel.currentTextChanged.connect(self._set_font)
        self.font_sel.setFixedWidth(116)
        self.size_sel = QComboBox()
        self.size_sel.setObjectName("toolSel")
        self.size_sel.addItems(list(SIZES.keys()))
        self.size_sel.setCurrentText("Normal")
        self.size_sel.currentTextChanged.connect(self._set_size)
        self.size_sel.setFixedWidth(88)
        r1.addWidget(self.font_sel)
        r1.addWidget(self.size_sel)
        r1.addWidget(self._tool("A", self._color, "Text color"))
        r1.addWidget(self._tool("A", self._highlight, "Highlight"))
        r1.addStretch()
        outer.addLayout(r1)

        # insert field row
        r2 = QHBoxLayout()
        r2.setContentsMargins(12, 2, 12, 4)
        insert = QPushButton("{ }  Insert field  ▾")
        insert.setObjectName("insertField")
        insert.setCursor(Qt.CursorShape.PointingHandCursor)
        menu = QMenu(insert)
        for tok in MERGE_FIELDS:
            menu.addAction(tok, lambda checked=False, t=tok: self._insert(t))
        insert.setMenu(menu)
        r2.addWidget(insert)
        r2.addStretch()
        outer.addLayout(r2)

        # formatting icons rows
        r3 = QHBoxLayout()
        r3.setContentsMargins(12, 4, 12, 4)
        r3.setSpacing(3)
        for w in [
            self._tool("B", self._bold, "Bold", bold=True),
            self._tool("I", self._italic, "Italic", italic=True),
            self._tool("U", self._underline, "Underline", underline=True),
            self._tool("S", self._strike, "Strikethrough"),
            self._vsep(),
            self._tool("⯇", lambda: self._align(Qt.AlignmentFlag.AlignLeft), "Align left"),
            self._tool("≡", lambda: self._align(Qt.AlignmentFlag.AlignCenter), "Align center"),
            self._tool("⯈", lambda: self._align(Qt.AlignmentFlag.AlignRight), "Align right"),
            self._vsep(),
            self._tool("•", self._bullets, "Bulleted list"),
            self._tool("1.", self._numbers, "Numbered list"),
        ]:
            r3.addWidget(w)
        r3.addStretch()
        outer.addLayout(r3)

        r4 = QHBoxLayout()
        r4.setContentsMargins(12, 0, 12, 8)
        r4.setSpacing(3)
        for w in [
            self._tool("🔗", self._link, "Insert link"),
            self._tool("“ ”", self._quote, "Quote"),
            self._tool("⌫", self._clear, "Clear formatting"),
        ]:
            r4.addWidget(w)
        r4.addStretch()
        outer.addLayout(r4)
        outer.addWidget(self._hline())
        return tb

    def _tool(self, text, slot, tip, bold=False, italic=False, underline=False):
        b = QPushButton(text)
        b.setObjectName("toolBtn")
        b.setToolTip(tip)
        b.setFixedHeight(28)
        b.setMinimumWidth(30)
        b.setCursor(Qt.CursorShape.PointingHandCursor)
        f = b.font()
        f.setBold(bold)
        f.setItalic(italic)
        f.setUnderline(underline)
        b.setFont(f)
        b.clicked.connect(slot)
        return b

    # ── Mode switching ──────────────────────────────────────────────────
    def _set_fmt(self, fmt):
        self._fmt = fmt
        self._apply_mode()

    def _set_view(self, view):
        if self._view == "code" and view == "design":
            self.editor.setHtml(self.code.toPlainText())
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
        else:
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
        self.editor.textCursor().setCharFormat(QTextCharFormat())
        self.editor.setFocus()

    def _link(self):
        cur = self.editor.textCursor()
        text = cur.selectedText() or "link"
        cur.insertHtml(f'<a href="#">{text}</a>')
        self.editor.setFocus()

    def _quote(self):
        self.editor.textCursor().insertHtml(
            '<blockquote style="border-left:3px solid #cdd7e6;'
            'margin:8px 0;padding-left:12px;color:#566377;">Quote</blockquote>')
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

    def _highlight(self):
        f = QTextCharFormat()
        f.setBackground(QColor("#fde68a"))
        self._merge(f)

    def _insert(self, token):
        target = self.code if (self._fmt == "html" and self._view == "code") else self.editor
        target.textCursor().insertText(token)
        target.setFocus()

    # ── Template + PDF ──────────────────────────────────────────────────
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

    def _attach_pdf(self):
        path, _ = QFileDialog.getOpenFileName(self, "Choose a PDF", "", "PDF files (*.pdf)")
        if not path:
            return
        self._new_pdf = path
        self._remove_pdf = False
        self.pdf_name.setText("✓ " + os.path.basename(path))
        self.pdf_chip.show()

    def _detach_pdf(self):
        self._new_pdf = None
        self._remove_pdf = True
        self.pdf_chip.hide()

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
            self.pdf_name.setText("✓ " + pdf)
            self.pdf_chip.show()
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
        self.save_btn.setText("💾 Save Template")
        if ok:
            self._new_pdf = None
            self._remove_pdf = False
            name = self.template_name.text().strip()
            if name:
                # Also save/update a reusable named template.
                is_html = self._fmt == "html"
                body = (self.code.toPlainText() if (is_html and self._view == "code")
                        else self.editor.toHtml() if is_html else self.editor.toPlainText())
                fields = {"name": name, "format": "html" if is_html else "text", "body": body}
                self._tpl_worker = ApiWorker(
                    api_client.save_template, self._token, fields, self._template_id)
                self._tpl_worker.done.connect(self._after_template_save)
                self._tpl_worker.start()
                self._flash("Saved.", True)
                return
        self._flash(data.get("message", "Saved." if ok else "Save failed."), ok)

    def _after_template_save(self, ok, data):
        if ok and data.get("id"):
            self._template_id = data["id"]
        self._flash(data.get("message", "Saved.") if ok else "Saved draft, but template failed.", ok)

    def _flash(self, text, ok):
        self.message.setText(text)
        self.message.setProperty("state", "ok" if ok else "err")
        self.message.style().unpolish(self.message)
        self.message.style().polish(self.message)
        self.message.show()

    def load_template(self, tpl):
        """Open an existing template for editing (called from the Templates page)."""
        self._template_id = tpl.get("id")
        self.template_name.setText(tpl.get("name", ""))
        fmt = tpl.get("format", "html")
        self._fmt = fmt
        body = tpl.get("body", "") or ""
        if fmt == "text":
            self.editor.setPlainText(body)
            self.fmt_seg.findChildren(QPushButton)[1].setChecked(True)
        else:
            self.editor.setHtml(body)
            self.fmt_seg.findChildren(QPushButton)[0].setChecked(True)
        self._apply_mode()
