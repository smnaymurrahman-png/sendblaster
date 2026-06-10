"""
SendBlaster desktop — one shared design system (CFIT-inspired).

Near-black app with a full-width top header, a narrow icon-only sidebar with
a cyan active indicator, rounded dark cards on a slightly lighter content
area, a cyan/teal primary accent, and vivid gradient tiles.

Applied once on the QApplication (see main.py) so it cascades everywhere.
"""

# ── Palette ─────────────────────────────────────────────────────────────
BG = "#161619"          # content / pages (slightly lighter than chrome)
CHROME = "#0e0e11"      # header + sidebar (darkest)
SURFACE = "#212127"     # cards / panels
SURFACE_2 = "#2a2a31"   # hover / elevated
FIELD = "#1b1b20"       # inputs
BORDER = "#2c2c34"      # hairlines
TEXT = "#f4f5f7"        # primary text
MUTED = "#a2a3ad"       # secondary text
SUBTLE = "#6a6b76"      # captions / placeholders

ACCENT = "#22d3ee"      # cyan (active, links, chart)
ACCENT_DK = "#06222a"   # dark text on cyan
SUCCESS = "#34d399"
DANGER = "#fb7185"

FONT = '-apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif'

# Gradients (for tiles / accent buttons).
GR_CYAN = "qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #22d3ee, stop:1 #0891b2)"
GR_BLUE = "qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #3b82f6, stop:1 #1d4ed8)"
GR_PURPLE = "qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #a855f7, stop:1 #7c3aed)"
GR_ORANGE = "qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #fb923c, stop:1 #ea580c)"
GR_PINK = "qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #f472b6, stop:1 #be185d)"
GR_GREEN = "qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #34d399, stop:1 #059669)"
GR_CYAN_BTN = "qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #2ddff0, stop:1 #06b6d4)"


