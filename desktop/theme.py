"""
TECMS desktop — one shared design system.

A single source of truth for colors, type, spacing and component styles so
every screen looks consistent. Inspired by clean dark dashboards: a deep navy
base with ONE indigo→violet accent (green only for the live-send action,
amber only for scheduled/warning — semantic, not decorative).

Apply once on the QApplication (see main.py) so it cascades everywhere.
"""

# ── Palette ─────────────────────────────────────────────────────────────
BG = "#0b1020"          # app background (deep navy)
SIDEBAR = "#0c1226"     # sidebar (slightly distinct)
SURFACE = "#161d33"     # cards / panels
FIELD = "#0f1730"       # inputs
BORDER = "#26304d"      # hairlines / outlines
TEXT = "#e8ecf6"        # primary text
MUTED = "#9aa6c0"       # secondary text
SUBTLE = "#647089"      # captions / placeholders

ACCENT = "#6366f1"      # indigo
ACCENT_HI = "#818cf8"   # light indigo (values, highlights)
SUCCESS = "#22c55e"
DANGER = "#f87171"

FONT = '-apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif'

# Reusable gradient fragments.
GRAD_ACCENT = "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #6d6cf3, stop:1 #4f46e5)"
GRAD_ACCENT_HOVER = "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #7c7bf6, stop:1 #5b52ea)"
GRAD_GREEN = "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #22c55e, stop:1 #16a34a)"