STYLE = f"""
/* ── Base ─────────────────────────────────────────────────────────── */
QWidget {{ background-color: {BG}; color: {TEXT}; font-family: {FONT}; font-size: 13px; }}
QMainWindow, QDialog {{ background-color: {BG}; }}
QLabel {{ color: {TEXT}; font-size: 13px; background: transparent; }}
QToolTip {{ background: {SURFACE}; color: {TEXT}; border: 1px solid {BORDER};
           padding: 6px 9px; border-radius: 6px; }}

/* ── Headings & text ──────────────────────────────────────────────── */
#h1, #title {{ font-size: 22px; font-weight: 800; color: {TEXT}; letter-spacing: 0.3px; }}
#sub, #subtitle {{ color: {MUTED}; font-size: 13px; }}
#hint {{ color: {SUBTLE}; font-size: 12px; }}
#count {{ color: {MUTED}; font-size: 13px; font-weight: 600; }}

/* ── Top header bar ───────────────────────────────────────────────── */
#header {{ background: {CHROME}; border-bottom: 1px solid {BORDER}; }}
#headBrand {{ color: {TEXT}; font-weight: 800; font-size: 19px; letter-spacing: 2px; }}
#headTag {{ color: {ACCENT}; font-size: 10px; letter-spacing: 3px; font-weight: 700; }}
#headWho {{ color: {MUTED}; font-size: 12px; }}
#avatar {{ background: {GR_CYAN}; color: {ACCENT_DK}; font-weight: 800; font-size: 14px;
          border-radius: 21px; }}

/* ── Icon sidebar ─────────────────────────────────────────────────── */
#sidebar {{ background: {CHROME}; border-right: 1px solid {BORDER}; }}
#nav {{ background: transparent; color: {MUTED}; border: 0; border-left: 3px solid transparent;
       border-radius: 8px; font-weight: 600; }}
#nav:hover {{ color: {TEXT}; background: {SURFACE}; }}
#nav:checked {{ color: {ACCENT}; border-left: 3px solid {ACCENT};
              background: rgba(34,211,238,0.10); }}
#nav[collapsed="true"] {{ text-align: center; font-size: 19px; padding: 10px; }}
#nav[collapsed="false"] {{ text-align: left; font-size: 14px; padding: 10px 14px; }}
#navToggle {{ background: transparent; color: {MUTED}; border: 0; border-radius: 8px;
             font-size: 16px; font-weight: 700; }}
#navToggle:hover {{ background: {SURFACE}; color: {TEXT}; }}
#logoutIcon {{ background: {SURFACE}; color: {MUTED}; border: 0; border-radius: 10px;
              font-size: 12px; font-weight: 700; }}
#logoutIcon:hover {{ background: rgba(251,113,133,0.18); color: {DANGER}; }}

/* ── Inputs ───────────────────────────────────────────────────────── */
QLineEdit, QTextEdit, QComboBox, QDateTimeEdit {{
    background: {FIELD}; border: 1px solid {BORDER}; border-radius: 10px;
    padding: 10px 12px; color: {TEXT}; font-size: 14px;
    selection-background-color: {ACCENT}; selection-color: {ACCENT_DK};
}}
QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QDateTimeEdit:focus {{ border: 1px solid {ACCENT}; }}
QComboBox::drop-down {{ border: 0; width: 26px; }}
QComboBox QAbstractItemView {{ background: {SURFACE}; color: {TEXT}; border: 1px solid {BORDER};
                             border-radius: 8px; selection-background-color: {ACCENT};
                             selection-color: {ACCENT_DK}; outline: 0; }}
QCheckBox {{ color: {MUTED}; font-size: 13px; spacing: 8px; background: transparent; }}

/* ── Buttons ──────────────────────────────────────────────────────── */
QPushButton {{ background: {GR_CYAN_BTN}; color: {ACCENT_DK}; border: 0; border-radius: 10px;
              padding: 10px 18px; font-size: 13px; font-weight: 700; }}
QPushButton:hover {{ background: #2ddff0; }}
QPushButton:disabled {{ background: #26262d; color: {SUBTLE}; }}
#primary {{ background: {GR_CYAN_BTN}; color: {ACCENT_DK}; border: 0; border-radius: 10px;
          padding: 10px 18px; font-size: 13px; font-weight: 700; }}
#primary:hover {{ background: #2ddff0; }}
#primary:disabled {{ background: #26262d; color: {SUBTLE}; }}
#ghost {{ background: transparent; color: {TEXT}; border: 1px solid {BORDER}; border-radius: 10px;
         padding: 9px 16px; font-size: 13px; font-weight: 600; }}
#ghost:hover {{ background: {SURFACE}; border-color: {ACCENT}; }}
#ghost:disabled {{ color: {SUBTLE}; border-color: {BORDER}; }}
#link {{ background: transparent; color: {ACCENT}; border: 0; font-size: 12px; font-weight: 700; padding: 4px; }}
#sendlive {{ background: {GR_GREEN}; color: #04231a; border: 0; border-radius: 10px;
           padding: 9px 16px; font-size: 12px; font-weight: 800; }}
#sendlive:hover {{ background: #10b981; }}
#sendlive:disabled {{ background: #26262d; color: {SUBTLE}; }}
#send, #schedule {{ background: transparent; color: {TEXT}; border: 1px solid {BORDER};
                  border-radius: 10px; padding: 9px 14px; font-size: 12px; font-weight: 600; }}
#send:hover, #schedule:hover {{ background: {SURFACE}; border-color: {ACCENT}; }}
#send:disabled, #schedule:disabled {{ color: {SUBTLE}; border-color: {BORDER}; }}
#remove {{ background: rgba(251,113,133,0.16); color: #fecdd3; border: 0; border-radius: 8px;
          padding: 6px 12px; font-size: 12px; font-weight: 600; }}
#remove:hover {{ background: rgba(251,113,133,0.30); }}
#fmt {{ background: {FIELD}; color: {TEXT}; border: 1px solid {BORDER}; border-radius: 8px;
       padding: 6px; font-weight: 700; }}
#fmt:disabled {{ color: {SUBTLE}; }}
#chip {{ background: rgba(34,211,238,0.14); color: {ACCENT}; border: 1px solid #1c5360;
        border-radius: 14px; padding: 5px 12px; font-size: 12px; font-weight: 700; }}
#chip:hover {{ background: rgba(34,211,238,0.26); }}
#logout {{ background: {SURFACE}; color: {TEXT}; border: 1px solid {BORDER}; border-radius: 10px;
          padding: 10px; font-size: 13px; font-weight: 600; }}

/* ── Cards ────────────────────────────────────────────────────────── */
#card {{ background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 16px; }}
#loginCard, #card[role="login"] {{ background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 18px; }}
#brand {{ color: {ACCENT}; font-weight: 800; letter-spacing: 3px; font-size: 14px; }}

/* dashboard gradient tiles */
#statcard {{ background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 16px; min-width: 150px; }}
#statvalue {{ font-size: 32px; font-weight: 800; color: #ffffff; }}
#statname {{ color: rgba(255,255,255,0.82); font-size: 13px; font-weight: 700; }}
#tileCyan   {{ background: {GR_CYAN};   border: 0; border-radius: 16px; min-width: 150px; }}
#tileBlue   {{ background: {GR_BLUE};   border: 0; border-radius: 16px; min-width: 150px; }}
#tilePurple {{ background: {GR_PURPLE}; border: 0; border-radius: 16px; min-width: 150px; }}
#tileOrange {{ background: {GR_ORANGE}; border: 0; border-radius: 16px; min-width: 150px; }}
#tilePink   {{ background: {GR_PINK};   border: 0; border-radius: 16px; min-width: 150px; }}
#tileGreen  {{ background: {GR_GREEN};  border: 0; border-radius: 16px; min-width: 150px; }}

/* ── Tables ───────────────────────────────────────────────────────── */
QTableWidget {{ background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 14px;
               gridline-color: {BORDER}; }}
QHeaderView::section {{ background: {SURFACE}; color: {MUTED}; border: 0;
                       border-bottom: 1px solid {BORDER}; padding: 11px; font-size: 12px; font-weight: 700; }}
QTableWidget::item {{ padding: 10px; color: {TEXT}; }}
QScrollArea {{ background: transparent; border: 0; }}

/* ── Status badges ────────────────────────────────────────────────── */
#ready {{ background: rgba(52,211,153,0.18); color: #6ee7b7; border-radius: 12px; padding: 5px;
         font-size: 12px; font-weight: 700; }}
#tested {{ background: rgba(34,211,238,0.18); color: {ACCENT}; border-radius: 12px; padding: 5px;
          font-size: 12px; font-weight: 700; }}
#scheduled {{ background: rgba(245,158,11,0.18); color: #fcd34d; border-radius: 12px; padding: 5px;
             font-size: 12px; font-weight: 700; }}
#draft {{ background: {SURFACE_2}; color: {MUTED}; border-radius: 12px; padding: 5px;
         font-size: 12px; font-weight: 700; }}
#cName {{ font-size: 15px; font-weight: 700; color: {TEXT}; }}
#cMeta {{ font-size: 12px; color: {MUTED}; }}

/* ── Banners / messages ───────────────────────────────────────────── */
#message, #status, #result {{ font-size: 13px; font-weight: 600; padding: 10px; border-radius: 10px; }}
#message[state="ok"], #status[state="ok"], #result[state="ok"] {{ background: rgba(52,211,153,0.16); color: #a7f3d0; }}
#message[state="err"], #result[state="err"] {{ background: rgba(251,113,133,0.16); color: #fecdd3; }}
#status[state="warn"], #warn {{ background: rgba(245,158,11,0.14); color: #fde68a; border: 1px solid #5a4413;
                               border-radius: 10px; padding: 10px; font-size: 13px; }}
#testbanner, #info {{ background: rgba(34,211,238,0.10); border: 1px solid #1c5360; color: #b6f0fa;
                     font-size: 12px; padding: 10px; border-radius: 10px; }}
#banner {{ background: rgba(245,158,11,0.16); border: 1px solid #5a4413; color: #fde68a;
          font-weight: 700; padding: 8px 10px; border-radius: 8px; }}
#tally {{ font-weight: 700; color: {TEXT}; }}
#note {{ color: {MUTED}; font-size: 13px; }}

/* ── Progress & scrollbars ────────────────────────────────────────── */
QProgressBar {{ background: {FIELD}; border: 1px solid {BORDER}; border-radius: 8px;
               text-align: center; color: {TEXT}; height: 18px; }}
QProgressBar::chunk {{ background: {GR_CYAN_BTN}; border-radius: 7px; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: #34343d; border-radius: 5px; min-height: 30px; }}
QScrollBar::handle:vertical:hover {{ background: #42424d; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
"""


# ============================================================================
# NEW LIGHT DESIGN SYSTEM (from sendblaster-user-app.jsx reference).
# Being rolled out one screen at a time. Each converted screen applies the
# relevant *_STYLE below to itself, overriding the dark global STYLE, until the
# whole app is converted and the global flips to light.
# ============================================================================

L_CANVAS = "#eaf0fa"
L_SURFACE = "#ffffff"
L_SURFACE2 = "#f4f8fe"
L_INSET = "#eef3fc"
L_BORDER = "#e4ebf6"
L_BORDER_STRONG = "#d3deef"
L_INK = "#0c1729"
L_INK2 = "#566377"
L_INK3 = "#8b99af"
L_BRAND = "#2f6bff"
L_BRAND_INK = "#1b3fb0"
L_BRAND_SOFT = "#e9f1ff"

# Fonts: the reference uses Space Grotesk + Inter Tight; fall back to system
# fonts when those aren't installed (can be bundled later for a pixel-match).
L_DISPLAY = '"Space Grotesk", "Segoe UI", -apple-system, sans-serif'
L_UI = '"Inter Tight", "Segoe UI", -apple-system, sans-serif'
L_MONO = '"JetBrains Mono", "SF Mono", Menlo, monospace'

# The signature multi-stop brand gradient (royal blue → indigo → cyan).
L_GRAD = ("qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #2f6bff, "
          "stop:0.38 #3b5bf5, stop:0.68 #4f46e5, stop:1 #0bb3e6)")
L_GRAD_BTN = "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2f6bff, stop:1 #2453ec)"
L_GRAD_BTN_HOVER = "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2657f0, stop:1 #1c45cf)"