STYLE = f"""
/* ── Base ─────────────────────────────────────────────────────────── */
QWidget {{
    background-color: {BG};
    color: {TEXT};
    font-family: {FONT};
    font-size: 13px;
}}
QMainWindow, QDialog {{ background-color: {BG}; }}
QToolTip {{ background: {SURFACE}; color: {TEXT}; border: 1px solid {BORDER};
           padding: 6px 8px; border-radius: 6px; }}

/* ── Headings & text ──────────────────────────────────────────────── */
#h1, #title {{ font-size: 22px; font-weight: 800; color: {TEXT}; }}
#sub, #subtitle {{ color: {MUTED}; font-size: 13px; }}
#hint {{ color: {SUBTLE}; font-size: 12px; }}
#count {{ color: {MUTED}; font-size: 13px; font-weight: 600; }}
QLabel {{ color: {TEXT}; font-size: 13px; background: transparent; }}

/* ── Inputs ───────────────────────────────────────────────────────── */
QLineEdit, QTextEdit, QComboBox, QDateTimeEdit {{
    background: {FIELD};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 10px 12px;
    color: {TEXT};
    font-size: 14px;
    selection-background-color: {ACCENT};
}}
QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QDateTimeEdit:focus {{
    border: 1px solid {ACCENT};
}}
QLineEdit::placeholder {{ color: {SUBTLE}; }}
QComboBox::drop-down {{ border: 0; width: 26px; }}
QComboBox QAbstractItemView {{
    background: {SURFACE}; color: {TEXT};
    border: 1px solid {BORDER}; border-radius: 8px;
    selection-background-color: {ACCENT};
    outline: 0;
}}
QCheckBox {{ color: {MUTED}; font-size: 13px; spacing: 8px; background: transparent; }}

/* ── Buttons ──────────────────────────────────────────────────────── */
QPushButton {{
    background: {GRAD_ACCENT}; color: #ffffff; border: 0;
    border-radius: 10px; padding: 10px 18px; font-size: 13px; font-weight: 600;
}}
QPushButton:hover {{ background: {GRAD_ACCENT_HOVER}; }}
QPushButton:disabled {{ background: #232a44; color: {SUBTLE}; }}

#primary {{ background: {GRAD_ACCENT}; color: #fff; border: 0; border-radius: 10px;
           padding: 10px 18px; font-size: 13px; font-weight: 600; }}
#primary:hover {{ background: {GRAD_ACCENT_HOVER}; }}
#primary:disabled {{ background: #232a44; color: {SUBTLE}; }}

#ghost {{ background: transparent; color: {TEXT}; border: 1px solid {BORDER};
         border-radius: 10px; padding: 9px 16px; font-size: 13px; font-weight: 600; }}
#ghost:hover {{ background: {SURFACE}; border-color: {ACCENT}; }}
#ghost:disabled {{ color: {SUBTLE}; border-color: {BORDER}; }}

#link {{ background: transparent; color: {ACCENT_HI}; border: 0; font-size: 12px;
        font-weight: 600; padding: 4px; }}

#sendlive {{ background: {GRAD_GREEN}; color: #ffffff; border: 0; border-radius: 10px;
            padding: 9px 16px; font-size: 12px; font-weight: 700; }}
#sendlive:hover {{ background: #15803d; }}
#sendlive:disabled {{ background: #232a44; color: {SUBTLE}; }}

#send, #schedule {{ background: transparent; color: {TEXT}; border: 1px solid {BORDER};
                   border-radius: 10px; padding: 9px 14px; font-size: 12px; font-weight: 600; }}
#send:hover, #schedule:hover {{ background: {SURFACE}; border-color: {ACCENT}; }}
#send:disabled, #schedule:disabled {{ color: {SUBTLE}; border-color: {BORDER}; }}

#remove {{ background: rgba(248,113,113,0.16); color: #fecaca; border: 0;
          border-radius: 8px; padding: 6px 12px; font-size: 12px; font-weight: 600; }}
#remove:hover {{ background: rgba(248,113,113,0.28); }}

#fmt {{ background: {FIELD}; color: {TEXT}; border: 1px solid {BORDER};
       border-radius: 8px; padding: 6px; font-weight: 700; }}
#fmt:disabled {{ color: {SUBTLE}; }}
#chip {{ background: rgba(99,102,241,0.18); color: {ACCENT_HI}; border: 1px solid #2c356b;
        border-radius: 14px; padding: 5px 12px; font-size: 12px; font-weight: 600; }}
#chip:hover {{ background: rgba(99,102,241,0.30); }}

#logout {{ background: {SURFACE}; color: {TEXT}; border: 1px solid {BORDER};
          border-radius: 10px; padding: 10px; font-size: 13px; font-weight: 600; }}
#logout:hover {{ background: #1d2540; }}

/* ── Cards & panels ───────────────────────────────────────────────── */
#card {{ background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 14px; }}
#statcard {{ background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 14px;
            min-width: 150px; }}
#statvalue {{ font-size: 30px; font-weight: 800; color: {ACCENT_HI}; }}
#statname {{ color: {MUTED}; font-size: 13px; font-weight: 600; }}

/* login card */
#loginCard {{ background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 16px; }}
#brand {{ color: {ACCENT_HI}; font-weight: 800; letter-spacing: 2px; font-size: 14px; }}

/* ── Sidebar ──────────────────────────────────────────────────────── */
#sidebar {{ background: {SIDEBAR}; border-right: 1px solid {BORDER}; }}
#sideBrand {{ color: {TEXT}; font-weight: 800; letter-spacing: 1px; font-size: 17px; }}
#sideTag {{ color: {SUBTLE}; font-size: 11px; letter-spacing: 1px; }}
#nav {{ text-align: left; background: transparent; color: {MUTED}; border: 0;
       border-radius: 10px; padding: 11px 14px; font-size: 14px; font-weight: 600; }}
#nav:hover {{ background: #161d33; color: {TEXT}; }}
#nav:checked {{ background: {GRAD_ACCENT}; color: #ffffff; }}
#who {{ color: {SUBTLE}; font-size: 12px; }}

/* ── Tables ───────────────────────────────────────────────────────── */
QTableWidget {{ background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 12px;
               gridline-color: {BORDER}; }}
QHeaderView::section {{ background: {SURFACE}; color: {MUTED}; border: 0;
                       border-bottom: 1px solid {BORDER}; padding: 11px;
                       font-size: 12px; font-weight: 700; }}
QTableWidget::item {{ padding: 10px; color: {TEXT}; }}
QScrollArea {{ background: transparent; border: 0; }}

/* ── Status badges ────────────────────────────────────────────────── */
#ready {{ background: rgba(34,197,94,0.16); color: #86efac; border-radius: 12px;
         padding: 5px; font-size: 12px; font-weight: 700; }}
#tested {{ background: rgba(99,102,241,0.18); color: {ACCENT_HI}; border-radius: 12px;
          padding: 5px; font-size: 12px; font-weight: 700; }}
#scheduled {{ background: rgba(245,158,11,0.16); color: #fcd34d; border-radius: 12px;
             padding: 5px; font-size: 12px; font-weight: 700; }}
#draft {{ background: #232a44; color: {MUTED}; border-radius: 12px;
         padding: 5px; font-size: 12px; font-weight: 700; }}
#cName {{ font-size: 15px; font-weight: 700; color: {TEXT}; }}
#cMeta {{ font-size: 12px; color: {MUTED}; }}

/* ── Banners / messages ───────────────────────────────────────────── */
#message, #status, #result {{ font-size: 13px; font-weight: 600; padding: 10px;
                             border-radius: 10px; }}
#message[state="ok"], #status[state="ok"], #result[state="ok"] {{
    background: rgba(34,197,94,0.14); color: #bbf7d0; }}
#message[state="err"], #result[state="err"] {{
    background: rgba(248,113,113,0.14); color: #fecaca; }}
#status[state="warn"], #warn {{ background: rgba(245,158,11,0.14); color: #fde68a;
                               border: 1px solid #5a4413; border-radius: 10px;
                               padding: 10px; font-size: 13px; }}
#testbanner, #info {{ background: rgba(99,102,241,0.12); border: 1px solid #2c356b;
                     color: #c7cdf7; font-size: 12px; padding: 10px; border-radius: 10px; }}
#banner {{ background: rgba(245,158,11,0.14); border: 1px solid #5a4413; color: #fde68a;
          font-weight: 700; padding: 8px 10px; border-radius: 8px; }}
#tally {{ font-weight: 700; color: {TEXT}; }}
#note {{ color: {MUTED}; font-size: 13px; }}

/* ── Progress ─────────────────────────────────────────────────────── */
QProgressBar {{ background: {FIELD}; border: 1px solid {BORDER}; border-radius: 8px;
               text-align: center; color: {TEXT}; height: 18px; }}
QProgressBar::chunk {{ background: {GRAD_ACCENT}; border-radius: 7px; }}

/* ── Scrollbars ───────────────────────────────────────────────────── */
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: #2c3654; border-radius: 5px; min-height: 30px; }}
QScrollBar::handle:vertical:hover {{ background: #3a456a; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
"""