LOGIN_STYLE = f"""
/* Two-panel login (light) */
/* All containers transparent so the panel backgrounds show through; the
   panel id-selectors below override this with their own backgrounds. */
QWidget {{ background: transparent; }}
#loginLeft {{ background: qradialgradient(cx:0.15, cy:0.0, radius:1.2, fx:0.15, fy:0.0,
              stop:0 #dce8ff, stop:0.6 {L_CANVAS}); }}
#loginRight {{ background: {L_GRAD}; }}
QLabel {{ background: transparent; color: {L_INK}; font-family: {L_UI}; }}

#logoMark {{ background: {L_GRAD}; color: #ffffff; font-family: {L_DISPLAY};
            font-weight: 700; font-size: 22px; border-radius: 14px; }}
#brandName {{ font-family: {L_DISPLAY}; font-weight: 700; font-size: 20px; color: {L_INK}; }}
#brandSub {{ color: {L_INK3}; font-size: 12px; }}
#welcome {{ font-family: {L_DISPLAY}; font-size: 28px; font-weight: 700; color: {L_INK}; }}
#welcomeSub {{ color: {L_INK2}; font-size: 14px; }}

#fieldLabel {{ color: {L_INK2}; font-size: 13px; font-weight: 600; }}
#fieldHint {{ color: {L_INK3}; font-size: 12px; }}
#loginLeft QLineEdit {{ background: {L_SURFACE2}; border: 1.5px solid {L_BORDER};
                       border-radius: 11px; padding: 11px 14px; color: {L_INK};
                       font-family: {L_UI}; font-size: 14px; }}
#loginLeft QLineEdit:focus {{ background: {L_SURFACE}; border: 1.5px solid {L_BRAND}; }}

#signinBtn {{ background: {L_GRAD_BTN}; color: #ffffff; border: 0; border-radius: 11px;
             padding: 13px; font-family: {L_UI}; font-size: 15px; font-weight: 700; }}
#signinBtn:hover {{ background: {L_GRAD_BTN_HOVER}; }}
#signinBtn:disabled {{ background: #9db8f0; color: #eef3fc; }}

#loginFoot {{ color: {L_INK3}; font-size: 11px; font-family: {L_MONO}; }}
#loginMsg {{ font-size: 13px; font-weight: 600; padding: 9px 12px; border-radius: 10px; }}
#loginMsg[state="ok"] {{ background: #e4f7ed; color: #0ea05a; }}
#loginMsg[state="err"] {{ background: #fdecec; color: #e0413c; }}

/* Right gradient panel content */
#heroTitle {{ color: #ffffff; font-family: {L_DISPLAY}; font-size: 30px; font-weight: 700; }}
#heroPara {{ color: rgba(255,255,255,0.92); font-size: 14px; font-family: {L_UI}; }}
#statNum {{ color: #ffffff; font-family: {L_DISPLAY}; font-size: 28px; font-weight: 700; }}
#statLabel {{ color: rgba(255,255,255,0.85); font-size: 12px; font-family: {L_UI}; }}
"""


# Extra light tokens
L_GREEN = "#0ea05a"
L_GREEN_SOFT = "#e4f7ed"
L_AMBER = "#e08600"
L_AMBER_SOFT = "#fdf2df"
L_RED = "#e0413c"
L_GRAD_SOFT = "qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #f0f6ff, stop:1 #e7eeff)"


# The logged-in app frame (light sidebar + top bar). Applied to AppWindow.
SHELL_STYLE = f"""
#sideNav {{ background: #ffffff; border-right: 1px solid {L_BORDER}; }}
#sideLogo {{ background: {L_GRAD}; color: #fff; font-family: {L_DISPLAY};
            font-weight: 700; font-size: 19px; border-radius: 12px; }}
#sideBrandName {{ font-family: {L_DISPLAY}; font-weight: 700; font-size: 18px;
                 color: {L_INK}; background: transparent; }}
#navGroup {{ color: {L_INK3}; font-size: 10px; font-weight: 700; letter-spacing: 1px;
            background: transparent; }}
#navItem {{ text-align: left; background: transparent; color: {L_INK2}; border: 0;
           border-radius: 12px; padding: 10px 12px; font-size: 13px; font-weight: 600; }}
#navItem:hover {{ background: {L_SURFACE2}; color: {L_INK}; }}
#navItem:checked {{ background: {L_GRAD}; color: #ffffff; }}
#acCard {{ background: {L_GRAD_SOFT}; border: 1px solid {L_BORDER}; border-radius: 13px; }}
#acTitle {{ color: {L_AMBER}; font-size: 11px; font-weight: 700; background: transparent; }}
#acSub {{ color: {L_INK3}; font-size: 11px; font-family: {L_MONO}; background: transparent; }}
#userAvatar {{ background: {L_GRAD}; color: #fff; font-family: {L_DISPLAY};
              font-weight: 700; font-size: 13px; border-radius: 17px; }}
#userName {{ color: {L_INK}; font-size: 13px; font-weight: 600; background: transparent; }}
#userRole {{ color: {L_INK3}; font-size: 11px; background: transparent; }}
#userLogout {{ background: transparent; color: {L_INK3}; border: 0; font-size: 15px; }}
#userLogout:hover {{ color: {L_BRAND}; }}
#topbar {{ background: #ffffff; border-bottom: 1px solid {L_BORDER}; }}
#crumbMuted {{ color: {L_INK3}; font-size: 13px; background: transparent; }}
#crumbCur {{ color: {L_INK}; font-size: 13px; font-weight: 600; background: transparent; }}
#bell {{ color: {L_INK2}; font-size: 15px; background: transparent; border: 0; }}
#syncPill {{ background: {L_GREEN_SOFT}; color: {L_GREEN}; border-radius: 999px;
            padding: 4px 11px; font-size: 11px; font-weight: 600; }}
"""


# Dashboard page (light).
DASH_STYLE = f"""
#dashPage {{ background: qradialgradient(cx:0.15, cy:0, radius:1.3, fx:0.15, fy:0,
            stop:0 #dce8ff, stop:0.5 {L_CANVAS}); }}
QWidget {{ background: transparent; }}
QLabel {{ background: transparent; color: {L_INK}; font-family: {L_UI}; }}
#pageTitle {{ font-family: {L_DISPLAY}; font-size: 26px; font-weight: 700; color: {L_INK}; }}
#pageSub {{ color: {L_INK2}; font-size: 13px; }}
#wkBtn {{ background: #ffffff; color: {L_INK2}; border: 1px solid {L_BORDER};
         border-radius: 11px; padding: 9px 15px; font-size: 13px; font-weight: 600; }}
#wkBtn:hover {{ background: {L_SURFACE2}; border-color: {L_BORDER_STRONG}; }}
#statCard, #panel {{ background: #ffffff; border: 1px solid {L_BORDER}; border-radius: 16px; }}
#statIcon {{ background: {L_GRAD_SOFT}; border: 1px solid {L_BORDER}; border-radius: 12px;
            font-size: 18px; }}
#statLabel2 {{ color: {L_INK3}; font-size: 11px; font-weight: 700; letter-spacing: 0.4px; }}
#statValue2 {{ font-family: {L_DISPLAY}; font-size: 28px; font-weight: 700; color: {L_INK}; }}
#panelTitle {{ font-family: {L_DISPLAY}; font-size: 16px; font-weight: 700; color: {L_INK}; }}
#pill7 {{ background: {L_BRAND_SOFT}; color: {L_BRAND_INK}; border-radius: 999px;
         padding: 4px 11px; font-size: 11px; font-weight: 600; }}
#bar {{ background: {L_GRAD}; border-radius: 6px; }}
#barDay {{ color: {L_INK3}; font-size: 11px; }}
#lsLabel {{ color: {L_INK2}; font-size: 13px; }}
QProgressBar {{ background: {L_INSET}; border: 0; border-radius: 999px; height: 6px; }}
"""


L_RED_SOFT = "#fdecec"

# Shared light building blocks reused by every converted page. Each light page
# sets objectName "lightPage" and applies a style = LIGHT_BASE (+ page extras).
LIGHT_BASE = f"""
#lightPage {{ background: qradialgradient(cx:0.12, cy:0, radius:1.4, fx:0.12, fy:0,
             stop:0 #dce8ff, stop:0.5 {L_CANVAS}); }}
QWidget {{ background: transparent; }}
QLabel {{ background: transparent; color: {L_INK}; font-family: {L_UI}; }}
#pageTitle {{ font-family: {L_DISPLAY}; font-size: 26px; font-weight: 700; color: {L_INK}; }}
#pageSub {{ color: {L_INK2}; font-size: 13px; }}
#fieldLabel {{ color: {L_INK2}; font-size: 13px; font-weight: 600; }}
#fieldHint {{ color: {L_INK3}; font-size: 12px; }}
QLineEdit, QComboBox {{ background: {L_SURFACE2}; border: 1.5px solid {L_BORDER};
    border-radius: 11px; padding: 10px 13px; color: {L_INK}; font-family: {L_UI}; font-size: 13px; }}
QLineEdit:focus, QComboBox:focus {{ background: {L_SURFACE}; border: 1.5px solid {L_BRAND}; }}
QComboBox::drop-down {{ border: 0; width: 24px; }}
QComboBox QAbstractItemView {{ background: {L_SURFACE}; color: {L_INK}; border: 1px solid {L_BORDER};
    border-radius: 8px; selection-background-color: {L_BRAND_SOFT}; selection-color: {L_BRAND_INK}; outline: 0; }}
#primary {{ background: {L_GRAD_BTN}; color: #fff; border: 0; border-radius: 11px;
    padding: 9px 16px; font-size: 13px; font-weight: 600; }}
#primary:hover {{ background: {L_GRAD_BTN_HOVER}; }}
#primary:disabled {{ background: #9db8f0; color: #eef3fc; }}
#ghost {{ background: {L_SURFACE}; color: {L_INK2}; border: 1px solid {L_BORDER}; border-radius: 11px;
    padding: 9px 14px; font-size: 13px; font-weight: 600; }}
#ghost:hover {{ background: {L_SURFACE2}; border-color: {L_BORDER_STRONG}; }}
#soft {{ background: {L_BRAND_SOFT}; color: {L_BRAND_INK}; border: 0; border-radius: 11px;
    padding: 9px 14px; font-size: 13px; font-weight: 600; }}
#remove {{ background: {L_SURFACE}; color: {L_RED}; border: 1px solid {L_BORDER}; border-radius: 8px;
    padding: 6px 12px; font-size: 12px; font-weight: 600; }}
#remove:hover {{ background: {L_RED_SOFT}; border-color: {L_RED}; }}
#statCard, #panel {{ background: #ffffff; border: 1px solid {L_BORDER}; border-radius: 16px; }}
#statIcon {{ background: {L_GRAD_SOFT}; border: 1px solid {L_BORDER}; border-radius: 12px; font-size: 18px; }}
#statLabel2 {{ color: {L_INK3}; font-size: 11px; font-weight: 700; letter-spacing: 0.4px; }}
#statValue2 {{ font-family: {L_DISPLAY}; font-size: 26px; font-weight: 700; color: {L_INK}; }}
#statValueAmber {{ font-family: {L_DISPLAY}; font-size: 26px; font-weight: 700; color: {L_AMBER}; }}
#panelTitle {{ font-family: {L_DISPLAY}; font-size: 15px; font-weight: 700; color: {L_INK}; }}
#fmtChip {{ background: {L_INSET}; color: {L_INK3}; border-radius: 7px; padding: 4px 10px;
    font-family: {L_MONO}; font-size: 11px; }}
#msg {{ font-size: 13px; font-weight: 600; padding: 9px 12px; border-radius: 10px; }}
#msg[state="ok"] {{ background: {L_GREEN_SOFT}; color: {L_GREEN}; }}
#msg[state="err"] {{ background: {L_RED_SOFT}; color: {L_RED}; }}
#pillGreen {{ background: {L_GREEN_SOFT}; color: {L_GREEN}; border-radius: 999px; padding: 3px 10px;
    font-size: 11px; font-weight: 600; }}
#pillBrand {{ background: {L_BRAND_SOFT}; color: {L_BRAND_INK}; border-radius: 999px; padding: 3px 10px;
    font-size: 11px; font-weight: 600; }}
#pillNeutral {{ background: {L_INSET}; color: {L_INK2}; border-radius: 999px; padding: 3px 10px;
    font-size: 11px; font-weight: 600; }}
QTableWidget {{ background: transparent; border: 0; gridline-color: transparent; }}
QHeaderView::section {{ background: transparent; color: {L_INK3}; border: 0;
    border-bottom: 1px solid {L_BORDER}; padding: 11px 8px; font-size: 11px; font-weight: 700; }}
QTableWidget::item {{ padding: 10px 8px; color: {L_INK}; border-bottom: 1px solid #eef2f8; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: #cdd9ec; border-radius: 5px; min-height: 30px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
"""

SMTP_STYLE = LIGHT_BASE


LEADS_STYLE = LIGHT_BASE + f"""
#pillSky {{ background: #e0f2fe; color: #0369a1; border-radius: 999px; padding: 3px 10px;
    font-size: 11px; font-weight: 600; }}
#statValueGreen {{ font-family: {L_DISPLAY}; font-size: 26px; font-weight: 700; color: {L_GREEN}; }}
#statValueRed {{ font-family: {L_DISPLAY}; font-size: 26px; font-weight: 700; color: {L_RED}; }}
#search {{ background: {L_SURFACE2}; border: 1.5px solid {L_BORDER}; border-radius: 11px;
    padding: 9px 13px; color: {L_INK}; font-size: 13px; }}
#search:focus {{ background: {L_SURFACE}; border: 1.5px solid {L_BRAND}; }}
"""


BODY_STYLE = LIGHT_BASE + f"""
#pickLink {{ color: {L_BRAND}; font-size: 11px; font-weight: 600; background: transparent; border: 0; }}
#segWrap {{ background: {L_INSET}; border-radius: 9px; }}
#segBtn {{ background: transparent; color: {L_INK2}; border: 0; border-radius: 7px;
    padding: 5px 12px; font-size: 12px; font-weight: 600; }}
#segBtn:checked {{ background: {L_GRAD_BTN}; color: #fff; }}
#editorTitle, #previewTitle {{ font-family: {L_DISPLAY}; font-size: 14px; font-weight: 700; color: {L_INK}; }}
#toolBar {{ background: {L_SURFACE}; }}
#toolBtn {{ background: transparent; color: {L_INK2}; border: 0; border-radius: 8px;
    padding: 4px; font-size: 13px; font-weight: 600; }}
#toolBtn:hover {{ background: {L_BRAND_SOFT}; color: {L_BRAND_INK}; }}
#toolBtn:checked {{ background: {L_BRAND_SOFT}; color: {L_BRAND_INK}; }}
#toolSel {{ background: {L_SURFACE}; border: 1px solid {L_BORDER}; border-radius: 8px;
    padding: 4px 8px; color: {L_INK2}; font-size: 12px; font-weight: 600; }}
#sepV {{ background: {L_BORDER}; }}
#modeNote {{ background: {L_SURFACE2}; color: {L_INK2}; font-size: 12px; padding: 10px 14px; }}
#editorSurface {{ background: {L_SURFACE}; border: 0; color: {L_INK}; font-size: 14px; }}
#codeArea {{ background: #0f1729; border: 0; color: #cbd5e1; font-family: {L_MONO}; font-size: 12px; }}
#previewPanel {{ background: {L_SURFACE2}; border: 1px solid {L_BORDER}; border-radius: 16px; }}
#envelope {{ background: {L_SURFACE}; border: 1px solid {L_BORDER}; border-radius: 12px; }}
#envSubject {{ color: {L_INK}; font-size: 13px; font-weight: 600; }}
#envMeta {{ color: {L_INK3}; font-size: 11px; font-family: {L_MONO}; }}
#envBody {{ background: {L_SURFACE}; border: 0; color: {L_INK}; font-size: 14px; }}
#dropzone {{ background: {L_SURFACE}; border: 1.5px dashed {L_BORDER_STRONG}; border-radius: 16px; }}
#dzTitle {{ font-family: {L_DISPLAY}; font-size: 14px; font-weight: 700; color: {L_INK}; }}
#dzInner {{ background: {L_SURFACE2}; border: 1px dashed {L_BORDER}; border-radius: 11px; }}
#dzHint {{ color: {L_INK2}; font-size: 12px; font-weight: 600; }}
#dzSub {{ color: {L_INK3}; font-size: 11px; }}
#dzFile {{ background: {L_GREEN_SOFT}; color: {L_GREEN}; border-radius: 8px; padding: 5px 10px;
    font-size: 11px; font-weight: 600; }}
#optTitle {{ font-family: {L_DISPLAY}; font-size: 15px; font-weight: 700; color: {L_INK}; }}
#mergeChip {{ background: {L_BRAND_SOFT}; color: {L_BRAND_INK}; border: 1px solid {L_BORDER};
    border-radius: 8px; padding: 5px 9px; font-family: {L_MONO}; font-size: 11px; }}
#mergeChip:hover {{ background: #dbe8ff; }}
QCheckBox {{ color: {L_INK2}; font-size: 13px; background: transparent; }}
"""


BODY_STYLE += f"""
#insertField {{ background: {L_SURFACE}; color: {L_BRAND_INK}; border: 1px solid {L_BRAND};
    border-radius: 9px; padding: 6px 12px; font-size: 12px; font-weight: 600; font-family: {L_MONO}; }}
#insertField:hover {{ background: {L_BRAND_SOFT}; }}
#insertField::menu-indicator {{ width: 0; }}
QMenu {{ background: {L_SURFACE}; border: 1px solid {L_BORDER}; border-radius: 8px; padding: 4px; }}
QMenu::item {{ padding: 6px 16px; border-radius: 6px; color: {L_INK2}; font-family: {L_MONO}; font-size: 12px; }}
QMenu::item:selected {{ background: {L_BRAND_SOFT}; color: {L_BRAND_INK}; }}
#pdfChip {{ background: {L_GREEN_SOFT}; color: {L_GREEN}; border-radius: 8px; padding: 5px 8px;
    font-size: 12px; font-weight: 600; }}
#pdfX {{ background: transparent; color: {L_GREEN}; border: 0; font-weight: 700; }}
#footerBar {{ background: {L_SURFACE2}; border-top: 1px solid {L_BORDER}; }}
#unsubLabel {{ color: {L_INK2}; font-size: 13px; }}
"""


BODY_STYLE += f"""
#footBtn {{ background: {L_SURFACE}; color: {L_INK2}; border: 1px solid {L_BORDER};
    border-radius: 10px; padding: 8px 12px; font-size: 12px; font-weight: 600; }}
#footBtn:hover {{ background: {L_SURFACE2}; border-color: {L_BORDER_STRONG}; }}
"""


TEMPLATES_STYLE = LIGHT_BASE + f"""
#tplIcon {{ background: {L_BRAND_SOFT}; border-radius: 8px; font-size: 14px; }}
#tplName {{ color: {L_INK}; font-weight: 600; font-size: 13px; }}
#pillText {{ background: {L_INSET}; color: {L_INK2}; border-radius: 999px; padding: 3px 10px;
    font-size: 11px; font-weight: 600; }}
"""
SUBJECTS_STYLE = LIGHT_BASE
HISTORY_STYLE = LIGHT_BASE
PROFILE_STYLE = LIGHT_BASE


SUBJECTS_STYLE = LIGHT_BASE + f"""
#cardTitle {{ font-family: {L_DISPLAY}; font-size: 15px; font-weight: 700; color: {L_INK}; }}
#codeText {{ color: {L_BRAND_INK}; font-family: {L_MONO}; font-size: 12px; font-weight: 600; }}
#subName {{ color: {L_INK}; font-weight: 600; }}
#subLine {{ color: {L_INK2}; }}
"""


CAMPAIGNS_STYLE = LIGHT_BASE + f"""
#pillAmber {{ background: {L_AMBER_SOFT}; color: {L_AMBER}; border-radius: 999px;
    padding: 3px 10px; font-size: 11px; font-weight: 600; }}
#setupCard {{ background: #ffffff; border: 1.5px solid #c9d8f5; border-radius: 16px; }}
#setupTitle {{ font-family: {L_DISPLAY}; font-size: 16px; font-weight: 700; color: {L_INK}; }}
#multiBtn {{ background: {L_SURFACE2}; border: 1.5px solid {L_BORDER}; border-radius: 11px;
    padding: 10px 13px; color: {L_INK}; font-size: 13px; text-align: left; }}
#multiBtn:hover {{ border-color: {L_BORDER_STRONG}; }}
#multiBtn::menu-indicator {{ subcontrol-position: right center; right: 10px; }}
#warn {{ background: {L_AMBER_SOFT}; border: 1px solid #f0d9a8; color: {L_AMBER};
    border-radius: 12px; padding: 12px 14px; font-size: 13px; }}
#rowMenu {{ background: {L_SURFACE}; color: {L_INK2}; border: 1px solid {L_BORDER};
    border-radius: 8px; padding: 4px 10px; font-size: 16px; font-weight: 700; }}
#rowMenu:hover {{ background: {L_SURFACE2}; }}
#rowMenu::menu-indicator {{ width: 0; }}
"""


# Light styling for popups (menus, combo dropdowns, tooltips). Popups are
# top-level windows that don't inherit a page's stylesheet, so this is applied
# on the QApplication (appended after the base) to keep them light everywhere.
POPUP_LIGHT = f"""
QMenu {{ background: {L_SURFACE}; border: 1px solid {L_BORDER}; border-radius: 8px; padding: 4px; }}
QMenu::item {{ padding: 6px 16px; border-radius: 6px; color: {L_INK2}; font-size: 13px; }}
QMenu::item:selected {{ background: {L_BRAND_SOFT}; color: {L_BRAND_INK}; }}
QMenu::indicator {{ width: 16px; height: 16px; left: 6px; }}
QComboBox QAbstractItemView {{ background: {L_SURFACE}; color: {L_INK};
    border: 1px solid {L_BORDER}; border-radius: 8px;
    selection-background-color: {L_BRAND_SOFT}; selection-color: {L_BRAND_INK}; outline: 0; }}
QToolTip {{ background: {L_INK}; color: #ffffff; border: 0; padding: 6px 9px; border-radius: 6px; }}
"""


HISTORY_STYLE = LIGHT_BASE + f"""
#statValueGreen {{ font-family: {L_DISPLAY}; font-size: 26px; font-weight: 700; color: {L_GREEN}; }}
"""
PROFILE_STYLE = LIGHT_BASE + f"""
#cardTitle {{ font-family: {L_DISPLAY}; font-size: 15px; font-weight: 700; color: {L_INK}; }}
#bigAvatar {{ background: {L_GRAD}; color: #fff; font-family: {L_DISPLAY}; font-weight: 700;
    font-size: 24px; border-radius: 30px; }}
#profName {{ font-family: {L_DISPLAY}; font-size: 18px; font-weight: 700; color: {L_INK}; }}
"""


# Light styling for the small dialogs (send progress, send test, schedule).
DIALOG_STYLE = f"""
QDialog {{ background: {L_CANVAS}; }}
QLabel {{ color: {L_INK}; font-family: {L_UI}; background: transparent; }}
#note, #info {{ color: {L_INK2}; font-size: 13px; }}
#banner {{ background: {L_AMBER_SOFT}; border: 1px solid #f0d9a8; color: {L_AMBER};
    font-weight: 700; padding: 9px 12px; border-radius: 10px; }}
#tally {{ color: {L_INK}; font-weight: 700; }}
QLineEdit, QComboBox, QDateTimeEdit {{ background: {L_SURFACE}; border: 1.5px solid {L_BORDER};
    border-radius: 11px; padding: 10px 12px; color: {L_INK}; font-size: 14px; }}
QLineEdit:focus, QComboBox:focus, QDateTimeEdit:focus {{ border: 1.5px solid {L_BRAND}; }}
QTextEdit {{ background: {L_SURFACE}; border: 1px solid {L_BORDER}; border-radius: 10px;
    color: {L_INK2}; font-family: {L_MONO}; font-size: 12px; }}
QPushButton, #primary {{ background: {L_GRAD_BTN}; color: #fff; border: 0; border-radius: 10px;
    padding: 10px 18px; font-size: 13px; font-weight: 600; }}
QPushButton:hover, #primary:hover {{ background: {L_GRAD_BTN_HOVER}; }}
QPushButton:disabled, #primary:disabled {{ background: #9db8f0; color: #eef3fc; }}
#ghost {{ background: {L_SURFACE}; color: {L_INK2}; border: 1px solid {L_BORDER};
    border-radius: 10px; padding: 9px 16px; font-size: 13px; font-weight: 600; }}
#ghost:hover {{ background: {L_SURFACE2}; }}
QProgressBar {{ background: {L_INSET}; border: 0; border-radius: 8px; text-align: center;
    color: {L_INK}; height: 20px; }}
QProgressBar::chunk {{ background: {L_GRAD_BTN}; border-radius: 8px; }}
#result {{ font-size: 13px; font-weight: 600; padding: 9px 12px; border-radius: 10px; }}
#result[state="ok"] {{ background: {L_GREEN_SOFT}; color: {L_GREEN}; }}
#result[state="err"] {{ background: {L_RED_SOFT}; color: {L_RED}; }}
"""
