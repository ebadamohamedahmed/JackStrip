import math
import sys
import os
import json
import base64
import hashlib
import re
import time
import datetime
from PySide6.QtWidgets import *
from PySide6.QtCore import QSize, Qt, QRectF, QPointF, QLocale, Signal, QTimer, QObject, QEvent, QSettings, QLockFile, QTranslator, QLibraryInfo, qVersion
from PySide6.QtGui import (QGuiApplication, QPainter, QColor, QFont, QFontMetrics, QFontMetricsF, QPen, QBrush,
                         QPageSize, QPageLayout, QCloseEvent, QIcon, QPixmap, QPalette,
                         QLinearGradient, QRadialGradient, QFontDatabase, QShortcut, QKeySequence)
from PySide6.QtPrintSupport import QPrinter, QPrintPreviewDialog, QPrintDialog, QPrinterInfo
from translations import TRANSLATIONS

ENCRYPTED_DB_FILE = 'patch_templates_library.enc'
DB_KEY = bytes.fromhex('70eb2084643cb1c291d35021ba5e3d6e5e484b740d6c1982f606c34743c1a038')   # template-library key (fixed: existing libraries must keep opening)

APP_NAME = 'JackStrip PRO'
APP_VERSION = 'V9.18'
UI_FONT = 'Segoe UI'      # resolved to the best installed UI font in apply_theme()

# 🌐 Interface language and theme (🌐 button). Only the program window changes: labels, project files, Excel files and printed pages stay the same.
LANGUAGES = {'en': 'English', 'ar': 'العربية'}
THEMES = {'dark': 'Dark', 'light': 'Light', 'system': 'As in Windows'}
LANG, THEME = 'en', 'dark'

def T(text, *args):
    """Interface text in the chosen language; {0}, {1} … are filled with args. A text without a translation stays English."""
    if LANG != 'en': text = TRANSLATIONS.get(LANG, {}).get(text, text)
    if args:
        if LANG == 'ar': args = [f'\u2068{a}\u2069' if isinstance(a, str) and a and '<' not in a else a for a in args]     # names keep their own direction
        text = text.format(*args)
    if THEME == 'light' and 'color:#' in text: text = re.sub(r'(?<=color:)#[0-9A-Fa-f]{6}', lambda m: C(m[0]), text)
    return text

# dark colour → colour of the light theme
LIGHT = {'#12151B': '#F1F4F8', '#E3E8F0': '#1B2433', '#1F2633': '#FFFFFF', '#334155': '#C3CBD8', '#1A2130': '#FFFFFF', '#141922': '#F6F8FB', '#252D3B': '#DAE0E9',
         '#FFFFFE': '#0F172A', '#7C8AA5': '#5A6880', '#22D3EE': '#0E7FA0', '#6B7894': '#5F6D85', '#2A3242': '#DAE0E9', '#1F2532': '#FFFFFF', '#2E3747': '#C9D1DD',
         '#DCE3EE': '#243044', '#283042': '#E9F0F7', '#3E4B62': '#9FB0C6', '#191E28': '#DDE5EF', '#5B6577': '#98A4B6', '#191D25': '#EDF0F5', '#5B2A31': '#EBB1B7',
         '#FF8F8F': '#B4232F', '#3A1C22': '#FDECEE', '#8B3A44': '#DB7A84', '#5D6A82': '#66748C', '#0E1118': '#FFFFFF', '#181D26': '#FFFFFF', '#F1F5F9': '#0F172A',
         '#0F1319': '#FFFFFF', '#2B3443': '#C9D1DD', '#3A475C': '#97A6BB', '#0C1016': '#FFFFFF', '#222A38': '#E6EBF2', '#0E1116': '#E8ECF2', '#222A37': '#D5DCE6',
         '#8B97AD': '#55627A', '#AEB8CA': '#3B475C', '#0D1015': '#E2E7EE', '#141820': '#EDF1F6', '#0B0E13': '#AAB4C3', '#9AA6BA': '#55627A', '#8E99AD': '#5A6880',
         '#22C55E': '#15803D', '#FFC233': '#A65A00', '#EF4444': '#C81E1E', '#F59E0B': '#A65A00'}

def C(colour): return LIGHT.get(colour.upper(), colour) if THEME == 'light' else colour

class _QtTexts(QTranslator):
    """Standard buttons of Qt's own dialogs."""
    def translate(self, context, text, note=None, n=-1):
        return TRANSLATIONS.get(LANG, {}).get('qt:' + text.replace('&', ''))              # None = not translated; '' would blank Qt's texts and page sizes
    def isEmpty(self): return False

def load_ui_settings(app):
    """Read language and theme and prepare Qt for them (direction, standard buttons, native title bars)."""
    global LANG, THEME
    st = _settings(); LANG = st.value('ui/language', 'en'); LANG = LANG if LANG in LANGUAGES else 'en'
    want = st.value('ui/theme', 'dark'); want = want if want in THEMES else 'dark'; hints = app.styleHints()
    if hasattr(hints, 'setColorScheme'): hints.setColorScheme({'dark': Qt.ColorScheme.Dark, 'light': Qt.ColorScheme.Light}.get(want, Qt.ColorScheme.Unknown))
    THEME = want if want != 'system' else 'light' if hints.colorScheme() == Qt.ColorScheme.Light else 'dark'
    app.setLayoutDirection(Qt.RightToLeft if LANG == 'ar' else Qt.LeftToRight)
    for t in getattr(app, '_translators', []): app.removeTranslator(t)
    app._translators = []
    if LANG != 'en':
        for t in (QTranslator(app), _QtTexts(app)):
            if isinstance(t, _QtTexts) or t.load('qtbase_' + LANG, QLibraryInfo.path(QLibraryInfo.TranslationsPath)): app.installTranslator(t); app._translators.append(t)

# 🎨 JackStrip identity — Ink/Slate surfaces, Signal Cyan accent, Tally Amber selection (see branding/BRAND.md)
ACCENT = '#22D3EE'   # Signal Cyan (JackStrip identity)
QSS = """
QMainWindow, QDialog { background: #12151b; }
QWidget { color: #E3E8F0; }
QToolTip { background: #1F2633; color: #E3E8F0; border: 1px solid #334155; border-radius: 6px; padding: 6px 8px; }

#TopBar { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1A2130, stop:1 #141922); border-bottom: 1px solid #252D3B; }
#Brand { font-size: 15pt; font-weight: 700; color: #FFFFFE; }
#BrandSub { font-size: 8.5pt; color: #7C8AA5; }
#BrandAccent { color: #22D3EE; }
#GroupCaption { font-size: 7.5pt; font-weight: 600; color: #6B7894; letter-spacing: 1px; }
#VSep { background: #2A3242; max-width: 1px; min-width: 1px; }

QPushButton { background: #1F2532; border: 1px solid #2E3747; border-radius: 8px; padding: 7px 13px; color: #DCE3EE; }
QPushButton:hover { background: #283042; border-color: #3E4B62; }
QPushButton:pressed { background: #191E28; }
QPushButton:checked { background: #22D3EE; border-color: #67E8F9; color: #06202A; }
QPushButton:disabled { color: #5B6577; background: #191D25; }
QPushButton#Primary { background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #3EE0F5, stop:1 #0891B2);
                      border: 1px solid #22D3EE; color: #06202A; font-weight: 700; padding: 8px 18px; }
QPushButton#Primary:hover { background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #67E8F9, stop:1 #06B6D4); }
QPushButton#Danger { background: transparent; border: 1px solid #5B2A31; color: #FF8F8F; }
QPushButton#Danger:hover { background: #3A1C22; border-color: #8B3A44; }
QRadioButton::indicator { width: 13px; height: 13px; border: 1px solid #5D6A82; border-radius: 7px; background: #0E1118; }
QRadioButton::indicator:checked { background: #22D3EE; border: 3px solid #0E1118; outline: none; }
QPlainTextEdit { background: #0E1118; border: 1px solid #2E3747; border-radius: 8px; padding: 6px; }
QPushButton#Square { padding: 6px 0px; min-width: 32px; max-width: 32px; }

QFrame#Card { background: #181D26; border: 1px solid #252D3B; border-radius: 12px; }
QLabel#CardTitle { font-size: 10.5pt; font-weight: 600; color: #F1F5F9; }
QLabel#CardHint { font-size: 8.5pt; color: #6B7894; }

QComboBox, QScrollArea, QSpinBox, QDoubleSpinBox, QLineEdit, QFontComboBox {
    background: #0F1319; border: 1px solid #2B3443; border-radius: 7px; padding: 5px 8px; min-height: 20px;
    selection-background-color: #0891B2; selection-color: #FFFFFF; }
QComboBox:hover, QSpinBox:hover, QDoubleSpinBox:hover, QLineEdit:hover { border-color: #3A475C; }
QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QLineEdit:focus { border-color: #22D3EE; }
QComboBox::drop-down { border: none; width: 22px; }
QComboBox QAbstractItemView { background: #181D26; border: 1px solid #2B3443; selection-background-color: #0891B2; outline: 0; padding: 4px; }

QLineEdit#InspectorEdit { font-size: 15pt; padding: 9px 14px; border-radius: 10px; border: 1px solid #0E7490; background: #0C1016; }
QLineEdit#InspectorEdit:focus { border: 2px solid #22D3EE; }
QLabel#InspectorPort { font-size: 11pt; font-weight: 700; color: #22D3EE; }

QTabWidget::pane { border: none; }
QTabWidget::tab-bar { left: 0px; }
QSpinBox::up-button, QDoubleSpinBox::up-button { subcontrol-origin: border; subcontrol-position: top right; width: 18px; border: none; background: transparent; }
QSpinBox::down-button, QDoubleSpinBox::down-button { subcontrol-origin: border; subcontrol-position: bottom right; width: 18px; border: none; background: transparent; }
QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover, QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover { background: #222A38; border-radius: 4px; }
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow { image: url("@ARROW_UP@"); width: 9px; height: 6px; }
QSpinBox::down-arrow, QDoubleSpinBox::down-arrow { image: url("@ARROW_DOWN@"); width: 9px; height: 6px; }
QComboBox::down-arrow { image: url("@ARROW_DOWN@"); width: 10px; height: 7px; margin-right: 6px; }
QTabBar::tab { background: transparent; color: #7C8AA5; padding: 8px 18px; margin-right: 2px; border-bottom: 2px solid transparent; font-weight: 600; }
QTabBar::tab:hover { color: #DCE3EE; }
QTabBar::tab:selected { color: #FFFFFE; border-bottom: 2px solid #22D3EE; }

QStatusBar { background: #0E1116; color: #7C8AA5; border-top: 1px solid #222A37; }
QStatusBar QLabel { color: #8B97AD; padding: 0 6px; }

QGroupBox { border: 1px solid #252D3B; border-radius: 10px; margin-top: 14px; padding-top: 8px; font-weight: 600; }
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 4px; color: #8B97AD; }
QDialog QLabel { color: #AEB8CA; }
QDialogButtonBox QPushButton { min-width: 84px; }

QTableView { gridline-color: #2E3747; }
QTableView::item { padding: 0 4px; }

QScrollBar:vertical, QScrollBar:horizontal { background: transparent; border: none; width: 10px; height: 10px; }
QScrollBar::handle { background: #2E3747; border-radius: 5px; min-height: 30px; min-width: 30px; }
QScrollBar::handle:hover { background: #3E4B62; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }
QMenu { background: #181D26; border: 1px solid #2B3443; padding: 4px; }
QMenu::item:selected { background: #0891B2; border-radius: 4px; }
"""



# 🖼️ JackStrip logo embedded in the code (PNG, base64) — always available: script, portable EXE, any folder
LOGO_PNG_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAQAAAAEACAMAAABrrFhUAAADAFBMVEUPFib3+fsAAAAi0+2KmKszQVUjKTjuRET+wjMixV6rt8ga"
    "IzOXpblmdYvQ2eR3hZm5w9IqM0PCzNh9jKFMV2igrsESQ1YYb4TK0t1YZHaAjqOgeH6kmHskKztsl4Vsm6nm6e2frMAjKTckKTke"
    "JTIfuNEkKztBS1sUW24kLDpjbHsLJSoiIi+BiZYcIzEYhZoeJTEjKjoAADESGCqKm2ir0JIdJDEQOkqirLkdJDJhbYGrsboAMzMn"
    "L0AYe5Ebk6odpr4gwtwmMD4YHixocX+Ik5sAAEAeJTIqKkAmLkDf4uYzyGpTqnlTssVExnbzxloTTWAoL0EmLkAoL0AoMEA9ZVk9"
    "aXhCTmBC0unmaGs8UlQ8U2FZenJZfItMh2tMjJ1RmXRSoLNJz+WKhn+aqoaz0qah0cGh1eXUsbrY0bboXmAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACvk6cRAAABAHRSTlP//wD/"
    "///9//////7///////7//////////////9D/////KJHO/1L//3H/DQ7/Kv+LtwUJ//9s//9R//8F8f//////Iv//BLoMl///////"
    "//9SoNPK/////////////////////////////wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA7TcSlQAACr5JREFUeNrtnWljo8gRhlkMnVgNwsh4VjghKyMNHh3WWFbi8bnHeM7d"
    "mdnskWRz3+f//wHphm6EuAQzDRZ01+dS1VsP1dUNWLIkl7Ib95vxt4vvHXBrbpndAuf7xbfjb9ybchVJxV1n3msHpwK+wS2zQBXW"
    "57z2ZuwBeK+/w6WjTNJWm4/CNL977bEE4A5v/eKlhpgP4XbosgFwM0aNDxpTfAgB9YEzvvlgALMxaGD1IQMwnn0QgFcNLj9E8Oq9"
    "ASy9ZpdPENx6y/cD4C4aXz5BsHDfA8B0CNpQfoAADG/KApg7T4HUGgNPnXk5AF5rLn/YBF4JANNhmy4/bYL0ZZAGYOa06/LTJnBm"
    "xQBMW1l/FoEkABcAqaUGHHczgBbXjwgAdxOAVtefRkBKrH+p1ZaYA1J8/ksSXwQkrq5/QGCaCWDYzv0vvhsOswB4PNSPCXjpAOYA"
    "SFwYAPM0AFwMgOQYkPgaAMkxIK1OQNzUjwm4cQDLBZA4MrBYxgB4PDVAdCcgAF4BrhoA7wSv1gCMOasfERhHAcwAfwDALAKAvwYI"
    "W8AHcAN4BABuQgBjvrYAuhGMQwAOhw2AD8QUgMtjA9DjoOTfBUhcmn9HgAEAXgGAAIDH5woga0DidwUEa0DidQ+g+4AkT3ldAXgN"
    "TBEAj9sGQC3gIQBDngEMEQCHZwCOLN3wOwLwEHghuXwDcCWeZyCegtKYbwBjacE3gCHvABaSwzcARwDgeRfE+6AAIAAIAAKAACAA"
    "CACF7Pd//KSAPf9pKftJKfv7zwrYH35XBQDz7U4x+8WPS9mPStnPdwvZV2+esgbw552dBgFACP7EFsDbnYYB2N19wxLAX3eaB2D3"
    "L+wA/HqniQB2f8UMwN+aCeAdKwClGmCLABRogWIA3jYVwBtGAH5oKoB3jADsNBXAV7wD2BUABID6Afzwz6/L1P/1b8vU/79/vNt6"
    "AP/u/rdM/d1uGQL/6f7rPgB8VMa63W459wqDfyQACAACgAAgAAgAAoAAIAAIAAIAGwAdW001yxikaBwYVrq73UkDwD44cwAXaqZZ"
    "KRqtbPeLJIAKgjMHoOaYltCo5bknAVQQnDWAfl5SPaFRz3PvxwFUEZw1gEFe0pOExpM890EcQBXBmS+BSU7SXkJjL8f7WXIJVBCc"
    "OYAv7Y2rNDqnstep/WUSQAXBKzgH7GlKml13U7fq7nWqt7aXfg5gHlwchAQAAUAAEAAEAOYAeoYeNWWQq3GgrHkbvXwATINXA6Cv"
    "x0zJ1ajE3ft5ANgGrwaAFk+qD3I0DhLeWh4AtsEFALEExBAU26AAIAAIAPwCGDAC0G8qgD4jANdNBXDNCMCkqQAmjACAQTMBDACr"
    "r8ycNBPACbPvDMFeEwH0ILuvzZmD5gEYmCy/OGn2mgagZ7L96iw8GTQJwOAEMv/2OJhc9wdNADDoX0/A/f1+gNbVSnir3a5aWfD7"
    "AWCqZhkBqgorCy5+QaJaACX/F3s590qDMwLw4ONS7h8/2JrgAoAAIAAIAAKAACDOAQKAWAICgAAgAAgAAoAAIM4BAoBYAgKAACAA"
    "CAACQFl78qiU+6MnWxNcvBoTAASADwYAVMuyreOiL6vNY+RtqWALgrMAoOpax7eDI82wNn0eWCfE+0BTbPNegzMBYF90VnagaZqR"
    "l9c8iXofaZpi3VtwJgAsrbNmWKSmZ7UfMGLeSKSmHN9LcCYAoIIS7WFbF6mk/6GP1Um4H/k1wdqDswFgakHGvWjeQGRa7006SXf/"
    "MmkGqDk4GwDqWs5VWl/kVcLdyPFWzFqDswEAiMSeb6u0JGv8Munp3sT9ENYYnA0AGLRoL7Q1kejXO9TYEs3xRu5GfcE3ACjqa9Ck"
    "fWTa5NgEpqVHsyq30RXtX1HivXdiIW/VVqIl2bUFz23rwgBUkrTf7/afg/Wd6yjIqkfclVBid89a37loSWZNwRkBUEKJe2psOVLs"
    "kazHtKJu93l81lONek3B2QCwwqSd+CfsUOMqqxZKfJbc7ck1PTRrCc4IgII14qS95Ad0in3fjLd0N/m1FaCRkg71WoKzAQDDpGmH"
    "EoVqtFadG7infXFNpRoNWENwRgDCJr1IPyESjXrYpL57v596ijWoRrWG4IwAGFQjDQs//fzhZw9iWffJKdTsEPfwr/t/+dnDzz+F"
    "kZJ8jXYNwRkB0DrBMt2jDy2/8P+bwuNwvyIa1fA+xddIv7n42Pf+4smqq32Neg3B2QCA5M6rR8fOQ/L/JB7R2eMP6n3Doqs00EiC"
    "PyLeD+kqJhqN6oMzAmBSjc/Wk4ZZkxp991hFtCSLXNJgUFUanCUAnNWKdh02SPsuoG7TRe17d0j/hN6PYxpB5cFrBbC/prGTrfGY"
    "XNIyAN4zOCMATw9I1klWl5KkkS7FJWV2aXBJgy6tNDirIRho7OwZWXNqTeOElpQ5pwJvvfrgzLZBIrKTtVMFSelORUuyM3YqZU1j"
    "pcFZHYSOSNqMswpNSs4qtCSFOjxYP6uQiqwagrM6CmtHsaxrM5JIDKkrVGTqPVlYkVlDcFY3Q5pGLtNxXlJKfaIRkWklqfGKKg3O"
    "6nbYoCIvkh+ww6Rm5EAeiEzqANj7EFdk1xKcEQAV35Md4LxKfHuxFLLvRJIearSmuBBoJCqqNjirR2L4nixQqa3HvqLQo0n9kgKV"
    "enJFBxLtmoIzAuDflvt5Dy4ib5+OlfSkBnE/ODiIvK6D+so7eo0qDc4IAL7LWpmBHkVDU50oEYlrbzFNJeKt6KoJ0YNuI+pt1Rac"
    "EQA0jrW4BTkP06Cjq5fhjr0TPVppcEYAoP/j7YmUyn4g8Tcp4zvFm0iMv8OtNDgjAGTGxI3kTDbdVao3cQe1BmcEAL17ycyZ9gjS"
    "SngfEm8b1hycEQA0rGIpSc6MoaseptSTPaIqDc4IgKQah6G+ICXOmcUc2tQ7dNf1K/NegjMCgCawsR/KC1ouLwS42o+66+n9XE9w"
    "RgDQvLL0lUATbvylHHul0Lq91+CMAODEJv5/LmbRDwPsbppwC4IzAtAaE38rLAA4fANwBIAF3wAW0oLrbQAMpTHfAMaSxzcAT5rz"
    "DcCVzvgG8EKSed4HoSNL8hDwvAkgADxPQeAhAFOeASwRAI6HABoBGAC/QwCNAAzgkl8Acx+AzOsjAQjlAMAppy0ATgkAl1cALgEg"
    "j7hcA3AkUwDnXLYAOA8BnPE4BiE8CwFw2QJBAxAAU/5aAIJpBACHLUAagAKY8dYCEMzWAHB3HgaX8jqAJV/vB+BiGQMg8/VwFN8G"
    "xQBwdUfg3wXEAZzxcyCGo7MUAPIdLzsBBHdyGgBudoJwB4gD4OThGH4QlgHgbMQBARAZAHEA8sxpPQHgzORsAPKy7VsBHE3lPADy"
    "HMJ2PwSYy/kA2k0gWX8SgDxv7yQEo0T9KQDkZVsnIXCmchEA8qydPQBGM7kYAPnstH2nYghOz+SiANCpuG2jEMLL9EozAMh37VoG"
    "YHQnlwPQqmWQ1f65AFATvGwHAghe3mVXmQNAXl7C5iNAJVwu5fcDgF6YnDccAZJ/Ps0tMR8ARgCai2Bz+ZsBoGl4PmokAwjA6Pxs"
    "Y3mbAeC/oDhFCGCztn0AT90itRUCgG+RTkdNgQDxtT+dFyysKAC8KXgYAsawnSCwLqxvdOoti1dVAgC2F+7lePhyNAJ+qm0yCEaj"
    "l8PxpfuiXEX/B+oUQU0lovqCAAAAAElFTkSuQmCC"
)
LOGO_SMALL_PNG_B64 = (   # bolder variant for 16-48 px (taskbar, title bar)
    "iVBORw0KGgoAAAANSUhEUgAAADAAAAAwCAYAAABXAvmHAAAIpklEQVR42t2aaWxU1xXHf2+bsWfzeLwMtvEyGAOOzZZVLEnYSUE0"
    "bcElJIGUbI2IVCltVbU0alEVJar6IYuUD23aKkvTRtlaSEkcwEkMOAkpYHC9YBNDxoYBY2zP2GPPzFv7AXCY2tj+kKaenKcnPd37"
    "f/ed5Z5zz73nCVyD1m96qKL9dOcGXdVW6YZRrGoJv2Ui8zWQIKLbFHuXLElB2absKQ0UvvnW315oGhX73w3zF63MNzThqXBf5F5d"
    "10XdMDBNk/8HiaKILEnIimx4vRl/kRRre33d3tA1Bbh+0dpbh/qjb4T7I35dN5hMJMsSXk9Gl8Pjqjpat/vACAGuX7T21kg4sjcc"
    "jtiZxOT1ZiQyvBkrrwghAMyfvzJ/UFeP9vT2+kkByvL5upyy7fr6+r0hEUCTrKci/WE/WKTCHekP+3XZfBJAWL/poYrPDh9rGBqK"
    "iaQQOR0O46Yb586V29uDG3RVF7EuO4tN4daXXqE9O5+x3Hhf4ldkxxrG/VDkt95xMcdvLuZHyxPX7JcEidJwNgceeQdd1QHQVE06"
    "dapjvaxp2irNMK7wz6oHtlLny4dxIqdkxRGMwfFVNWQbF2LoCaJmfEzMUfcgy7eupPr3710SwDBQVXW1rOlasWl+qWtv3pRJO20y"
    "8ryX/QBM00DT9SIxoal+UpTURMIvYglyqgpgCYIiY1lgWcON2ZEe3i5xjb/Mm4+jWrFxcfbnRWDsADdPtng7Sxl3rH98siuJVywL"
    "2RqeVZedU9eZZZ9IRJ2a9N41BQ1MICQCsyaSThhi0jetcVWTAiR/ucJdLdeknfUjeP0GWMCa5EofzQhXPae+BSwuXaljACvpeYQF"
    "DMOctMyPxtsIAar31KBq2uRLGzSN6j01Izf1hdNvsAYGokmN5bPKuGP1ciRxcriIYZpUv19Dy4mTSe1ut2t0AVKF3G7XyFSCFIuo"
    "34SFLDkbTS0TfANSidQX4MpKfK0LUcDhcjIeTlJk7Glp4+Ls6WlIsjw2SgCHywkC444nX/sIL5MNd91NRWUlgijR3d1D3f6POFBb"
    "g6Hrw7iSaaVUbdxEUXExmm7S0dHB3urdNDUc+3KxEQRuXrCQNWvX4cvOJhZL0HriBLt3vc350NlhnGKzsWbdnSxctJh0h5NI/wD1"
    "Rw7z/u6dDEZHD/WSJzNvh5pQkxp9WVnseOJJZleWY7cphHsvkunzUVBUQlZ2Li2NDViWxZx58/nZ9u0UF03F0FWGBgfIzsmlpHQG"
    "mqbRGfwCgO9VbWTzls1M8efQH+lDFASyc/3MKK+ksyNIpK8PSZL46c+3s3TpErweN709F3C7XPinFBAom0lzQwOamsyn3WYb3QKb"
    "Nt+HPzeLQ5/U8dwzz6KqKr4sHz94+FGKA9Monz2X9tYTbNl6Px5XOi/+6Y/s2rkLgOkzZrD5/ke4acEiWluacblcrF23Dlmw2PH4"
    "L2lsbATg9mXLWbnmOyxdeQev/vkP3LZsBdddV0531zme2LGDC93d2BSF7997H9PKylm8ZBnv/3PnaE6cfO5osylcV1FJNDrAs08/"
    "jVUyDfe2xwgbFq+/+jKSJFJUEqCwpBiv10v9kcPs2rkL+5IVuLY8yOcnT1Kz5z1EUaKgsJCK2XOQJZHXX3uNxqYmXFsexL5kBbUf"
    "1NB2ohmn00VmVjZz5s1DkSWee+ZpLmo67m2PYQVKee2VF4nHYxQWB5AkccQ56YgolJHpwzBNgqeDaJqOo+oeHBs3Y19wG6Eznaiq"
    "htPlxpeVjabrtLZdyk/cj/4E5wPbkKbkc6YjiGHoV+EM2k6eRM4rwPnANtzbfgxwGWfgdLnw+bKJJ1ROtZ/GvvA2HBs3k77hbnRd"
    "53wohGEapDuco+0HklOJ3p6LRKNDeLNysKelEX3pBbT2NuL791FYXEIiEaf7Qhfnz4UYHIpTWHzp2KH/qV8j5edjnA8xdckKYrEY"
    "vT092G02ooMxAqVlNDb+nf7f/QYjdKnI4s/LJxaPEQmHCQaDZPq8lJZN5/PafQgeD4mDtdjsdjyeDPrCfQwORkfs3iW315/kxKZp"
    "4snwkje1kMKiIlo/+5TBo/8iL9fP6rV3Ek8kOHb4M0KdQcpmVVBQWIwkSbR/XIvW2kJ5xRxuWXw7kXCEI4fq6O25SOW8GwmUTqf7"
    "Qhdn93+IcLGLxUtXUBKYTujMGZqOH8EwTALTZ1JWNoPTrS301B3AaZqs/e4GbPZ0mhsbONvxxQgnFvKnzdUG+qNJzpzucHDP1ofJ"
    "yclFEAWiAwNYFvT399Pa0sSnBz8Cy6KgsJiqu7fgcDowdJN4PIamaUQiET49WEt7WwsAN9yykGWrvoWiKCTicXTDIBYborenhw+q"
    "d9Pb040gCHx7/V3MqqhEliUGo5e0HR2IEgqdoebdd1DV5BNsj8elSTn+4h8ODcU8V3fomkbj8XoSCRVdN9A0nY7gF9QfPkTTsSPD"
    "udNAf4TmxgYsBHTDYHBwkNOnPueT/R8maevc2U6Cp08hCCKGadHbc5GTrS3UfbiP/kh4GNfW0kRfby+GaWJaFqGzZ2n+9zEOHaxF"
    "09RR0mn3OWFG5YK6rgvdC8eqRAqCgDWBhG8iuK9qLFEU8efmfCzaZGWPJEtjFnVMy5pQ8WciuK9qLFmWUSS5WgyUBt5UJNlMkfLY"
    "8C1LslFUUvSW1NZyvLuwaGbpUHxormmmxr5AUWR8md5XDh149wURwFKsX3gzMrpSRf0ZGZ7zgk3cPrwfaK2vC3lcziqf15uY7Nr3"
    "eTPjjjR7VWt9XQhAutLRdS7YURCYWSvL8hpVU12TbTopikxmZmZXmjNt3YnjdQeH0+mrQd3ngh1TigJ/dac7sk3DmA2IlmVNKOz9"
    "r372sNkU0uw2Iysz82UlXdnYdqyuacy/Va7Q6nWbKjo7zqxP6InVumYUJVTVj2UpXwvjAppis3fJitRhk5Xq/Pz8t2ree6N5NOx/"
    "AAwuvXooyap7AAAAAElFTkSuQmCC"
)
_LOGO_PM = None
_LOGO_SMALL_PM = None

def logo_pixmap():
    global _LOGO_PM
    if _LOGO_PM is None:
        _LOGO_PM = QPixmap(); _LOGO_PM.loadFromData(base64.b64decode(LOGO_PNG_B64), 'PNG')
    return _LOGO_PM

def logo_small_pixmap():
    global _LOGO_SMALL_PM
    if _LOGO_SMALL_PM is None:
        _LOGO_SMALL_PM = QPixmap(); _LOGO_SMALL_PM.loadFromData(base64.b64decode(LOGO_SMALL_PNG_B64), 'PNG')
    return _LOGO_SMALL_PM

def logo_icon():
    ic = QIcon()
    for s in (16, 20, 24, 32, 40, 48, 64, 128, 256):
        src = logo_small_pixmap() if s <= 48 else logo_pixmap()
        ic.addPixmap(src.scaled(s, s, Qt.KeepAspectRatio, Qt.SmoothTransformation))
    return ic

def logo_label(size, widget_dpr=1.0):
    """Crisp logo QLabel on high-DPI screens."""
    dpr = max(1.0, float(widget_dpr))
    src = logo_small_pixmap() if size <= 48 else logo_pixmap()
    pm = src.scaled(int(size * dpr), int(size * dpr), Qt.KeepAspectRatio, Qt.SmoothTransformation)
    pm.setDevicePixelRatio(dpr)
    lb = QLabel(); lb.setPixmap(pm); lb.setFixedSize(size, size); return lb

def dark_title_bar(widget):
    """Windows 10/11: ask DWM for a dark title bar so it matches the theme (no-op elsewhere)."""
    if sys.platform != 'win32': return
    try:
        import ctypes
        hwnd = int(widget.winId()); val = ctypes.c_int(int(THEME == "dark"))
        for attr in (20, 19):   # DWMWA_USE_IMMERSIVE_DARK_MODE (20 on Win10 20H1+/Win11, 19 on older builds)
            if ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, attr, ctypes.byref(val), ctypes.sizeof(val)) == 0:
                break
    except Exception:
        pass

SPIN_FIX = qVersion() == '6.12.0'          # this Qt version draws the number on the frame of a spin box; right again in 6.12.1

class _WindowPolish(QObject):
    """Gives every top-level window (main, dialogs, print preview, message boxes) the dark title bar."""
    def eventFilter(self, obj, ev):
        if ev.type() == QEvent.Show and isinstance(obj, QWidget) and obj.isWindow() and not obj.property('_polished'):
            obj.setProperty('_polished', True); dark_title_bar(obj)
        elif SPIN_FIX and ev.type() == QEvent.Show and isinstance(obj, QAbstractSpinBox) and obj.layoutDirection() == Qt.LeftToRight:
            obj.lineEdit().setTextMargins(8, 0, 0, 0)
        return False


# ─────────────────────────────────────────────────────────────
# 🚀 Branded loading splash (JackStrip identity)
# ─────────────────────────────────────────────────────────────
SPLASH_W, SPLASH_H = 640, 380

def paint_splash(p, w, h, progress=None, message='', show_bar=True):
    """Draws the JackStrip splash. Used by the Qt splash and to export splash.png for the EXE bootloader."""
    p.setRenderHint(QPainter.Antialiasing); p.setRenderHint(QPainter.TextAntialiasing)
    p.setRenderHint(QPainter.SmoothPixmapTransform)
    g = QLinearGradient(0, 0, w, h); g.setColorAt(0, QColor('#141C2E')); g.setColorAt(1, QColor('#0B1220'))
    p.fillRect(QRectF(0, 0, w, h), g)
    p.setPen(QPen(QColor(255, 255, 255, 10), 1.2))               # dot grid
    for gx in range(16, w, 22):
        for gy in range(16, h, 22): p.drawPoint(gx, gy)
    tally = ['#22D3EE', '#FFC233', '#EF4444', '#22C55E']          # tally stripe on top
    for i, c in enumerate(tally): p.fillRect(QRectF(i * w / 4, 0, w / 4 + 1, 5), QColor(c))
    lp = logo_pixmap()
    p.drawPixmap(QRectF(44, 92, 150, 150), lp, QRectF(lp.rect()))
    f = QFont(UI_FONT); f.setPixelSize(54); f.setWeight(QFont.ExtraBold); p.setFont(f)
    fm = QFontMetricsF(f); jx = 218; by = 160
    p.setPen(QColor('#FFFFFF')); p.drawText(QPointF(jx, by), 'Jack')
    p.setPen(QColor('#22D3EE')); p.drawText(QPointF(jx + fm.horizontalAdvance('Jack'), by), 'Strip')
    f2 = QFont(UI_FONT); f2.setPixelSize(15); f2.setWeight(QFont.DemiBold); f2.setLetterSpacing(QFont.AbsoluteSpacing, 2.5)
    p.setFont(f2); p.setPen(QColor('#8B97AD')); p.drawText(QPointF(jx + 3, by + 30), 'PATCHBAY LABEL STUDIO')
    f3 = QFont(UI_FONT); f3.setPixelSize(14); p.setFont(f3); p.setPen(QColor('#AEB8CA'))
    p.drawText(QPointF(jx + 3, by + 62), f'PRO  ·  {VERSION_TEXT}')
    # footer
    f4 = QFont(UI_FONT); f4.setPixelSize(11); p.setFont(f4); p.setPen(QColor('#5D6A82'))
    p.drawText(QRectF(44, h - 34, w - 88, 16), Qt.AlignLeft | Qt.AlignVCenter, 'Ebada Broadcast Edition')
    p.drawText(QRectF(44, h - 34, w - 88, 16), Qt.AlignRight | Qt.AlignVCenter, 'Print at 100 % · actual size')
    if show_bar:
        bar = QRectF(44, h - 78, w - 88, 6)
        p.setPen(Qt.NoPen); p.setBrush(QColor('#1F2937')); p.drawRoundedRect(bar, 3, 3)
        if progress is not None:
            fill = QRectF(bar.x(), bar.y(), bar.width() * max(0.0, min(1.0, progress)), bar.height())
            gg = QLinearGradient(fill.left(), 0, fill.right(), 0); gg.setColorAt(0, QColor('#0891B2')); gg.setColorAt(1, QColor('#22D3EE'))
            p.setBrush(gg); p.drawRoundedRect(fill, 3, 3)
        f5 = QFont(UI_FONT); f5.setPixelSize(12); p.setFont(f5); p.setPen(QColor('#8B97AD'))
        p.drawText(QRectF(44, h - 104, w - 88, 18), Qt.AlignLeft | Qt.AlignVCenter, message)
    p.setPen(QPen(QColor(255, 255, 255, 25), 1)); p.setBrush(Qt.NoBrush); p.drawRect(QRectF(0.5, 0.5, w - 1, h - 1))


class JackSplash(QSplashScreen):
    """Qt splash with live progress. Stays at least MIN_SECONDS so it never just flickers."""
    MIN_SECONDS = 1.2

    def __init__(self):
        dpr = 1.0
        scr = QGuiApplication.primaryScreen()
        if scr: dpr = max(1.0, scr.devicePixelRatio())
        pm = QPixmap(int(SPLASH_W * dpr), int(SPLASH_H * dpr)); pm.setDevicePixelRatio(dpr); pm.fill(Qt.transparent)
        super().__init__(pm, Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint)
        self._p, self._msg, self._t0 = 0.0, 'Starting…', time.monotonic()

    def drawContents(self, painter):
        paint_splash(painter, SPLASH_W, SPLASH_H, self._p, self._msg)

    def step(self, progress, message):
        self._p, self._msg = progress, message
        self.repaint(); QApplication.processEvents()

    def finish_when_ready(self, window):
        left = self.MIN_SECONDS - (time.monotonic() - self._t0)
        if left > 0:
            self.step(1.0, 'Ready'); QTimer.singleShot(int(left * 1000), lambda: self.finish(window))
        else:
            self.finish(window)


def export_splash_png(path):
    """Static image for PyInstaller's bootloader splash (shown while the single-file EXE unpacks)."""
    im = QPixmap(SPLASH_W, SPLASH_H); im.fill(Qt.transparent)
    p = QPainter(im); paint_splash(p, SPLASH_W, SPLASH_H, progress=None, message='', show_bar=True); p.end()
    return im.save(path)


def close_bootloader_splash():
    try:
        import pyi_splash   # exists only inside a PyInstaller build that has a splash
        pyi_splash.close()
    except Exception:
        pass


# ─────────────────────────────────────────────────────────────
# 📐 Printer calibration — per-printer X/Y scale correction
# ─────────────────────────────────────────────────────────────
CAL_REF_X = 200.0          # mm, horizontal ruler on the test page
CAL_REF_Y = 150.0          # mm, vertical ruler on the test page
CAL_WARN = 0.03            # > 3 % usually means "Fit to page" was used
CAL_LIMIT = 0.05           # > 5 % is rejected

def _settings():
    return QSettings(QSettings.IniFormat, QSettings.UserScope, 'Ebada', 'JackStrip')

# 🖨 Paper size for Print / Export PDF (always landscape). Remembered between sessions.
PAPER_SIZES = {'A4': QPageSize.A4, 'A3': QPageSize.A3}

def get_paper():
    p = _settings().value('print/paper', 'A4')
    return p if p in PAPER_SIZES else 'A4'

def set_paper(name):
    if name in PAPER_SIZES:
        _settings().setValue('print/paper', name)

def make_print_printer(paper=None):
    """Printer used by Print / Export PDF: chosen paper size (A4 / A3), landscape."""
    ptr = QPrinter(QPrinter.HighResolution)
    ptr.setPageSize(QPageSize(PAPER_SIZES.get(paper or get_paper(), QPageSize.A4)))
    ptr.setPageOrientation(QPageLayout.Landscape)
    return ptr

def diagonal_fit(strip_mm, rows, label_h, avail_w, avail_h, max_angle=40.0):
    """Smallest rotation (degrees, 0.5° steps) at which a whole printed part fits the page, or None.
    The part is the strip(s) with title and jack guides, in mm: x 0…strip_mm, y −4…5+rows·(label_h+15)−8.
    Returns (angle, (min_x, min_y, width, height)) of the rotated part's bounding box in mm."""
    y0, y1 = -4.0, 5.0 + rows * (label_h + 15.0) - 8.0
    a = 0.5
    while a <= max_angle:
        t = math.radians(a); ca, sa = math.cos(t), math.sin(t)
        pts = [(x * ca + y * sa, -x * sa + y * ca) for x in (0.0, strip_mm) for y in (y0, y1)]
        xs = [q[0] for q in pts]; ys = [q[1] for q in pts]
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        if w <= avail_w and h <= avail_h:
            return a, (min(xs), min(ys), w, h)
        a += 0.5
    return None

def _cal_key(name):
    return 'calibration/' + hashlib.sha1(name.encode('utf-8')).hexdigest()[:16]

def is_virtual_printer(ptr):
    """PDF / XPS / OneNote outputs are exact 1:1 files — never corrected."""
    if ptr.outputFormat() == QPrinter.PdfFormat: return True
    n = (ptr.printerName() or '').lower()
    return any(k in n for k in ('pdf', 'xps', 'onenote', 'fax'))

def factors_from_measurement(meas_x, meas_y, ref_x=CAL_REF_X, ref_y=CAL_REF_Y):
    """Measured length on paper → scale factor that makes the next print exact."""
    return ref_x / float(meas_x), ref_y / float(meas_y)

def get_calibration(name):
    if not name: return None
    s = _settings(); k = _cal_key(name)
    if s.value(k + '/printer') != name: return None
    try:
        return {'printer': name, 'sx': float(s.value(k + '/sx')), 'sy': float(s.value(k + '/sy')),
                'meas_x': float(s.value(k + '/meas_x')), 'meas_y': float(s.value(k + '/meas_y')),
                'date': str(s.value(k + '/date', ''))}
    except (TypeError, ValueError):
        return None

def set_calibration(name, meas_x, meas_y):
    sx, sy = factors_from_measurement(meas_x, meas_y)
    if abs(sx - 1) > CAL_LIMIT or abs(sy - 1) > CAL_LIMIT:
        raise ValueError(T('Correction larger than 5 % — reprint the test page at Actual size (100 %).'))
    s = _settings(); k = _cal_key(name)
    for key, val in (('printer', name), ('sx', sx), ('sy', sy), ('meas_x', meas_x), ('meas_y', meas_y),
                     ('date', datetime.date.today().isoformat())):
        s.setValue(f'{k}/{key}', val)
    s.sync()
    return sx, sy

def clear_calibration(name):
    s = _settings(); s.remove(_cal_key(name)); s.sync()

def calibration_for(ptr):
    """(sx, sy, status text) to use for this printer."""
    if is_virtual_printer(ptr):
        return 1.0, 1.0, 'PDF output: exact 1:1 (print the PDF at Actual size)'
    c = get_calibration(ptr.printerName())
    if not c:
        return 1.0, 1.0, f'Printer "{ptr.printerName()}" NOT calibrated: measure the 100 mm line'
    return c['sx'], c['sy'], (f'Calibrated for "{c["printer"]}": X x{c["sx"]:.4f}  Y x{c["sy"]:.4f}  ({c["date"]})')

def paint_calibration_page(ptr, ref_x=CAL_REF_X, ref_y=CAL_REF_Y):
    """Uncorrected test page: 200 mm horizontal and 150 mm vertical rulers with 1/5/10 mm ticks."""
    p = QPainter(ptr); p.setLayoutDirection(Qt.LeftToRight)
    mx, my = ptr.logicalDpiX() / 25.4, ptr.logicalDpiY() / 25.4
    ph_mm = ptr.pageRect(QPrinter.DevicePixel).height() / my
    if ph_mm < ref_y + 32: ref_y = 100.0
    x0, y0 = 30.0, 22.0                          # horizontal ruler origin (mm)
    vx, vy0 = 15.0, 30.0                         # vertical ruler origin (mm)
    pen = QPen(QColor('#000000'), 0.25 * mx, Qt.SolidLine, Qt.FlatCap); p.setPen(pen)
    p.drawLine(QPointF(x0 * mx, y0 * my), QPointF((x0 + ref_x) * mx, y0 * my))
    fn = QFont(UI_FONT); fn.setPixelSize(int(2.4 * my)); p.setFont(fn)
    for i in range(int(ref_x) + 1):
        L = 6 if i % 10 == 0 else (4 if i % 5 == 0 else 2.2)
        p.drawLine(QPointF((x0 + i) * mx, y0 * my), QPointF((x0 + i) * mx, (y0 + L) * my))
        if i % 10 == 0:
            p.drawText(QRectF((x0 + i - 5) * mx, (y0 + 6.5) * my, 10 * mx, 3.5 * my), Qt.AlignCenter, str(i))
    p.drawLine(QPointF(vx * mx, vy0 * my), QPointF(vx * mx, (vy0 + ref_y) * my))
    for i in range(int(ref_y) + 1):
        L = 6 if i % 10 == 0 else (4 if i % 5 == 0 else 2.2)
        p.drawLine(QPointF(vx * mx, (vy0 + i) * my), QPointF((vx + L) * mx, (vy0 + i) * my))
        if i % 10 == 0:
            p.drawText(QRectF((vx + 6.5) * mx, (vy0 + i - 1.75) * my, 10 * mx, 3.5 * my), Qt.AlignLeft | Qt.AlignVCenter, str(i))
    ft = QFont(UI_FONT); ft.setPixelSize(int(4.2 * my)); ft.setBold(True); p.setFont(ft)
    p.drawText(QPointF(40 * mx, 50 * my), 'JackStrip printer calibration')
    fb = QFont(UI_FONT); fb.setPixelSize(int(3.0 * my)); p.setFont(fb)
    lines = [f'Printer: {ptr.printerName()}', f'Date: {datetime.date.today().isoformat()}', '',
             f'1. This page must be printed at ACTUAL SIZE / 100 % (no "Fit to page").',
             f'2. Measure the HORIZONTAL ruler from 0 to {int(ref_x)} with a steel rule or caliper.',
             f'3. Measure the VERTICAL ruler from 0 to {int(ref_y)}.',
             '4. Enter both values (to 0.1 mm) in JackStrip > Calibrate printer, then Save.',
             '', 'Every later print on this printer is corrected automatically.']
    for k, t in enumerate(lines):
        p.drawText(QPointF(40 * mx, (58 + k * 5.2) * my), t)
    p.end()
    return ref_x, ref_y


class CalibrationDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(T('Printer calibration')); self.resize(560, 470)
        self.ref_x, self.ref_y = CAL_REF_X, CAL_REF_Y
        lay = QVBoxLayout(self); lay.setContentsMargins(18, 16, 18, 16); lay.setSpacing(12)
        intro = QLabel(T('Printers often scale by 0.3–1 % even at "Actual size". Print the test page, measure the two rulers, and JackStrip will correct every later print on that printer.'))
        intro.setWordWrap(True); lay.addWidget(intro)
        form = QFormLayout(); form.setSpacing(10)
        self.cmb = QComboBox(); self.cmb.addItems(QPrinterInfo.availablePrinterNames() or [T('(no printer found)')])
        dflt = QPrinterInfo.defaultPrinterName()
        if dflt: self.cmb.setCurrentText(dflt)
        self.cmb.currentTextChanged.connect(self._refresh)
        form.addRow(T('Printer:'), self.cmb)
        self.lbl_state = QLabel(); self.lbl_state.setWordWrap(True); form.addRow(T('Current:'), self.lbl_state)
        self.b_test = QPushButton(T('🖨  Print test page')); self.b_test.clicked.connect(self._print_test)
        form.addRow(T('Step 1:'), self.b_test)
        self.sp_x = QDoubleSpinBox(); self.sp_x.setDecimals(2); self.sp_x.setSingleStep(0.1); self.sp_x.setSuffix(' mm')
        self.sp_y = QDoubleSpinBox(); self.sp_y.setDecimals(2); self.sp_y.setSingleStep(0.1); self.sp_y.setSuffix(' mm')
        self._set_ranges()
        self.sp_x.valueChanged.connect(self._preview); self.sp_y.valueChanged.connect(self._preview)
        self.lbl_x = QLabel(); self.lbl_y = QLabel()
        form.addRow(T('Step 2:'), self.lbl_x); form.addRow('', self.sp_x)
        form.addRow('', self.lbl_y); form.addRow('', self.sp_y)
        self.lbl_res = QLabel(); self.lbl_res.setWordWrap(True); form.addRow(T('Result:'), self.lbl_res)
        lay.addLayout(form)
        btns = QDialogButtonBox()
        self.b_save = btns.addButton(T('Save calibration'), QDialogButtonBox.AcceptRole); self.b_save.setObjectName('Primary')
        self.b_reset = btns.addButton(T('Remove calibration'), QDialogButtonBox.ResetRole); self.b_reset.setObjectName('Danger')
        btns.addButton(QDialogButtonBox.Close)
        self.b_save.clicked.connect(self._save); self.b_reset.clicked.connect(self._reset); btns.rejected.connect(self.reject)
        lay.addWidget(btns)
        self._refresh()

    def _set_ranges(self):
        self.sp_x.setRange(self.ref_x * 0.9, self.ref_x * 1.1); self.sp_x.setValue(self.ref_x)
        self.sp_y.setRange(self.ref_y * 0.9, self.ref_y * 1.1); self.sp_y.setValue(self.ref_y)

    def _refresh(self):
        name = self.cmb.currentText(); c = get_calibration(name)
        virtual = any(k in name.lower() for k in ('pdf', 'xps', 'onenote', 'fax'))
        if virtual:
            self.lbl_state.setText(T('Virtual printer: output is an exact 1:1 file, no calibration needed.'))
        elif c:
            self.lbl_state.setText(T('<span style="color:#22C55E">Calibrated {0}</span>: X ×{1:.4f}, Y ×{2:.4f} (measured {3:.2f} / {4:.2f} mm)', c["date"], c["sx"], c["sy"], c["meas_x"], c["meas_y"]))
        else:
            self.lbl_state.setText(T('<span style="color:#FFC233">Not calibrated</span>'))
        for w in (self.b_test, self.sp_x, self.sp_y, self.b_save): w.setEnabled(not virtual)
        self.b_reset.setEnabled(bool(c))
        self.lbl_x.setText(T('Measured length of the {0} mm horizontal ruler:', int(self.ref_x)))
        self.lbl_y.setText(T('Measured length of the {0} mm vertical ruler:', int(self.ref_y)))
        self._preview()

    def _preview(self):
        sx, sy = factors_from_measurement(self.sp_x.value(), self.sp_y.value(), self.ref_x, self.ref_y)
        dev = max(abs(sx - 1), abs(sy - 1))
        txt = T('Correction X: {0} ({1} %), Y: {2} ({3} %)', f'×{sx:.4f}', f'{(sx - 1) * 100:+.2f}', f'×{sy:.4f}', f'{(sy - 1) * 100:+.2f}')
        if dev > CAL_LIMIT:
            txt += f'<br><span style="color:{C("#EF4444")}">' + T('Over 5 %: the page was not printed at Actual size. Reprint.') + '</span>'
        elif dev > CAL_WARN:
            txt += f'<br><span style="color:{C("#FFC233")}">' + T('Over 3 %: check that "Fit to page" was off.') + '</span>'
        self.lbl_res.setText(txt)
        self.b_save.setEnabled(dev <= CAL_LIMIT and self.b_test.isEnabled())

    def _print_test(self):
        ptr = QPrinter(QPrinter.HighResolution); ptr.setPrinterName(self.cmb.currentText())
        ptr.setPageSize(QPageSize(QPageSize.A4)); ptr.setPageOrientation(QPageLayout.Landscape)
        dlg = QPrintDialog(ptr, self); dlg.setWindowTitle(T('Print calibration page (Actual size / 100 %)'))
        if dlg.exec() == QDialog.Accepted:
            self.cmb.setCurrentText(ptr.printerName())
            self.ref_x, self.ref_y = paint_calibration_page(ptr)
            self._set_ranges(); self._refresh()

    def _save(self):
        try:
            sx, sy = set_calibration(self.cmb.currentText(), self.sp_x.value(), self.sp_y.value())
        except ValueError as e:
            QMessageBox.warning(self, T('Calibration'), str(e)); return
        self._refresh()
        QMessageBox.information(self, T('Calibration saved'),
                                T('Saved for "{0}": X ×{1:.4f}, Y ×{2:.4f}.\nPrint a project and check its 100 mm line to confirm.', self.cmb.currentText(), sx, sy))

    def _reset(self):
        clear_calibration(self.cmb.currentText()); self._refresh()

def apply_theme(app):
    """Fusion + dark palette (covers native dialogs: print preview, colour picker, message boxes) + QSS."""
    global UI_FONT
    load_ui_settings(app)
    fams = set(QFontDatabase.families())
    for fam in ('Segoe UI Variable Text', 'Segoe UI', 'Inter', 'Roboto', 'Noto Sans', 'DejaVu Sans'):
        if fam in fams: UI_FONT = fam; break
    app.setStyle('Fusion')
    app.setFont(QFont(UI_FONT, 10))
    p = QPalette()
    for role, col in [(QPalette.Window, '#12151B'), (QPalette.WindowText, '#E3E8F0'), (QPalette.Base, '#0F1319'),
                      (QPalette.AlternateBase, '#181D26'), (QPalette.Text, '#E3E8F0'), (QPalette.Button, '#1F2532'),
                      (QPalette.ButtonText, '#DCE3EE'), (QPalette.Highlight, '#0891B2'), (QPalette.HighlightedText, '#FFFFFF'),
                      (QPalette.ToolTipBase, '#1F2633'), (QPalette.ToolTipText, '#E3E8F0'), (QPalette.Link, '#22D3EE'),
                      (QPalette.PlaceholderText, '#5B6577'), (QPalette.Mid, '#2E3747'), (QPalette.Dark, '#0B0E13')]:
        p.setColor(role, QColor(C(col)))
    for role in (QPalette.Text, QPalette.ButtonText, QPalette.WindowText):
        p.setColor(QPalette.Disabled, role, QColor(C('#5B6577')))
    app.setPalette(p)
    app.setWindowIcon(logo_icon())
    if not hasattr(app, '_polish'): app._polish = _WindowPolish(app); app.installEventFilter(app._polish)
    # chevron images for spin boxes / combos (QSS cannot draw triangles); written once to the temp folder
    from PySide6.QtCore import QStandardPaths
    from PySide6.QtGui import QPolygonF
    tmp = os.path.join(QStandardPaths.writableLocation(QStandardPaths.TempLocation), 'jackstrip_ui')
    os.makedirs(tmp, exist_ok=True)
    paths = {}
    for name, pts in (('up', [(1, 9), (9, 2), (17, 9)]), ('down', [(1, 3), (9, 10), (17, 3)])):
        pm = QPixmap(18, 12); pm.fill(Qt.transparent)
        qp = QPainter(pm); qp.setRenderHint(QPainter.Antialiasing)
        qp.setPen(QPen(QColor(C('#9AA6BA')), 2.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        qp.drawPolyline(QPolygonF([QPointF(x, y) for x, y in pts])); qp.end()
        paths[name] = os.path.join(tmp, f'arrow_{name}_{THEME}.png').replace('\\', '/'); pm.save(paths[name])
    app.setStyleSheet(re.sub('#[0-9A-Fa-f]{6}', lambda m: C(m[0]), QSS if LANG != 'ar' else QSS.replace('letter-spacing: 1px', 'letter-spacing: 0px')).replace('@ARROW_UP@', paths['up']).replace('@ARROW_DOWN@', paths['down']))

def color_swatch(hex_color, size=14):
    pm = QPixmap(size, size); pm.fill(Qt.transparent)
    qp = QPainter(pm); qp.setRenderHint(QPainter.Antialiasing)
    qp.setPen(QPen(QColor(0, 0, 0, 90) if THEME == 'light' else QColor(255, 255, 255, 70), 1)); qp.setBrush(QColor(hex_color))
    qp.drawRoundedRect(QRectF(0.5, 0.5, size - 1, size - 1), 3, 3); qp.end()
    return QIcon(pm)

def type_icon(types, dot, h=16):
    """Confidence colour as a dot, then the type letters: one wide badge, or two narrow ones side by side."""
    pm = QPixmap(76, h * 2); pm.setDevicePixelRatio(2); pm.fill(Qt.transparent)
    qp = QPainter(pm); qp.setRenderHint(QPainter.Antialiasing); qp.setPen(Qt.NoPen)
    qp.setBrush(QColor(dot)); qp.drawEllipse(QRectF(0, h / 2 - 4, 8, 8))
    f = QFont(UI_FONT); f.setPixelSize(h - 5); f.setBold(True); qp.setFont(f); bw = 26 / max(len(types), 1)
    for i, k in enumerate(types):
        r = QRectF(12 + i * bw, 0, bw - (1 if len(types) > 1 else 0), h)
        qp.setPen(Qt.NoPen); qp.setBrush(QColor(PANEL_TYPES[k][1])); qp.drawRoundedRect(r, 3, 3)
        qp.setPen(QColor('#FFFFFF')); qp.drawText(r, Qt.AlignCenter, k)
    qp.end(); ic = QIcon(pm); ic.addPixmap(pm, QIcon.Selected); return ic            # not dimmed in the selected row

def v_sep():
    f = QFrame(); f.setObjectName('VSep'); f.setFixedWidth(1); f.setMinimumHeight(30); return f

def tool_group(caption, widgets, spacing=6):
    """Small captioned group used in toolbars (caption above, controls in a row)."""
    w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(3)
    cap = QLabel(caption.upper()); cap.setObjectName('GroupCaption'); v.addWidget(cap)
    h = QHBoxLayout(); h.setSpacing(spacing)
    for x in widgets: h.addWidget(x)
    v.addLayout(h); return w

# 🛡️ Factory templates of every edition: named panels only (maker + model). Panels without a maker/model belong to the
#    LOCAL edition: they are read from a private file that is never part of the repository (see LOCAL_TEMPLATES).
DEFAULT_TEMPLATES = {
    'Argosy BS003124 BNC 1x24': {'ports': 24, 'rows': 1, 'category': 'Video', 'label_width': 17.7, 'label_height': 11.0, 'spacing': 18.2, 'total_length': 456.8, 'center_gap': 0.0, 'side_margin': 10.0},
    'Canare 32MD-ST Mid-Size 2x32': {'ports': 32, 'rows': 2, 'category': 'Video', 'label_width': 12.0, 'label_height': 8.0, 'spacing': 12.7, 'total_length': 430.0, 'center_gap': 0.0, 'side_margin': 11.8},
}

# ✅ MANUFACTURER-VERIFIED TEMPLATES (added V9.6, 18-12-2026)
# Source: Canare Catalog 27E "Panels and Patchbays", 75Ω video patchbay table (columns P and Designation Strip)
#         https://canare.co.jp/en/catalog/docs/27E/Canare27E_Patchbays.pdf
#         P confirmed as jack centre-to-centre pitch on Canare's own 32MD drawing (12.7 mm between adjacent jacks):
#         https://www.canare.co.jp/en/products/panels_and_patchbays/index.php?tid=5_005 (TECH DATA)
# Channel counts / rack units: Canare product finder on the same page.
# Printed by Canare : ports (channels), spacing (= P), total_length × label_height (= designation strip W × H).
# Derived, not printed: label_width = P (the strip is one continuous window, divided into one cell per channel);
#                       side_margin = (strip length − channels × P) / 2  (jacks centred on the strip).
# rows = 1 because each Canare panel has ONE designation strip per channel column (top/bottom jacks of a channel share it).
_CANARE_SRC = 'Canare Catalog 27E, 75 ohm video patchbay table (P, designation strip). label_width=P and side_margin=(strip-N*P)/2 are derived.'

def _canare(ch, p, strip_w, strip_h):
    return {'ports': ch, 'rows': 1, 'category': 'Video', 'label_width': p, 'label_height': strip_h, 'spacing': p,
            'total_length': strip_w, 'center_gap': 0.0, 'side_margin': round((strip_w - ch * p) / 2, 2),
            'source': _CANARE_SRC, 'verified': True}

VERIFIED_TEMPLATES = {
    'Canare 20DV 1RU/2RU - 20ch WECO':            _canare(20, 20.0, 426.0, 6.2),
    'Canare 24DV 1RU - 24ch WECO':                _canare(24, 17.0, 426.0, 6.2),
    'Canare 24DV-2U - 24ch WECO':                 _canare(24, 17.0, 420.0, 18.4),
    'Canare 26DV 1RU - 26ch WECO':                _canare(26, 16.0, 426.0, 6.2),
    'Canare 26DV-2U - 26ch WECO':                 _canare(26, 16.0, 420.0, 18.4),
    'Canare 32MD-ST 1RU - 32ch Mini-WECO':        _canare(32, 12.7, 426.0, 6.2),
    'Canare 32MD-ST-2U - 32ch Mini-WECO':         _canare(32, 12.7, 420.0, 18.4),
    'Canare 32SVK-ST 1RU - 32ch 12G':             _canare(32, 12.7, 426.0, 6.2),
    'Canare 32SVK-ST-1.5U - 32ch 12G':            _canare(32, 12.7, 426.5, 16.7),
    'Canare 32MCKA-ST 1RU - 32ch 12G Micro':      _canare(32, 13.05, 426.0, 8.5),
    'Canare 32MCKA-ST 1.5RU/2RU - 32ch 12G Micro': _canare(32, 13.05, 426.5, 16.7),
    'Canare 48MCK-H 1RU - 48ch 12G Micro':        _canare(48, 8.7, 426.0, 6.2),
    'Canare 48MC 1RU - 48ch Micro DIN':           _canare(48, 8.7, 426.0, 8.5),
}

# ✅ Canare unloaded jack panels (added V9.8) — same catalogue, "Unloaded jack panels" table (Model, P, Designation Strip).
#    Only rows where Canare prints both P and the strip size are used.
VERIFIED_TEMPLATES.update({
    'Canare MJ2-M48CK-1U jack panel - 48ch Micro':   _canare(48, 8.7, 426.0, 6.2),
    'Canare VJ2-V20-1U jack panel - 20ch WECO':      _canare(20, 20.0, 426.0, 6.2),
    'Canare VJ2-V24-1U jack panel - 24ch WECO':      _canare(24, 17.0, 426.0, 6.2),
    'Canare VJ2-V26-1U jack panel - 26ch WECO':      _canare(26, 16.0, 426.0, 6.2),
    'Canare VJ2-V24-2U jack panel - 24ch WECO':      _canare(24, 17.0, 420.0, 18.4),
    'Canare VJ2-V26-2U jack panel - 26ch WECO':      _canare(26, 16.0, 420.0, 18.4),
    'Canare MJ2-M32-1U jack panel - 32ch Mini-WECO': _canare(32, 12.7, 426.0, 6.2),
    'Canare MJ2-M32-1.5U jack panel - 32ch Mini-WECO': _canare(32, 12.7, 426.5, 16.7),
    'Canare MJ2-M32-2U jack panel - 32ch Mini-WECO': _canare(32, 12.7, 420.0, 18.4),
})

# ✅ CANFORD MUSA 3G HD video patch panels (added V9.8, 19-12-2026)
# Source: Canford product pages (canford.co.uk) — pitch is printed in Canford's own "Designation strip template"
#         link for each panel; strip paper size from Canford "DESIGNATION STRIPS - Snap-on":
#           1U Very High Density: type 1, 5.0 mm paper, 432 mm (up to 26-way) / 444 mm (32-way and 1U microMUSA)
#           2U / 3U panels:       type 2, 7.5 mm paper, 432 mm
# One strip per connector row → rows = 2 for the two-row panels.
# Derived, not printed: label_width = pitch; side_margin = (strip − N × pitch) / 2 (connectors centred on the strip).
# Not added: 1U 2x26 (26 × 16.68 mm = 433.7 mm does not fit Canford's 432 mm strip — the published pitch is
#            ambiguous for that panel) and 3U 4x24 (number of strips for four rows not published).
_CANFORD_STRIP_SRC = 'strip paper: Canford DESIGNATION STRIPS - Snap-on'

def _canford(ch, pitch, strip_w, strip_h, page, template):
    return {'ports': ch, 'rows': 2, 'category': 'Video', 'label_width': pitch, 'label_height': strip_h, 'spacing': pitch,
            'total_length': strip_w, 'center_gap': 0.0, 'side_margin': round((strip_w - ch * pitch) / 2, 2),
            'source': (f'Canford {page}: pitch {pitch} mm from Canford designation strip template {template}; '
                       f'{_CANFORD_STRIP_SRC} ({strip_w:g} x {strip_h:g} mm). label_width=pitch and '
                       f'side_margin=(strip-N*pitch)/2 are derived.'),
            'verified': True}

VERIFIED_TEMPLATES.update({
    'Canford MUSA 3G HD 1U 2x20 (48-4314/4315)':          _canford(20, 16.68, 432.0, 5.0, '48-4314', 138),
    'Canford MUSA 3G HD 1U 2x24 (48-4318/4319)':          _canford(24, 16.68, 432.0, 5.0, '48-4318', 140),
    'Canford MUSA 3G HD 1U 2x32 / microMUSA (48-4381/4383)': _canford(32, 13.8, 444.0, 5.0, '48-4381', 142),
    'Canford MUSA 3G HD 2U 2x20 (48-4344/4345)':          _canford(20, 16.68, 432.0, 7.5, '48-4344', 150),
    'Canford MUSA 3G HD 2U 2x24 (48-4348/4349)':          _canford(24, 16.68, 432.0, 7.5, '48-4348', 152),
    # added 21-12-2026: pitch from template 179 link text ("24 way/row microMusa 18.4mm pitch"); strips from the
    # product page ("two 5mm, 444mm length, snap-on designation strips (type 1)").
    'Canford microMUSA 12G UHD 1U 2x24 (48-4501)':         _canford(24, 18.4, 444.0, 5.0, '48-4501', 179),
})

# ✅ CANFORD jackfields / connection panels read from Canford's own DWG templates (added V9.10, 21-12-2026)
# Source: "Designation Template NNN.zip" on the canford.co.uk product page; geometry read in AutoCAD 2021 (ObjectDBX):
#   strip = polyline on layer "Designation Strip"; jack centres = lines on layer "Text Centres"; pitch = "TYP." dim.
#   side_margin = first jack centre − pitch/2; center_gap = centre-to-centre across the gap − pitch.
def _canford_dwg(ch, rows, cat, pitch, first_c, strip_w, strip_h, gap, page, tmpl, lw=None):
    sm = round(first_c - pitch / 2, 3)
    assert abs(ch * pitch + gap + 2 * sm - strip_w) < 0.02, page
    return {'ports': ch, 'rows': rows, 'category': cat, 'label_width': lw or pitch, 'label_height': strip_h, 'spacing': pitch,
            'total_length': round(ch * pitch + gap + 2 * sm, 3), 'center_gap': gap, 'side_margin': sm,
            'source': (f'Canford {page}: Canford designation strip template {tmpl} (DWG): strip {strip_w:g} x {strip_h:g} mm, '
                       f'pitch {pitch:g} mm, first jack centre {first_c:g} mm from the strip end'
                       + (f', centre space {gap + pitch:g} mm between jacks {ch // 2} and {ch // 2 + 1}' if gap else '')
                       + (f'. label_width={lw:g} (= 2 x first centre, so the end labels stay on the strip)' if lw else '. label_width=pitch')
                       + ' and side_margin=first centre-pitch/2 are derived.'),
            'verified': True}

VERIFIED_TEMPLATES.update({
    'Canford B-Gauge jackfield 1U 2x20 mono-pitch (45-4210)':
        _canford_dwg(20, 2, 'Audio', 16.68, 57.84, 432.6, 5.0, 0.0, '45-4210', 138),
    'Canford Bantam jackfield 1U 2x48 mono-pitch, centre-space (45-4150)':
        _canford_dwg(48, 2, 'Audio', 8.7, 9.3, 432.6, 8.0, 5.09, '45-4150', 176),
    'Canford 4.1mm connection panel 32-way PA1/114':
        _canford_dwg(32, 1, 'Audio', 12.7, 19.45, 432.6, 8.0, 0.0, 'PA1/114', 181),
    'Canford MUSA 3G HD 2U 3x16, two-way / monitoring (48-4370)':
        _canford_dwg(16, 3, 'Video', 16.68, 91.2, 432.6, 8.0, 0.0, '48-4370', 148),
    'Canford termination panel 1U 1x12 9-pin D-sub':
        _canford_dwg(12, 1, 'Network / Data', 37.5, 10.05, 432.6, 8.0, 0.0, '1U 1x12 9-pin D-sub termination panel kit', 154, lw=20.1),
})

# ✅ CANFORD termination, connection and tailboard panels from Canford's own DWG templates (added V9.14, 23-12-2026)
# Source: "Designation Template NNN.zip" linked on the canford.co.uk product pages: strip = polyline "Designation Strip",
#   jack centres = lines "Text Centres". The drawing shows one strip and serves panels with one or more rows.
#   Every jack position is stored, so A4 halves join at the exact length. label_width = 2 x the shorter end distance (at most the
#   smallest jack distance): end labels stay centred on their jacks. It can be raised to the jack distance in Adjust.
# Not added: 153 (bantam stereo 45-4160: 12.3 mm group gap in the drawing, 12.1 mm on the web page) and
#            106 (3-way tailboard, 186 mm: half of the strip is too long for A4).
def _canford_x(tmpl, n, first, pitch, codes, rows=1, cat='Video', strip=(432.6, 8.0), mid=None, note=''):
    """mid = distance between the two middle jacks when the panel has two groups."""
    w, h = strip
    x = [round(first + pitch * i + ((mid - pitch) if mid and i >= n // 2 else 0.0), 3) for i in range(n)]
    lw = math.floor(min(pitch, 2 * x[0], 2 * (w - x[-1])) * 100 + 1e-6) / 100
    return {'ports': n, 'rows': rows, 'category': cat, 'label_width': lw, 'label_height': h, 'spacing': lw, 'total_length': w,
            'center_gap': 0.0, 'side_margin': round(x[0] - lw / 2, 3), 'right_margin': round(w - x[-1] - lw / 2, 3), 'jack_x': x,
            'source': (f'Canford designation strip template {tmpl} (DWG), e.g. {codes}: strip {w:g} x {h:g} mm, pitch {round(pitch, 3):g} mm'
                       + (f' in two groups, {mid:g} mm between jacks {n // 2} and {n // 2 + 1}' if mid else '')
                       + f', first jack {first:g} mm from the strip end. {note}label_width={lw:g} is derived.'),
            'verified': True}

_BNC = 'Canford BNC / DIN 1.0/2.3 / Micro BNC'
_ND = 'Network / Data'
VERIFIED_TEMPLATES.update({
    'Canford BNC panel 12-way, 37.55 mm (48-4751, 48-4791)':     _canford_x(101, 12, 9.8, 413 / 11, '48-4751 (1x12), 48-4791 (2x12)'),
    f'{_BNC} panel 16-way, 27.53 mm (48-4741)':                  _canford_x(102, 16, 9.8, 27.53, '48-4741, 48-4792', 2),
    f'{_BNC} panel 20-way, 21.74 mm (48-4742)':                  _canford_x(103, 20, 9.8, 21.74, '48-4742, 48-4793', 2),
    f'{_BNC} panel 24-way, 17.96 mm (48-4014)':                  _canford_x(104, 24, 9.8, 413 / 23, '48-4006 (1x24), 48-4014 (2x24)', 2),
    'Canford BNC 12G panel 1U 2x24, 18.13 mm (48-4743)':         _canford_x(163, 24, 7.8, 18.1304, '48-4743', 2),
    'Canford BNC 12G panel 2U angled 2x24, 18.05 mm (48-4794)':  _canford_x(164, 24, 8.775, 18.0547, '48-4794', 2),
    'Canford DIN 1.0/2.3 / Micro BNC panel 1U 2x32 (48-3106)':   _canford_x(177, 32, 9.8, 13.325, '48-3106, 48-3126', 2),
    'Canford DIN 1.0/2.3 / Micro BNC panel 1U 2x48 (48-3108)':   _canford_x(178, 48, 4.095, 9.03, '48-3108, 48-3128', 2),
    'Canford microMUSA 12G UHD 1U 2x48 (48-4511)':               _canford_x(180, 48, 7.97, 9.11, '48-4511', 2, strip=(444.1, 5.0)),
    'Canford B-Gauge jackfield 1U 2x24 mono-pitch (45-4220)':    _canford_x(140, 24, 24.48, 16.68, '45-4220', 2, 'Audio', (432.6, 5.0)),
    'Canford B-Gauge jackfield 1U 2x26 mono-pitch (45-4230)':    _canford_x(141, 26, 7.8, 16.68, '45-4230', 2, 'Audio', (432.6, 5.0)),
    'Canford MUSA 3G HD 1U 2x26 (48-4320/4321)':                 _canford_x(141, 26, 7.8, 16.68, '48-4321', 2, strip=(432.6, 5.0)),
    'Canford XLR / universal panel 16-way, 27 mm (45-3300)':     _canford_x(114, 16, 13.8, 27.0, '45-3300', cat='Audio'),
    'Canford universal connection panel 8-way (45-3355)':        _canford_x(112, 8, 13.8, 405 / 7, '45-3355', cat='Audio'),
    'Canford universal connection panel 12-way (45-3365)':       _canford_x(113, 12, 13.8, 405 / 11, '45-3365', cat='Audio'),
    'Canford universal connection panel, half rack 7-way (45-3370)': _canford_x(115, 7, 14.5, 27.0, '45-3370', cat='Audio', strip=(191.0, 8.0)),
    'Canford RJ45 PRO patch panel 1x8 (45-3440)':                _canford_x(158, 8, 80.0, 17.4, '45-3440', cat=_ND, mid=168.2),
    'Canford RJ45 PRO patch panel 1x16 (45-3444)':               _canford_x(159, 16, 45.2, 17.4, '45-3444', cat=_ND, mid=98.6),
    'Canford RJ45 PRO patch panel 1x24 (45-3448)':               _canford_x(160, 24, 10.4, 17.4, '45-3448', cat=_ND, mid=29.0),
    'Canford Ethercon termination panel 1x8 (46-551)':           _canford_x(167, 8, 121.8, 27.0, '46-551', cat=_ND),
    'Canford Keystone connection panel 1x8 (44-3795)':           _canford_x(128, 8, 18.55, 56.5, '44-3795', cat=_ND),
    'Canford Keystone connection panel 1x16 (44-3793)':          _canford_x(129, 16, 17.55, 26.5, '44-3793', cat=_ND),
    'Canford Keystone connection panel 1x24 (44-3791)':          _canford_x(130, 24, 9.3, 18.0, '44-3791', cat=_ND),
    'Canford opticalCON panel 8-way (46-3480)':                  _canford_x(184, 8, 23.8, 55.0, '46-3480', cat='Fibre'),
    'Canford opticalCON panel 12-way (46-3481)':                 _canford_x(185, 12, 23.8, 35.0, '46-3481', cat='Fibre'),
    'Canford opticalCON / fibre panel 16-way, 26.5 mm (46-3482)': _canford_x(122, 16, 17.55, 26.5, '46-3482', cat='Fibre'),
    'Canford fibre panel LC duplex 20-way (46-3671)':            _canford_x(123, 20, 16.8, 21.0, '46-3671', cat='Fibre'),
    'Canford fibre panel LC duplex 24-way (46-3674)':            _canford_x(124, 24, 17.925, 17.25, '46-3674', cat='Fibre'),
    'Canford fibre panel SC simplex 16-way (46-3587)':           _canford_x(126, 16, 17.925, 26.45, '46-3587', cat='Fibre',
        note='Printed values used; some lines in the drawing are up to 0.25 mm off them. '),
    'Canford fibre panel ST 20-way (46-3511)':                   _canford_x(127, 20, 17.925, 396.75 / 19, '46-3511 (1x20), 46-3531 (2x20)', cat='Fibre'),
    'Canford tailboard panel 2U 2-way (47-9165)':                _canford_x(105, 2, 123.3, 186.0, '47-9165'),
    'Canford tailboard panel 2U 4-way (47-8586)':                _canford_x(107, 4, 30.3, 124.0, '47-8586, 47-9166'),
    'Canford tailboard panel 2U 5-way (47-8587)':                _canford_x(108, 5, 30.3, 93.0, '47-8587'),
    'Canford tailboard panel 2U 6-way (47-8588)':                _canford_x(109, 6, 30.3, 74.4, '47-8588, 47-9167'),
    'Canford tailboard panel 2U 7-way (47-8589)':                _canford_x(110, 7, 30.3, 62.0, '47-8589'),
    'Canford tailboard panel 2U 8-way (47-9551)':                _canford_x(111, 8, 30.3, 372 / 7, '47-9551'),
    'Canford DVI feedthrough panel 1U 4-way (45-3521)':          _canford_x(165, 4, 34.3, 364 / 3, '45-3521'),
    'Canford DVI feedthrough panel 1U 6-way (45-3524)':          _canford_x(166, 6, 34.3, 72.8, '45-3524'),
})

# ✅ MOSSES & MITCHELL jackfields read from Canford's DWG strip templates (added V9.13, 23-12-2026)
# Source: 9cMMslidein.zip, 9dMMsnapon.zip and 1bbgauge.zip on canford.co.uk (Resources of the 45-xxx product pages).
#   strip = dimensioned outline; jack centres = lines on layer "TEXT CENTRES", the same in all three files and centred on the strip.
#   The strip type changes the distance from the strip end to the first jack, so every type is a template of its own.
_MM_STRIPS = {'slide-in': ('9c "M&M slide in"', None, None), 'snap-on': ('9d "M&M snap on"', 438.0, 6.0),
              '8 mm strip': ('1b "B gauge"', 432.6, 8.0)}

def _mm(ch, pitch, kind, codes, mid=None, slide=(435.0, 6.5), pair=None, note=''):
    """mid = centre-to-centre distance across the centre divide; pair = distance inside a stereo pair (pitch = pair to pair)."""
    tmpl, w, h = _MM_STRIPS[kind]
    if w is None: w, h = slide
    if pair:
        extra = mid - (pitch - pair)
        x = [pitch * (i // 2) + pair * (i % 2) + (extra if i >= ch // 2 else 0.0) for i in range(ch)]
        jacks = [round(v + (w - x[-1]) / 2, 3) for v in x]; lw = pair; gap = 0.0; sm = round(jacks[0] - lw / 2, 3)
        what = f'stereo pairs {pair:g} mm, next pair {pitch - pair:.2f} mm'
    else:
        jacks = None; lw = pitch; gap = round(mid - pitch, 4) if mid else 0.0; sm = round((w - ch * pitch - gap) / 2, 4)
        what = f'pitch {pitch:.2f} mm'
    t = {'ports': ch, 'rows': 2, 'category': 'Audio', 'label_width': lw, 'label_height': h, 'spacing': lw, 'total_length': w,
         'center_gap': gap, 'side_margin': sm,
         'source': (f'Canford designation strip template {tmpl} (DWG) for Mosses & Mitchell {codes}: strip {w:g} x {h:g} mm, {what}'
                    + (f', {mid:.2f} mm between jacks {ch // 2} and {ch // 2 + 1}' if mid else '')
                    + f', first jack {sm + lw / 2:.2f} mm from the strip end. {note}'
                    + f'label_width={"pair distance" if pair else "pitch"} is derived.'),
         'verified': True}
    if jacks: t['jack_x'] = jacks
    return t

_MM_TT = (430.0, 9.4)      # slide-in strip of the bantam panels
for _k in ('slide-in', 'snap-on'):
    VERIFIED_TEMPLATES.update({
        f'Mosses & Mitchell B-gauge 2x20, {_k} (45-020)': _mm(20, 20.89, _k, '45-020, 056'),
        f'Mosses & Mitchell B-gauge 2x24, {_k} (45-024)': _mm(24, 17.26, _k, '45-024, 057' + (', 202' if _k == 'snap-on' else '')),
        f'Mosses & Mitchell B-gauge 2x26, {_k} (45-026)': _mm(26, 15.88, _k, '45-026, 058'),
        f'Mosses & Mitchell B-gauge 2x32, {_k} (45-025)': _mm(32, 13.0, _k, '45-025, 059'),
        f'Mosses & Mitchell Bantam 40-way centre divide, {_k} (45-240)':
            _mm(40, 10.4394, _k, '45-140, 240', mid=16.5664, slide=_MM_TT),
        f'Mosses & Mitchell Bantam 48-way mono, centre divide, {_k} (45-248)':
            _mm(48, 8.6565, _k, '45-148, 248, 748, 793' + (', 763, 768' if _k == 'snap-on' else ''), mid=16.35, slide=_MM_TT,
                note='The template title rounds the pitch to 8.7 mm. '),
        f'Mosses & Mitchell Bantam 2x48 mono, continuous, {_k} (45-247)':
            _mm(48, 8.7, _k, '45-247, 794' + (', 747, 764, 767' if _k == 'snap-on' else ''), slide=_MM_TT),
        f'Mosses & Mitchell Bantam 2x48 stereo, centre divide, {_k} (45-249)':
            _mm(48, 17.3822, _k, '45-249, 749, 791' + (', 201, 761, 769' if _k == 'snap-on' else ''), mid=16.45, slide=_MM_TT, pair=8.0),
    })
_MM_1B = 'The template is for panels with one or more rows; use another bay for rows 3 and up. '
VERIFIED_TEMPLATES.update({
    'Mosses & Mitchell B-gauge 20-way, 8 mm strip (45-120 to 820)': _mm(20, 20.89, '8 mm strip', '45-020, 120 to 820', note=_MM_1B),
    'Mosses & Mitchell B-gauge 24-way, 8 mm strip (45-124 to 824)': _mm(24, 17.26, '8 mm strip', '45-024, 124 to 824', note=_MM_1B),
    'Mosses & Mitchell B-gauge 26-way, 8 mm strip (45-126 to 826)': _mm(26, 15.88, '8 mm strip', '45-026, 126 to 826', note=_MM_1B),
})

# ✅ BITTREE patchbays (added V9.9, 21-12-2026)
# Source 1 — pitch and printed label height: Bittree's own "Designation Strip Template" DOCX linked on each product
#            page (cdn.shopify.com/s/files/1/0982/9080/files/<name>.docx). The Word table uses fixed column widths
#            in twips (1/1440 inch): pitch = sum of the jack columns / number of jacks; label height = the template's
#            exact row height. TT: 24 jacks = 11576 twips → 8.5078 mm ("Mono (Even) Spacing").
#            Mini-WECo: 16 jacks = 11839 twips → 13.0517 mm (columns alternate 749/749/720 twips, ≤0.16 mm per cell,
#            not cumulative). Keystone: 1008 twips → 17.78 mm.
# Source 2 — strip length: Bittree designation strip product page (DSxxx-yy-ASSY "Product Features", inches):
#            DS250-10 / DS800-10 / DS800-10SA / DS870-10 = 16.56" (420.624 mm), DS800-04 = 9" (228.6 mm),
#            DS430-10 = 16.9" (429.26 mm). Each strip page lists the patchbays it fits.
# Derived, not printed: label_width = pitch; side_margin = (strip − N × pitch) / 2 (jacks centred on the strip).
# rows = number of designation strips in Bittree's template (OUT + IN rows → 2).
# Not added (21-12-2026): 488/489 long-frame and GigE panels (irregular grids / Excel character widths), custom CAP parts, and
#            panels whose template is "Coming Soon" or DWG-only.
_TW = 25.4 / 1440   # mm per twip

def _bittree(ch, rows, cat, jack_twips_sum, jacks_in_sum, row_twips, strip_in, strip, tmpl, fits):
    pitch = round(jack_twips_sum / jacks_in_sum * _TW, 4)
    strip_w = round(strip_in * 25.4, 3); lh = round(row_twips * _TW, 2)
    return {'ports': ch, 'rows': rows, 'category': cat, 'label_width': pitch, 'label_height': lh, 'spacing': pitch,
            'total_length': strip_w, 'center_gap': 0.0, 'side_margin': round((strip_w - ch * pitch) / 2, 4),
            'source': (f'Bittree designation strip template {tmpl}.docx (pitch {jack_twips_sum}/{jacks_in_sum} twips, '
                       f'label height {row_twips} twips) + Bittree {strip} strip page ({strip_in:g} in long) — fits {fits}. '
                       f'label_width=pitch and side_margin=(strip-N*pitch)/2 are derived.'),
            'verified': True}

VERIFIED_TEMPLATES.update({
    'Bittree 968 / PS96DB25i 2x48 TT 1RU (DS250-10)':
        _bittree(48, 2, 'Audio', 11576, 24, 317, 16.56, 'DS250-10', 'TT96S-DS250-10', '968/968S 2x48 1RU, PS9625i'),
    'Bittree 968 / 969 / PS96DB25F 2x48 TT 1.5RU (DS800-10)':
        _bittree(48, 2, 'Audio', 11576, 24, 979, 16.56, 'DS800-10 / DS800-10SA', 'TT96H-DS800-10',
                 '968/968S 2x48 1.5RU (DS800-10), 969/969S/969A 2x48 1.5RU and PS9625f (DS800-10SA)'),
    'Bittree 968 2x48 TT 2RU (DS870-10)':
        _bittree(48, 2, 'Audio', 11576, 24, 1080, 16.56, 'DS870-10', 'TT96T-DS870-10', '968/968S 2x48 2RU'),
    'Bittree 969 2x48 TT 2RU front-selectable (DS800-10SA)':
        _bittree(48, 2, 'Audio', 11576, 24, 979, 16.56, 'DS800-10SA', 'TT96T-DS800-10', '969S/969A 2x48 2RU'),
    'Bittree PS48DB25F 2x24 TT desktop (DS800-04)':
        _bittree(24, 2, 'Audio', 11576, 24, 979, 9.0, 'DS800-04', 'TT48H-DS-PS4825', 'ProStudio PS4825f'),
    'Bittree Mini-WECo 1x32 1RU (DS800-10)':
        _bittree(32, 1, 'Video', 11839, 16, 979, 16.56, 'DS800-10', 'MW32S-DS800-10', 'Mini-WECo 3G/12G+ 1x32 1RU'),
    'Bittree Mini-WECo 2x32 1RU (DS250-10)':
        _bittree(32, 2, 'Video', 11839, 16, 317, 16.56, 'DS250-10', 'MW64S-DS250-10', 'Mini-WECo 3G/12G+ 2x32 1RU'),
    'Bittree Mini-WECo 2x32 1.5RU (DS800-10)':
        _bittree(32, 2, 'Video', 11839, 16, 979, 16.56, 'DS800-10', 'MW64H-DS800-10', 'Mini-WECo 3G/12G+ 2x32 1.5RU'),
    'Bittree Mini-WECo 2x32 2RU (DS870-10)':
        _bittree(32, 2, 'Video', 11839, 16, 1080, 16.56, 'DS870-10', 'MW64T-DS870-10', 'Mini-WECo 3G/12G+ 2x32 2RU'),
    # XLR / PS1625QX: Bittree's template has 1512-twip cells with shorter end cells (1354 twips), i.e. the end jacks
    # sit closer to the strip ends than half a pitch → negative side margin and a narrower label (2 x first centre).
    'Bittree XLR bulkhead / PS16DB25QX 1x16 1RU (DS380-10)':
        dict(_bittree(16, 1, 'Audio', 12096, 8, 403, 16.56, 'DS380-10', 'SBC16S-DS380-10',
                      'PS1625QX and XLR to E3 bulkhead panels SBCCRB01/02/09'), label_width=20.5),
    'Bittree Mini-WECo 3x32 2RU (DS430-10)':
        _bittree(32, 3, 'Video', 11839, 16, 533, 16.9, 'DS430-10', 'MW96T-DS430-10', 'Mini-WECo 3G/12G+ 3x32 2RU'),
    'Bittree Keystone 1x24 1RU (DS430-10)':
        _bittree(24, 1, 'Network / Data', 12096, 12, 533, 16.9, 'DS430-10', 'DSKP124BS-DS430-10',
                 'DSKP124 flush-mount keystone 1x24 1RU'),
})
_x = VERIFIED_TEMPLATES['Bittree XLR bulkhead / PS16DB25QX 1x16 1RU (DS380-10)']
_x['source'] = _x['source'].replace('label_width=pitch', 'label_width=20.5 mm (< 2 x first jack centre 10.29 mm, so the end '
                                    'labels stay on the strip)')
# ✅ NEUTRIK / REAN patchbays (added V9.11, 22-12-2026)
# Source: panel definition files (*.ppd) shipped with Neutrik's own label program "Patchlabel 1.0" (neutrik.com, files
#         dated 1999-2000). Binary, little-endian doubles in mm: 0, 0, panel height, panel width, (jack radius?), strip left,
#         strip length, strip height; int32 n + n jack X; int32 + jack-row Y; int32 + strip Y. There is no format document:
#         the field names are inferred from the values, which are consistent across all 10 files.
# Read from the file : ports, rows (2 strip Y values), spacing (every jack gap identical), total_length, label_height.
# Derived, not in the file: label_width = pitch; side_margin = (strip - N x pitch) / 2 (= first jack centre - pitch / 2).
# 3105g0301.ppd is byte-identical to NPPA-TT.ppd, so 10 files = 9 panels.
def _neutrik(ch, pitch, strip_w, strip_h, ppd):
    return {'ports': ch, 'rows': 2, 'category': 'Audio', 'label_width': pitch, 'label_height': strip_h, 'spacing': pitch,
            'total_length': strip_w, 'center_gap': 0.0, 'side_margin': round((strip_w - ch * pitch) / 2, 4),
            'source': (f'Neutrik Patchlabel 1.0 (1999-2000), panel definition file "{ppd}": {ch} jacks per row, pitch {pitch:g} mm, '
                       f'strip {strip_w:g} x {strip_h:g} mm. Old data - check against your panel. '
                       f'label_width=pitch and side_margin=(strip-N*pitch)/2 are derived.'),
            'verified': True}

# Irregular panels: every jack centre is taken from the file ("jack_x", mm from the strip's left end), so spaces before the
# first jack, in the middle or between groups are exact. label_width = smallest jack-to-jack distance (labels centred on
# their jacks, never overlapping; an end label is cut at the strip end). spacing = the same value (nominal).
def _neutrik_x(jacks, strip_w, strip_h, ppd, gap=0.0):
    lw = round(min(b - a for a, b in zip(jacks, jacks[1:])), 2)
    return {'ports': len(jacks), 'rows': 2, 'category': 'Audio', 'label_width': lw, 'label_height': strip_h, 'spacing': lw,
            'total_length': strip_w, 'center_gap': gap, 'side_margin': round(jacks[0] - lw / 2, 3),
            'right_margin': round(strip_w - jacks[-1] - lw / 2, 3), 'jack_x': list(jacks),
            'source': (f'Neutrik Patchlabel 1.0 (1999-2000), panel definition file "{ppd}": {len(jacks)} jack positions per row read '
                       f'from the file, strip {strip_w:g} x {strip_h:g} mm. Old data - check against your panel. '
                       f'label_width=smallest jack distance is derived.'),
            'verified': True}

def _steps(first, *gaps):
    """Jack centres from the first centre and the jack-to-jack distances."""
    x = [first]
    for g in gaps: x.append(round(x[-1] + g, 2))
    return x

VERIFIED_TEMPLATES.update({
    'Neutrik / Rean LA48-70 2x24':  _neutrik(24, 17.8, 444.0, 7.6, "LA48-70 Re'an.ppd"),
    'Neutrik / Rean RPM48 2x24':    _neutrik(24, 18.0, 444.0, 4.3, "RPM48 Re'an.ppd"),
    'Neutrik NPPA-TT-32 2x16':      _neutrik(16, 27.0, 444.0, 9.1, 'NPPA-TT-32.ppd'),
    # pairs 8.0 / 9.3 mm, 17.0 mm across the middle
    'Neutrik / Rean XPM96 2x48':
        _neutrik_x(_steps(2.2, *([8.0, 9.3] * 11 + [8.0, 17.0] + [8.0, 9.3] * 11 + [8.0])), 418.0, 6.8, "XPM96 Re'an.ppd", 7.7),
    # pairs 7.9 / 9.3 mm, 17.7 mm across the middle, 16.83 mm before the first jack / 15.27 mm after the last
    'Neutrik NPPA-TT 2x48':
        _neutrik_x(_steps(16.83, *([7.9, 9.3] * 11 + [7.9, 17.7] + [7.9, 9.3] * 11 + [7.9])), 444.0, 9.1, 'NPPA-TT.ppd', 8.4),
    # groups of 3 jacks, 19.6 mm across the middle
    'Neutrik NPP-TB 2x24':
        _neutrik_x(_steps(6.9, *([17.3, 17.3, 18.3] * 3 + [17.3, 17.3, 19.6] + [17.3, 17.3, 18.3] * 3 + [17.3, 17.3])),
                   420.0, 5.3, 'NPP-TB.ppd'),
    # groups of 3 pairs
    'Neutrik NPP-TT 2x48':
        _neutrik_x([2.93, 10.83, 20.23, 28.13, 37.53, 45.43, 55.83, 63.73, 73.1, 81.0, 90.4, 98.3, 108.7, 116.6, 126.0, 133.9,
                    143.3, 151.2, 161.6, 169.5, 178.9, 186.8, 196.2, 204.1, 215.9, 223.8, 233.2, 241.1, 250.5, 258.4, 268.8,
                    276.7, 286.1, 294.0, 303.4, 311.3, 321.7, 329.6, 339.0, 346.9, 356.3, 364.2, 374.6, 382.5, 391.9, 399.8,
                    409.2, 417.1], 420.0, 5.3, 'NPP-TT.ppd'),
    # groups of 8 jacks, 12 mm between the groups
    'Neutrik / Rean MA96 2x48':
        _neutrik_x([15.03, 22.97, 32.03, 39.97, 49.03, 56.97, 66.03, 73.97, 86.0, 94.0, 103.0, 111.0, 120.0, 128.0, 137.0, 145.0,
                    157.0, 165.0, 174.0, 182.0, 191.0, 199.0, 208.0, 216.0, 228.0, 236.0, 245.0, 253.0, 262.0, 270.0, 279.0,
                    287.0, 299.0, 307.0, 316.0, 324.0, 333.0, 341.0, 350.0, 358.0, 370.0, 378.0, 387.0, 395.0, 404.0, 412.0,
                    421.0, 429.0], 444.0, 9.0, "MA96 Re'an.ppd"),
    # 11.64 mm before the first jack, 17.4 mm after the last
    'Neutrik / Rean NYS-SPP 2x24 (China)':
        _neutrik_x([11.64, 29.68, 47.72, 65.76, 83.8, 101.8, 119.9, 137.9, 156.0, 174.0, 192.0, 210.1, 228.1, 246.2, 264.2, 282.2,
                    300.3, 318.3, 336.4, 354.4, 372.4, 390.5, 408.5, 426.6], 444.0, 5.5, 'NYS-SPP China.ppd'),
})
# ✅ AVP patchbays (added V9.12, 23-12-2026)
# Source: AVP "Designation Layout Drawing" DXF files linked on the product pages of avpbroadcast.com. All values are printed on the
#   drawings in inches: strip length, strip height, jack pitch and strip end -> first jack. Jack circles in the DXF confirm the pitch.
#   Check: (strip - N x pitch) / 2 + pitch / 2 = printed first-jack distance (within 0.04 mm) -> jacks are centred, no centre gap.
#   Each strip has two 3.17 mm screw holes, 4.6 mm from its ends (on 2x28 panels they touch the first and last label).
def _avp(ch, rows, cat, pitch_in, strip_in, height_in, first_in, dwg, models):
    p, s = round(pitch_in * 25.4, 4), round(strip_in * 25.4, 3)
    return {'ports': ch, 'rows': rows, 'category': cat, 'label_width': p, 'label_height': round(height_in * 25.4, 2), 'spacing': p,
            'total_length': s, 'center_gap': 0.0, 'side_margin': round((s - ch * p) / 2, 4),
            'source': (f'AVP Designation Layout Drawing {dwg}.dxf (avpbroadcast.com), printed values: pitch {pitch_in:g} in, strip '
                       f'{strip_in:g} x {height_in:g} in, first jack {first_in:g} in from the strip end. Fits {models}. label_width=pitch is derived.'),
            'verified': True}

VERIFIED_TEMPLATES.update({
    'AVP WECO / longframe 2x24 1RU (E1)':
        _avp(24, 2, 'Video', 0.625, 17.5, 0.262, 1.563, '224E1-C-AJMUV-TJMUV-DD',
             'AV-C224E1, AJ/AM/AU-A224E1, TJ/TM/TU/TV-A224E1'),
    'AVP WECO / longframe 2x24 1.5RU (E15)':
        _avp(24, 2, 'Video', 0.625, 17.5, 0.568, 1.5625, '224E15-C-AJMUV-TJMUV-DD',
             'AV-C224E15, AJ/AM/AU-A224E15, TJ/TM/TU-A224E15'),
    'AVP WECO / longframe 2x24 2RU (E2)':
        _avp(24, 2, 'Video', 0.625, 17.5, 0.858, 1.563, '224E2-C-AJMUV-TJMUV-DD',
             'AV-C224E2, AJ/AM/AU-A224E2, TJ/TM/TU/TV-A224E2'),
    'AVP WECO / longframe 2x26 1RU (E1)':
        _avp(26, 2, 'Video', 0.625, 17.5, 0.262, 0.938, '226E1-C-AJMUV-TJMUV-DD',
             'AV-C226E1, AJ/AM/AU-A226E1, TJ/TM/TU/TV-A226E1'),
    'AVP WECO / longframe 2x26 1.5RU (E15)':
        _avp(26, 2, 'Video', 0.625, 17.5, 0.568, 0.938, '226E15-C-AJMUV-TJMUV-DD',
             'AV-C226E15, AJ/AM/AU-A226E15, TJ/TM/TU-A226E15'),
    'AVP WECO / longframe 2x26 2RU (E2)':
        _avp(26, 2, 'Video', 0.625, 17.5, 0.858, 0.938, '226E2-C-AJMUV-TJMUV-DD',
             'AV-C226E2, AJ/AM/AU-A226E2, TJ/TM/TU/TV-A226E2'),
    'AVP WECO / longframe 2x28 1RU (E1)':
        _avp(28, 2, 'Video', 0.625, 17.8, 0.262, 0.4625, '228E1-C-AJMUV-TJMUV-DD',
             'AV-C228E1, AJ/AM/AU-A228E1, TJ/TM/TU/TV-A228E1'),
    'AVP WECO / longframe 2x28 1.5RU (E15)':
        _avp(28, 2, 'Video', 0.625, 17.8, 0.568, 0.4625, '228E15-C-AJMUV-TJMUV-DD',
             'AV-C228E15, AJ/AM/AU-A228E15, TJ/TM/TU-A228E15'),
    'AVP WECO / longframe 2x28 2RU (E2)':
        _avp(28, 2, 'Video', 0.625, 17.8, 0.858, 0.4625, '228E2-C-AJMUV-TJMUV-DD',
             'AV-C228E2, AJ/AM/AU-A228E2, TJ/TM/TU/TV-A228E2'),
    'AVP Mini-WECO 3x32 2RU (AV-D332E2)':
        _avp(32, 3, 'Video', 0.5, 17.5, 0.63, 1.0, '332E2-D-AV-DD',
             'AV-D332E2'),
    'AVP Micro video 2x48 1RU (AV-K248E1)':
        _avp(48, 2, 'Video', 0.34, 17.5, 0.4, 0.76, '248E1-K-AV',
             'AV-K248E1'),
    'AVP Micro video 2x48 1.5RU (AV-K248E15)':
        _avp(48, 2, 'Video', 0.34, 17.5, 0.81, 0.76, '248E15-K-AV-DD',
             'AV-K248E15'),
    'AVP Bantam 2x48 1RU (AP/TP-B248E1)':
        _avp(48, 2, 'Audio', 0.34, 17.0, 0.34, 0.51, '248E1-B-AP-TP-DD',
             'AP-B248E1, TP-B248E1'),
    'AVP Bantam 2x48 2RU (AP/TP-B248E2)':
        _avp(48, 2, 'Audio', 0.328, 16.624, 0.858, 0.604, '248E2-B-AP-TP-DD',
             'AP-B248E2, TP-B248E2'),
    'AVP Longframe RPT 2x24 2RU (AP/TP-A224E2)':
        _avp(24, 2, 'Audio', 0.625, 16.624, 0.85, 1.125, 'AP-A224E2',
             'AP-A224E2, TP-A224E2'),
})
# ✅ AVP panels from the AVP catalogue AMS25 v1.1 (added V9.16, 23-12-2026)
# Source: "Designation Layouts" pages of the catalogue PDF; every value is printed on the page in inches. For every layout
#   2 x first jack + (N - 1) x pitch = strip length within 0.2 mm, so the printed numbers agree with each other.
# Not added: RPT "Even Spaced" full enclosure / umbilical bantam. The catalogue prints 0.328 / 0.792 in, AVP's own DXF 248E1-B-AP-TP-DD
#   prints 0.34 / 0.51 in for AP-B248E1. Also not added: 4x48 micro (three strip heights), 1x8 modular (cell width not printed).
_DP = 'One label covers the TX and REC jacks of a circuit; the first position is the middle of the pair. '
def _avp_cat(ch, rows, cat, pitch_in, strip_in, height_in, first_in, page, models, note=''):
    p, s = round(pitch_in * 25.4, 4), round(strip_in * 25.4, 3)
    lw = min(p, int((s - (ch - 1) * p) * 10) / 10)              # end labels must stay on the strip
    return {'ports': ch, 'rows': rows, 'category': cat, 'label_width': lw, 'label_height': round(height_in * 25.4, 2), 'spacing': p,
            'total_length': s, 'center_gap': 0.0, 'side_margin': round((s - ch * p) / 2, 4),
            'source': (f'AVP catalogue AMS25 v1.1, page {page}, Designation Layouts, printed values: pitch {pitch_in:g} in, strip '
                       f'{strip_in:g} x {height_in:g} in, first position {first_in:g} in from the strip end. {note}Fits {models}. '
                       f'label_width={"pitch" if lw == p else "what fits the strip ends"} is derived.'),
            'verified': True}

def _avp_stereo(strip_in, height_in, first_in, page, models):
    """Bantam 48-way in 24 pairs: 0.312 in inside a pair, 0.682 in from pair to pair."""
    x = [round((first_in + 0.682 * (i // 2) + 0.312 * (i % 2)) * 25.4, 3) for i in range(48)]
    s, lw = round(strip_in * 25.4, 3), 7.92
    return {'ports': 48, 'rows': 2, 'category': 'Audio', 'label_width': lw, 'label_height': round(height_in * 25.4, 2),
            'spacing': round(0.341 * 25.4, 4), 'total_length': s, 'center_gap': 0.0, 'side_margin': round(x[0] - lw / 2, 3),
            'right_margin': round(s - x[-1] - lw / 2, 3), 'jack_x': x,
            'source': (f'AVP catalogue AMS25 v1.1, page {page}, Bantam Designation Layouts "Stereo Spaced", printed values: 0.312 in inside a '
                       f'pair, 0.682 in pair to pair, strip {strip_in:g} x {height_in:g} in, first jack {first_in:g} in from the strip end. '
                       f'Fits {models}. label_width=smallest jack distance is derived.'),
            'verified': True}

VERIFIED_TEMPLATES.update({
    'AVP Mini-WECO 2x32 1RU (AV-D232E1)':    _avp_cat(32, 2, 'Video', 0.5, 17.5, 0.328, 1.0, 9, 'AV-D232E1'),
    'AVP Mini-WECO 2x32 1.5RU (AV-D232E15)': _avp_cat(32, 2, 'Video', 0.5, 17.5, 0.634, 1.0, 9, 'AV-D232E15'),
    'AVP Mini-WECO 2x32 2RU (AV-D232E2)':    _avp_cat(32, 2, 'Video', 0.5, 17.5, 0.864, 1.0, 9, 'AV-D232E2'),
    'AVP Mini-WECO 2x34 1RU (AV-D234E1)':    _avp_cat(34, 2, 'Video', 0.5, 17.5, 0.328, 0.5, 9, 'AV-D234E1'),
    'AVP Mini-WECO 2x34 1.5RU (AV-D234E15)': _avp_cat(34, 2, 'Video', 0.5, 17.5, 0.634, 0.5, 9, 'AV-D234E15'),
    'AVP Mini-WECO 2x34 2RU (AV-D234E2)':    _avp_cat(34, 2, 'Video', 0.5, 17.5, 0.864, 0.5, 9, 'AV-D234E2'),
    'AVP Micro video 2x48 2RU (AV-K248E2)':  _avp_cat(48, 2, 'Video', 0.34, 17.5, 1.0, 0.76, 8, 'AV-K248E2'),
    'AVP RGB jackfield 2x8 circuits 2RU (VJF-RGB-2)':
        _avp_cat(8, 2, 'Video', 2.05, 17.0, 0.568, 1.325, 8, 'VJF-RGB-2, VPP-24K-RGB-2',
                 'One label covers the R, G and B jacks of a circuit (first jack 0.7 in, G 0.625 in further). '),
    'AVP Longframe RPT 2x24 1RU (AP-A224E1)':    _avp_cat(24, 2, 'Audio', 0.625, 17.0, 0.262, 1.313, 15, 'AP-A224E1'),
    'AVP Longframe RPT 2x26 1RU (AP-A226E1)':    _avp_cat(26, 2, 'Audio', 0.625, 17.0, 0.262, 0.688, 15, 'AP-A226E1'),
    'AVP Longframe RPT 2x24 1.5RU (AP-A224E15)': _avp_cat(24, 2, 'Audio', 0.625, 17.0, 0.568, 1.313, 15, 'AP-A224E15'),
    'AVP Longframe RPT 2x26 1.5RU (AP-A226E15)': _avp_cat(26, 2, 'Audio', 0.625, 17.0, 0.568, 0.688, 15, 'AP-A226E15'),
    'AVP Longframe RPT 2x26 2RU (AP-A226E2)':    _avp_cat(26, 2, 'Audio', 0.625, 16.624, 0.864, 0.5, 15, 'AP-A226E2'),
    'AVP Bantam 2x48 stereo-spaced 1RU (AP-B248S1)':    _avp_stereo(17.0, 0.34, 0.501, 18, 'AP-B248S1'),
    'AVP Bantam 2x48 stereo-spaced 1.5RU (AP-B248S15)': _avp_stereo(17.0, 0.634, 0.501, 18, 'AP-B248S15'),
    'AVP Bantam 2x48 stereo-spaced 2RU (AP-B248S2)':    _avp_stereo(16.624, 0.864, 0.313, 18, 'AP-B248S2'),
    'AVP Bantam 2x48 stereo-spaced 1RU, 444.5 mm strip (AM/AU-B248S1)':    _avp_stereo(17.5, 0.34, 0.751, '19 and 28', 'AM/AU-B248S1'),
    'AVP Bantam 2x48 stereo-spaced 1.5RU, 444.5 mm strip (AM/AU-B248S15)': _avp_stereo(17.5, 0.634, 0.751, '19 and 28', 'AM/AU-B248S15'),
    'AVP Bantam 2x48 stereo-spaced 2RU, 444.5 mm strip (AM/AU-B248S2)':    _avp_stereo(17.5, 0.864, 0.751, '19 and 28', 'AM/AU-B248S2'),
    'AVP Morph Bantam 2x48 even-spaced 1RU (AM-B248E1)':    _avp_cat(48, 2, 'Audio', 0.34, 17.5, 0.34, 0.76, 28, 'AM-B248E1'),
    'AVP Morph Bantam 2x48 even-spaced 1.5RU (AM-B248E15)': _avp_cat(48, 2, 'Audio', 0.34, 17.5, 0.634, 0.76, 28, 'AM-B248E15'),
    'AVP Morph Bantam 2x48 even-spaced 2RU (AM-B248E2)':    _avp_cat(48, 2, 'Audio', 0.34, 17.5, 0.864, 0.76, 28, 'AM-B248E2'),
    'AVP Datapatch RS422 1x16 1RU (JR-16)': _avp_cat(16, 1, _ND, 1.054, 17.0, 0.568, 0.595, 43, 'JR-16, JR-16N', _DP),
    'AVP Datapatch RS422 2x16 2RU (JR-32)': _avp_cat(16, 2, _ND, 1.046, 16.624, 0.8, 0.469, 43, 'JR-32, JR-32N', _DP),
    'AVP Datapatch RS422 2x24 2RU (JR-48)': _avp_cat(24, 2, _ND, 0.682, 16.624, 0.8, 0.469, 43, 'JR-48, JR-48N', _DP),
    'AVP Universal bulkhead 1x12 1RU (WK-U112E1)':         _avp_cat(12, 1, 'Video', 1.438, 17.0, 0.413, 0.594, 49, 'WK-U112E1-Z'),
    'AVP Universal bulkhead 2x12 2RU / 3RU (WK-U212E2/E3)': _avp_cat(12, 2, 'Video', 1.438, 17.0, 0.413, 0.594, 49, 'WK-U212E2-Z, WK-U212E3-Z'),
    'AVP Universal bulkhead 1x16 1RU (WK-U116E1)':         _avp_cat(16, 1, 'Video', 1.063, 17.0, 0.413, 0.528, 49, 'WK-U116E1-Z'),
    'AVP Universal bulkhead 2x16 2RU / 3RU (WK-U216E2/E3)': _avp_cat(16, 2, 'Video', 1.063, 17.0, 0.413, 0.528, 49, 'WK-U216E2-Z, WK-U216E3-Z'),
    'AVP Modular bulkhead 1x6 2RU (WK-MSB106E2)':
        _avp_cat(6, 1, 'Video', 2.65, 17.226, 0.413, 1.988, 52, 'WK-MSB106E2-Z, WK-M3B106E2-Z, WK-M3B106E2-Z-180',
                 'The page prints 0.663 in from the strip end to the first cell. '),
})
# ✅ Argosy (added V9.16, 23-12-2026): "Designation Strip" PDFs linked on argosycable.com, dimensions printed in mm on the drawings.
#   16-way: 1.10 + 16 x 26.80 + 15 x 0.20 + 1.10 = 434; 20-way: 434 printed; 24-way: 1.10 + 24 x 17.80 + 23 x 0.20 + 1.10 = 434.
#   The three strips are drawn at the same length, and the pitches measured on the drawings are 27.0, 21.7 and 18.0 mm.
def _argosy(ch, pitch, first, note):
    return {'ports': ch, 'rows': 1, 'category': 'Video', 'label_width': pitch, 'label_height': 8.0, 'spacing': pitch, 'total_length': 434.0,
            'center_gap': 0.0, 'side_margin': round((434.0 - ch * pitch) / 2, 3),
            'source': (f'Argosy drawing 00163 rev A "BNC Term" (argosycable.com, Designation Strip of F-type panel 100540), {ch}-way sheet: '
                       f'{note}, strip 8 mm high with 6 mm text cells, length 434 mm; first position {first:g} mm. '
                       f'Check the strip length of your panel: older Argosy panels may differ.'),
            'verified': True}

VERIFIED_TEMPLATES.update({
    'Argosy BNC / F termination panel 1x16, 434 mm strip': _argosy(16, 27.0, 14.5, 'cells 26.80 mm, 0.20 mm lines'),
    'Argosy BNC / F termination panel 1x20, 434 mm strip': _argosy(20, 21.68, 11.0, 'pitch 21.68 mm'),
    'Argosy BNC / F termination panel 1x24, 434 mm strip (100540)': _argosy(24, 18.0, 10.0, 'pitch 18 mm'),
    'Argosy B-gauge audio jackfield 2x32 1U (103944)': {
        'ports': 32, 'rows': 2, 'category': 'Audio', 'label_width': 13.198, 'label_height': 6.0, 'spacing': 13.198, 'total_length': 438.0,
        'center_gap': 0.0, 'side_margin': round((438.0 - 32 * 13.198) / 2, 3),
        'source': 'Argosy "Designation Strip" drawing of panel 103944 (argosycable.com), printed values: strip 438.0 x 6.0 mm, '
                  'pitch 13.198 mm, 14.4 mm from the strip end to the first jack. label_width=pitch is derived.',
        'verified': True},
})
# ✅ CommScope SYSTIMAX modular RJ45 panels (added V9.16, 23-12-2026): one paper label per 6 ports, four labels per 24 ports.
# Source: Word label templates on commscope.com/resources/labeling-templates. Label size is printed on the sheet; cell widths in twips.
#   The distance between two labels on the panel is not published, so the template is ONE label: use one bay per label.
def _commscope(cells_tw, w_in, sheet, models):
    x, c = [], 0
    for t in cells_tw: x.append(round((c + t / 2) / 1440 * 25.4, 3)); c += t
    s, lw = round(w_in * 25.4, 3), round(2 * x[0], 3)
    return {'ports': len(x), 'rows': 1, 'category': _ND, 'label_width': lw, 'label_height': 6.35, 'spacing': round(cells_tw[1] / 1440 * 25.4, 4),
            'total_length': s, 'center_gap': 0.0, 'side_margin': 0.0, 'right_margin': round(s - x[-1] - lw / 2, 3), 'jack_x': x,
            'source': (f'CommScope label template "{sheet}" (commscope.com/resources/labeling-templates): label {w_in:g} x 0.25 in printed on '
                       f'the sheet, cells {"/".join(map(str, cells_tw))} twips. One label = 6 ports; use one bay per label. Fits {models}. '
                       f'label_width=end cell width is derived.'),
            'verified': True}

VERIFIED_TEMPLATES.update({
    'CommScope M2400 / M4800 modular panel, 6-port label':
        _commscope((1017, 1076, 1076, 1076, 1076, 1017), 4.4, 'M2400 and M4800 Modular Panel Label Template', 'M2400, M4800'),
    'CommScope SYSTIMAX 360 MFTP / HFTP shielded panel, 6-port label':
        _commscope((850, 979, 979, 979, 979, 850), 3.9, 'MFTP and HFTP Shielded Panel Label Template', 'MFTP, HFTP'),
})
# ✅ Hubbell (read 23-12-2026): Word templates HPLBL4800 (HP series) and HPJLBL4800 (HPJ series) on hubbell.com, both 24 rows x 12 cells of 900 twips
#   (0.625 in), exact row height 540 twips (0.375 in). A pack is 100 sheets = 4800 six-port labels, so one label = 6 cells = 3.75 in. One bay = one label.
VERIFIED_TEMPLATES['Hubbell HP / HPJ series RJ45 panel, 6-port label (HPLBL4800 / HPJLBL4800)'] = {
    'ports': 6, 'rows': 1, 'category': _ND, 'label_width': 15.875, 'label_height': 9.525, 'spacing': 15.875, 'total_length': 95.25, 'center_gap': 0.0,
    'side_margin': 0.0,
    'source': 'Hubbell label templates HPLBL4800LabelTemplate.dotx and HPJLBL4800LabelTemplate.dotx (hubbell.com, Premise Wiring > Labeling): cells 900 twips '
              '(0.625 in), exact row height 540 twips (0.375 in), one label = 6 ports. Use one bay per label. Not for the HPJS and UDX series.',
    'verified': True}
# ✅ Switchcraft DS301X / DS303 (added V9.16, 23-12-2026): marking strip sheet drawn 8.12 in long, 13 cells "0.625 TYP", strips 0.22 in high;
#   "for mounting to a 1400 or 2600 series jack panel". A 26-jack row takes two strips, so the template is one strip of 13.
VERIFIED_TEMPLATES['Switchcraft 1400 / 2600 series 1/4 in jack panel, 13-way marking strip (DS301X / DS303)'] = {
    'ports': 13, 'rows': 1, 'category': 'Audio', 'label_width': 15.875, 'label_height': 5.59, 'spacing': 15.875, 'total_length': 206.375,
    'center_gap': 0.0, 'side_margin': 0.0,
    'source': 'Switchcraft drawing DS301X rev A (switchcraft.com), marking strip sheet DS303: 13 cells of 0.625 in, strip 0.22 in high, '
              'length printed 8.12 in (13 x 0.625 = 8.125). For 1400 and 2600 series jack panels; two strips per row of 26.',
    'verified': True}
# ✅ Bittree panel drawings (V9.16, 23-12-2026): 34 panel DWG files linked on the product pages of bittree.com, read jack by jack.
#   Layer DS_INSERT draws the paper strip; its length equals the strip length on Bittree's DSxxx-ASSY pages (0.002 in at most).
#   Correction: Bittree's Word templates show the two halves of a strip on separate lines and do not show the distance between them. The drawings do:
#   2x48 TT has 0.335 in pitch and 0.560 in across the middle, Mini-WECo has 0.515 in pitch. Versions up to V9.15 used an even pitch
#   without the middle distance, so TT labels were up to 2.9 mm and Mini-WECo labels up to 0.5 mm off at the strip ends.
def _bt_dwg(x_in, rows, cat, strip_in, height_mm, dwg, strip, fits, label_mm=None, even=True):
    """Panel from a Bittree drawing: jack centres in inches from the left end of the paper strip."""
    s, x = round(strip_in * 25.4, 3), [round(v * 25.4, 3) for v in x_in]
    lw = label_mm or min(round(min(b - a for a, b in zip(x, x[1:])), 3), int(min(x[0], s - x[-1]) * 20) / 10)
    pitch = round((x_in[1] - x_in[0]) * 25.4, 4)
    t = {'ports': len(x), 'rows': rows, 'category': cat, 'label_width': lw, 'label_height': height_mm, 'spacing': pitch, 'total_length': s,
         'center_gap': 0.0, 'side_margin': round(x[0] - (pitch if even else lw) / 2, 4), 'right_margin': round(s - x[-1] - (pitch if even else lw) / 2, 4),
         'source': (f'Bittree panel drawing {dwg}.dwg (bittree.com, read 23-12-2026): {len(x)} jack positions per row, first jack {x_in[0]:.3f} in from '
                    f'the end of the paper strip, strip {strip_in:g} in = {strip}. Fits {fits}. label_width is derived.'),
         'verified': True}
    if not even: t['jack_x'] = x
    return t

def _even(first, pitch, n): return [round(first + pitch * i, 4) for i in range(n)]
_BT_TT   = [round(.295 + .335 * i + (.225 if i >= 24 else 0), 4) for i in range(48)]                                  # centred on 16.56 in
_BT_TTS  = [round(.216 + .682 * (i // 2) + .312 * (i % 2) + (.13 if i >= 24 else 0), 4) for i in range(48)]            # pairs 0.312 / 0.370, middle 0.500
_BT_MIC  = [round(.488 + .335 * i + (.179 if i >= 24 else 0), 4) for i in range(48)]                                   # 0.514 across the middle
_BT_LF   = _even(1.0925, .625, 24)

for _n, _h, _d in (('Bittree 968 / PS96DB25i 2x48 TT 1RU (DS250-10)', 5.59, 'B96DCFNIBSE3M2OU12B'),
                   ('Bittree 968 / 969 / PS96DB25F 2x48 TT 1.5RU (DS800-10)', 17.27, 'B96DCFNIBSE3M2OU12B / B96DCFNSSTE3M2OU12B'),
                   ('Bittree 968 2x48 TT 2RU (DS870-10)', 19.05, 'B96DCFNIBSE3M2OU12B / B96DCFNSSTE3M2OU12B'),
                   ('Bittree 969 2x48 TT 2RU front-selectable (DS800-10SA)', 17.27, 'B96DCFNSSTE3M2OU12B')):
    _o = VERIFIED_TEMPLATES[_n]
    VERIFIED_TEMPLATES[_n] = _bt_dwg(_BT_TT, 2, 'Audio', 16.56, _h, _d, re.search(r'DS[\w-]+', _n[_n.rindex('('):])[0], re.search(r'fits (.+?)\. label', _o['source'])[1]
                                     + '; label height from the Bittree designation strip template', label_mm=8.5, even=False)
for _n in [k for k in VERIFIED_TEMPLATES if k.startswith('Bittree Mini-WECo')]:
    _t = VERIFIED_TEMPLATES[_n]; _p = round(.515 * 25.4, 4)
    _t.update(label_width=_p, spacing=_p, side_margin=round((_t['total_length'] - 32 * _p) / 2, 4),
              source=re.sub(r'\(pitch .+? twips, label', '(label', _t['source']) + ' Pitch 0.515 in from Bittree panel drawing S64S-1MWNBK.dwg.')

VERIFIED_TEMPLATES.update({
    'Bittree 968 2x48 TT stereo-spaced 1RU (DS250-10)':   _bt_dwg(_BT_TTS, 2, 'Audio', 16.56, 5.59, 'B96DCFNIBSE3S2OU12B', 'DS250-10', '968/968S 2x48 1RU stereo jack spacing', even=False),
    'Bittree 968 2x48 TT stereo-spaced 1.5RU (DS800-10)': _bt_dwg(_BT_TTS, 2, 'Audio', 16.56, 17.27, 'B96DCFNIBHE3S2OU12B', 'DS800-10', '968/968S 2x48 1.5RU stereo jack spacing', even=False),
    'Bittree 968 2x48 TT stereo-spaced 2RU (DS870-10)':   _bt_dwg(_BT_TTS, 2, 'Audio', 16.56, 19.05, 'B96DCFNIBTE3S2OU12B', 'DS870-10', '968/968S 2x48 2RU stereo jack spacing', even=False),
    'Bittree 488 long-frame 2x24 1RU (DS250-10)':         _bt_dwg(_BT_LF, 2, 'Audio', 16.56, 5.59, 'B48DCFNIBSE3M2OU12L', 'DS250-10', '488 series 2x24 1RU'),
    'Bittree 489 long-frame 2x24 1.5RU (DS580-10SA)':     _bt_dwg(_BT_LF, 2, 'Audio', 16.56, 12.7, 'B48DCFNSSHE3M2OU12L', 'DS580-10SA', '489S/489A 2x24 1.5RU'),
    'Bittree 489 long-frame 2x24 2RU (DS800-10SA)':       _bt_dwg(_BT_LF, 2, 'Audio', 16.56, 17.78, 'B48DCFNPBTE3M2OU12L', 'DS800-10SA', '489S/489A 2x24 2RU'),
    'Bittree WECO E-series 2x24 / Mini-Triax 2x24 2RU (DS870-10)':
        _bt_dwg(_BT_LF, 2, 'Video', 16.56, 18.44, 'CVP0115 / CVP3507 / CVP3508 / EB48T-2WTHD', 'DS870-10', 'EB48T, CVP0115, CVP3507, CVP3508'),
    'Bittree WECO 2x12 1RU (DS250-10)':  _bt_dwg(_even(1.375, 1.25, 12), 2, 'Video', 16.56, 5.59, 'B212S-2WTHD', 'DS250-10', 'standard WECo 2x12 1RU'),
    'Bittree WECO 2x12 2RU (DS870-10)':  _bt_dwg(_even(1.405, 1.25, 12), 2, 'Video', 16.56, 18.44, 'B212T-2WTHD', 'DS870-10', 'standard WECo 2x12 2RU'),
    'Bittree WECO 3x24 2RU (DS430-10)':  _bt_dwg(_even(1.2625, .625, 24), 3, 'Video', 16.9, 9.4, 'B72T-2WNXHD', 'DS430-10', 'standard WECo 3x24 2RU'),
    'Bittree Micro-Video 2x48 1RU (DS430-10)':   _bt_dwg(_even(.225, .35, 48), 2, 'Video', 16.9, 9.27, 'B96S-2MVTHD', 'DS430-10', 'High-Density Micro-Video 2x48 1RU'),
    'Bittree Micro-Video 2x48 1.5RU (16.9 in strip)': _bt_dwg(_even(.225, .35, 48), 2, 'Video', 16.9, 18.44, 'B96H-2MVTHD', '16.9 in strip on the drawing', 'High-Density Micro-Video 2x48 1.5RU'),
    'Bittree 12G+ Micro-Video 2x48 2RU (16.9 in strip)': _bt_dwg(_BT_MIC, 2, 'Video', 16.9, 18.44, 'S96T-2MVTDK', '16.9 in strip on the drawing', '12G+ Micro-Video 2x48 2RU', even=False),
    'Bittree 12G+ Micro-Video 2x32 2RU (16.9 in strip)': _bt_dwg(_even(.514, .512, 32), 2, 'Video', 16.9, 18.44, 'S64T-2MVTBK', '16.9 in strip on the drawing', '12G+ Micro-Video 2x32 2RU'),
    'Bittree 12G+ BNC / F bulkhead 1x16 1RU (DS580-10)': _bt_dwg(_even(.781, 1.0, 16), 1, 'Video', 16.562, 10.41, 'BH-B116A1B12 / CP0326', 'DS580-10', 'BNC 1x16 1RU BH-B116, F connector 1x16 CP0326'),
    'Bittree 12G+ BNC bulkhead 2x16 2RU (DS580-10)':     _bt_dwg(_even(.78, 1.0, 16), 2, 'Video', 16.56, 12.7, 'BH-B216A2B12', 'DS580-10', 'BNC 2x16 2RU BH-B216'),
    'Bittree 12G+ BNC bulkhead 1x24 1RU (DS580-20)':     _bt_dwg(_even(.62, .72, 24), 1, 'Video', 17.8, 10.16, 'BH-B124A1B12', 'DS580-20', 'BNC 1x24 1RU BH-B124'),
    'Bittree 12G+ BNC bulkhead 2x24 2RU (DS580-20)':     _bt_dwg(_even(.62, .72, 24), 2, 'Video', 17.8, 10.16, 'BH-B224A2B12', 'DS580-20', 'BNC 2x24 2RU BH-B224'),
    'Bittree 12G+ DIN 1.0/2.3 / Micro BNC bulkhead 2x48 1RU (DS430-15)':
        _bt_dwg(_even(.2075, .355, 48), 2, 'Video', 17.1, 9.52, 'BH-B248A2B12D / BH-B248A2B12M', 'DS430-15', 'BH-B248 with DIN 1.0/2.3 or Micro BNC; height 9.52 mm = visible area of the strip'),
    'Bittree F connector bulkhead 1x12 1RU (DS580-10)':  _bt_dwg(_even(1.406, 1.25, 12), 1, 'Video', 16.562, 10.41, 'CP0331', 'DS580-10', 'F connector 1x12 1RU CP0331'),
    'Bittree CAP0271 TT monitor patchbay 1x32 + MON 1RU (DS800-10)':
        _bt_dwg([*_even(.2909, .49, 32), 16.2559], 1, 'Audio', 16.56, 18.41, 'e-coustic-systems-monitor-patchbay-tt-audio-CAP0271', 'DS800-10',
                'CAP0271; port 33 = MON jack, 0.775 in after jack 32', even=False),
})
# Bittree B24 ARTIST E3 (Riedel Artist intercom patchbay): values printed on the drawing: first jack 0.110 in from the strip end, jack distance 0.710 in,
#   DS580-10/SA clear view 0.430 x 16.56 in, three strips. The end jacks are so close to the strip ends that the end labels are cut there.
VERIFIED_TEMPLATES['Bittree B24 ARTIST intercom 2x24 TT 2RU, 3 strips (DS580-10SA)'] = dict(
    _bt_dwg(_even(.110, .710, 24), 3, 'Intercom', 16.56, 10.92, 'B24-ARTIST-E3-AD-FINAL-6', 'DS580-10SA', 'B24E3ARTIST and B24E3ARTIST/D', label_mm=18.034, even=False),
    source='Bittree panel drawing B24-ARTIST-E3-AD-FINAL-6.pdf (bittree.com, read 23-12-2026), printed values: first jack 0.110 in from the strip end, jacks 0.710 in '
           'apart, DS580-10/SA clear view 0.430 x 16.56 in, 3 strips (product page). Fits B24E3ARTIST and B24E3ARTIST/D. label_width = jack distance; '
           'the first and last label are cut at the strip ends.')
# Compared with the panel's own drawing for V9.17 (16 more DWG files, 23-12-2026): jack positions agree within 0.03 mm, no value changed.
for _n, _d in {'968 / PS96DB25i 2x48 TT 1RU (DS250-10)': 'PS9625I', '968 / 969 / PS96DB25F 2x48 TT 1.5RU (DS800-10)': 'PS9625F',
               'Mini-WECo 1x32 1RU (DS800-10)': 'B32S1MWNHD / S32S-1MWNBK', 'Mini-WECo 2x32 1RU (DS250-10)': 'B64S2MWTHD',
               'Mini-WECo 2x32 1.5RU (DS800-10)': 'B64H2MWTHD / S64H-1MWNBK', 'Mini-WECo 2x32 2RU (DS870-10)': 'B64T2MWTHD / S64T-1MWNBK',
               'Mini-WECo 3x32 2RU (DS430-10)': 'B96T2MWTHD / S96T-1MWNBK', 'Keystone 1x24 1RU (DS430-10)': 'DSKP124B-LC',
               'XLR bulkhead / PS16DB25QX 1x16 1RU (DS380-10)': 'PS1625QXF / PS1625QXX / SBC100-4'}.items():
    VERIFIED_TEMPLATES['Bittree ' + _n]['source'] += f' Jack positions checked against Bittree panel drawing {_d}.dwg.'
# 📏 MEASURED ON MANUFACTURER DRAWINGS (added V9.12, 23-12-2026) — some values are not printed as numbers, so NOT "manufacturer".
# Neutrik NYS-SPP-L1: neutrik.com DXF nys-spp-l1-2.dxf (front view, scale 0.616 from the printed 483 mm width): jack circles
#   11.088 units apart = 18.000 mm; label recess between the vertical lines 99.2001 and 364.3567 = 430.45 mm, 6.06 mm high;
#   first jack 10.24 mm from its left end, last jack 6.21 mm from its right end.
# Switchcraft StudioPatch 9625: strip 8.25 x 0.24 in (209.6 x 6.1 mm) printed on drawing 9625_CD Rev 0A, one strip per 24 jacks;
#   pitch from Switchcraft's 96_Point_EZ_NORM_Patchbays_Template.doc (24 cells = 11748 twips -> 8.634 mm). The drawing shows the
#   24 cells flush with the strip end at the panel centre; the rest of the strip (about 2.4 mm) is at the outer end.
_NYS_L1_X = [round(10.24 + 18.0 * i, 2) for i in range(24)]
_SW9625 = {'ports': 24, 'rows': 2, 'category': 'Audio', 'label_width': 8.634, 'label_height': 6.1, 'spacing': 8.634,
           'total_length': 209.6, 'center_gap': 0.0, 'confidence': 'measured',
           'source': 'Strip 209.6 x 6.1 mm: Switchcraft drawing 9625_CD Rev 0A; pitch 8.634 mm: Switchcraft 96-point designation strip '
                     'template (.doc, 11748 twips / 24); end margins read off the drawing (about 0.5 mm). Print a test strip first.'}
_SW_REST = round(209.6 - 24 * 8.634, 3)
DEFAULT_TEMPLATES.update({
    'Neutrik NYS-SPP-L1 2x24': {
        'ports': 24, 'rows': 2, 'category': 'Audio', 'label_width': 18.0, 'label_height': 6.0, 'spacing': 18.0,
        'total_length': 430.45, 'center_gap': 0.0, 'side_margin': 1.24, 'right_margin': -2.79, 'jack_x': _NYS_L1_X,
        'confidence': 'measured',
        'source': 'Measured on Neutrik drawing nys-spp-l1-2.dxf (neutrik.com, 23-12-2026): pitch 18.0 mm, label recess 430.45 x 6.06 mm. '
                  'The recess is not named in the drawing. Print a test strip first.'},
    'Switchcraft StudioPatch 9625 2x24 - left half (J01-J24)':  dict(_SW9625, side_margin=_SW_REST, right_margin=0.0),
    'Switchcraft StudioPatch 9625 2x24 - right half (J25-J48)': dict(_SW9625, side_margin=0.0, right_margin=_SW_REST),
})
# Switchcraft TT EZ NORM (added V9.16, 23-12-2026): drawings DS368 / DS371 / DS372 / DS373 rev A print the marking strip 16.76 in long,
#   0.63 or 1.05 in high, 22 cells of 0.68 in and 0.29 in at the centre. One cell = 2 TT jacks (0.34 in, as on the 9625 strip template);
#   the jack positions inside a cell are derived, so this is "measured". DS371 is titled "TT EZ NORM 2RU"; DS368 has the 1.5RU end strips.
def _sw_eznorm(height_mm, kits, ru):
    half = [16.76 / 2 - 0.145 - 0.34 * (23 - i) - 0.17 for i in range(24)]
    x = [round(v * 25.4, 3) for v in half] + [round((16.76 - v) * 25.4, 3) for v in reversed(half)]
    s = round(16.76 * 25.4, 3)
    return {'ports': 48, 'rows': 2, 'category': 'Audio', 'label_width': 8.63, 'label_height': height_mm, 'spacing': 8.636, 'total_length': s,
            'center_gap': 0.0, 'side_margin': round(x[0] - 4.315, 3), 'right_margin': round(s - x[-1] - 4.315, 3), 'jack_x': x,
            'confidence': 'measured',
            'source': f'Switchcraft drawings {kits} rev A: marking strip 16.76 in (425.7 mm) x {height_mm:g} mm, 0.68 in cells, 0.29 in at the '
                      f'centre. One cell covers 2 jacks; jacks 0.34 in apart are derived. {ru} from the drawing title / end-strip height. '
                      f'Print a test strip first.'}
DEFAULT_TEMPLATES.update({
    'Switchcraft TT EZ NORM 2x48 1.5RU (strip kit DS368 / DS372)': _sw_eznorm(15.9, 'DS368 / DS372', '1.5RU'),
    'Switchcraft TT EZ NORM 2x48 2RU (strip kit DS371 / DS373)':   _sw_eznorm(26.5, 'DS371 / DS373', '2RU'),
})
# Bittree DSGIGE124D: the drawing is a PDF imported 1:1 into DSGIGE124D.dwg (panel 19 in); it prints no port or strip dimension, so 📏.
#   Port centres in inches from the strip end: four groups of 6, groups 4.275 in apart; strip outline 16.551 x 0.415 in (DS580-10NH, 16.56 in).
_x = [round((g * 4.2752 + v) * 25.4, 3) for g in range(4) for v in (.364, .971, 1.560, 2.168, 2.756, 3.365)]
DEFAULT_TEMPLATES['Bittree DSGIGE124D RJ45 1x24 (4 x 6) 1RU (DS580-10NH)'] = {
    'ports': 24, 'rows': 1, 'category': 'Network / Data', 'label_width': 14.9, 'label_height': 10.41, 'spacing': 15.25, 'total_length': 420.624,
    'center_gap': 0.0, 'side_margin': round(_x[0] - 7.45, 3), 'right_margin': round(420.624 - _x[-1] - 7.45, 3), 'jack_x': _x, 'confidence': 'measured',
    'source': 'Bittree drawing DSGIGE124D.dwg (bittree.com, read 23-12-2026): port centres and strip measured on the 1:1 front view, not printed as numbers; '
              'strip 16.56 in = DS580-10NH. Print a test strip first.'}
# 📏 Original factory templates: the author states these are real-world dimensions, not estimates.
_ORIGINAL_SRC = 'Original JackStrip factory template — real-world dimensions per author (not manufacturer-published).'
for _n, _t in DEFAULT_TEMPLATES.items():
    _t.setdefault('confidence', 'measured'); _t.setdefault('source', _ORIGINAL_SRC)
for _t in VERIFIED_TEMPLATES.values():
    _t['confidence'] = 'manufacturer'
DEFAULT_TEMPLATES.update(VERIFIED_TEMPLATES)   # factory templates: protected from deletion
PUBLIC_NAMES = frozenset(DEFAULT_TEMPLATES)

# ─────────────────────────────────────────────────────────────
# 🔎 Product codes (V9.15) — which template a product uses, so a panel can be found by its catalogue number
# Canford: every product page of canford.co.uk that links a strip template was read on 23-12-2026; the row count is taken from the
#   product title. Pages whose connector count differs from the template were left out. "4000~4002" = 4000, 4001, 4002.
# Bittree: part numbers of its shop, see _BITTREE_CODES. Mosses & Mitchell and AVP codes are read from the templates' own source text.
# ─────────────────────────────────────────────────────────────
_BNC_N = 'Canford BNC / DIN 1.0/2.3 / Micro BNC panel '
_CANFORD_CODES = {
    'Canford BNC panel 12-way, 37.55 mm (48-4751, 48-4791)': '1=48:4000~4001,4051,4071,4751,4771|2=48:4008~4009,4055,4075,4161,4165,4755,4775,4791,4795|3=48:4016~4017,4059,4079,4759,4779|4=48:4024~4025,4064,4084,4764,4784',
    _BNC_N + '16-way, 27.53 mm (48-4741)': '1=48:3772,4002~4003,4052,4072,4752,4772|2=48:3100~3101,3120~3121,4010~4011,4056,4076,4162,4166,4171,4174,4741,4744,4756,4776,4792,4796|3=48:4018~4019,4061,4081,4761,4781|4=48:4026~4027,4065,4085,4765,4785',
    _BNC_N + '20-way, 21.74 mm (48-4742)': '1=48:3773,4004~4005,4040~4041,4044~4045,4053,4073,4753,4773|2=48:3102~3103,3122~3123,4012~4013,4057,4077,4163,4167,4172,4175,4742,4745,4757,4777,4793,4797|3=48:4020~4021,4062,4082,4762,4782|4=48:4028~4029,4066,4086,4766,4786',
    _BNC_N + '24-way, 17.96 mm (48-4014)': '1=48:4006~4007,4042~4043,4046~4047|2=48:3104~3105,3124~3125,4014~4015|3=48:4022~4023|4=48:4030~4031',
    'Canford BNC 12G panel 1U 2x24, 18.13 mm (48-4743)': '1=48:3774,4054,4074,4754,4774|2=48:4058,4078,4173,4176,4743,4746,4758,4778|3=48:4063,4083,4763,4783|4=48:4067,4087,4767,4787',
    'Canford BNC 12G panel 2U angled 2x24, 18.05 mm (48-4794)': '2=48:4164,4168,4794,4798',
    'Canford DIN 1.0/2.3 / Micro BNC panel 1U 2x32 (48-3106)': '2=48:3106~3107,3126~3127',
    'Canford DIN 1.0/2.3 / Micro BNC panel 1U 2x48 (48-3108)': '2=48:3108~3109,3128~3129',
    'Canford microMUSA 12G UHD 1U 2x48 (48-4511)': '2=48:4511~4513',
    'Canford B-Gauge jackfield 1U 2x20 mono-pitch (45-4210)': '2=45:4210~4211',
    'Canford B-Gauge jackfield 1U 2x24 mono-pitch (45-4220)': '2=45:4220~4221',
    'Canford B-Gauge jackfield 1U 2x26 mono-pitch (45-4230)': '2=45:4230~4231',
    'Canford Bantam jackfield 1U 2x48 mono-pitch, centre-space (45-4150)': '2=45:4150~4151',
    'Canford MUSA 3G HD 1U 2x20 (48-4314/4315)': '2=48:4314~4315,4322',
    'Canford MUSA 3G HD 1U 2x24 (48-4318/4319)': '2=48:4318~4319,4323',
    'Canford MUSA 3G HD 1U 2x26 (48-4320/4321)': '2=48:4320~4321,4324',
    'Canford MUSA 3G HD 1U 2x32 / microMUSA (48-4381/4383)': '2=48:4381~4383,4506~4508',
    'Canford MUSA 3G HD 2U 3x16, two-way / monitoring (48-4370)': '3=48:4370~4371',
    'Canford MUSA 3G HD 2U 2x20 (48-4344/4345)': '2=48:4344~4345|3=48:4374~4375|4=48:4350~4351',
    'Canford MUSA 3G HD 2U 2x24 (48-4348/4349)': '2=48:4348~4349|3=48:4378~4379|4=48:4352~4353',
    'Canford microMUSA 12G UHD 1U 2x24 (48-4501)': '2=48:4501~4503',
    'Canford 4.1mm connection panel 32-way PA1/114': '1=45:101~102',
    'Canford termination panel 1U 1x12 9-pin D-sub': '1=45:3380~3381',
    'Canford XLR / universal panel 16-way, 27 mm (45-3300)': '1=45:3300~3303,3308~3309,3318~3325,3331,3351,3387,3390~3391 46:542,545,552,555,562,565|2=45:3304~3307,3314~3317,3388,3392~3393,3396~3398|3=45:3310~3313,3389,3394~3395',
    'Canford universal connection panel 8-way (45-3355)': '1=45:3329,3355~3357',
    'Canford universal connection panel 12-way (45-3365)': '1=45:3330,3365~3367',
    'Canford universal connection panel, half rack 7-way (45-3370)': '1=45:3370~3372|2=45:3373~3375|3=45:3376~3378',
    'Canford RJ45 PRO patch panel 1x8 (45-3440)': '1=45:3420~3421,3440~3441,3460~3461,3531,3534,3550~3551,3591,3594',
    'Canford RJ45 PRO patch panel 1x16 (45-3444)': '1=45:3424~3425,3444~3445,3464~3465,3532,3535,3554~3555,3592,3595',
    'Canford RJ45 PRO patch panel 1x24 (45-3448)': '1=45:3428~3429,3448~3449,3468~3469,3533,3536,3558~3559,3593,3596',
    'Canford Ethercon termination panel 1x8 (46-551)': '1=46:541,544,551,554,561,564',
    'Canford Keystone connection panel 1x8 (44-3795)': '1=44:3795~3796',
    'Canford Keystone connection panel 1x16 (44-3793)': '1=44:3793~3794',
    'Canford Keystone connection panel 1x24 (44-3791)': '1=44:3791~3792',
    'Canford opticalCON panel 8-way (46-3480)': '1=46:3480,3483,3490,3493',
    'Canford opticalCON panel 12-way (46-3481)': '1=46:3481,3484,3491,3494',
    'Canford opticalCON / fibre panel 16-way, 26.5 mm (46-3482)': '1=46:3482,3485,3492,3495,3587~3589,3607~3609,3627~3629,3647~3649,3667~3669,3707~3709,3727~3729,3847~3849,3867~3869,3887~3889,3907~3909,3927~3929,3947~3949,3967~3969',
    'Canford fibre panel LC duplex 20-way (46-3671)': '1=46:3591~3593,3611~3613,3631~3633,3651~3653,3671~3673,3691~3693,3711~3713,3731~3733,3831~3833,3851~3853,3871~3873,3891~3893,3911~3913,3931~3933,3951~3953,3971~3973',
    'Canford fibre panel LC duplex 24-way (46-3674)': '1=46:3514~3516,3554~3556,3594~3596,3614~3616,3634~3636,3654~3656,3674~3676,3694~3696,3714~3716,3734~3736,3754~3756,3794~3796,3834~3836,3854~3856,3874~3876,3894~3896,3914~3916,3934~3936,3954~3956,3974~3976|2=46:3534~3536,3574~3576,3774~3776,3814~3816',
    'Canford fibre panel SC simplex 16-way (46-3587)': '1=46:3507~3509,3547~3549,3587~3589,3747~3749,3787~3789|2=46:3527~3529,3567~3569,3767~3769,3807~3809',
    'Canford fibre panel ST 20-way (46-3511)': '1=46:3511~3513,3551~3553,3791~3793|2=46:3531~3533,3571~3573,3771~3773,3811~3813',
    'Canford tailboard panel 2U 2-way (47-9165)': '1=47:9160,9165,9310,9315',
    'Canford tailboard panel 2U 4-way (47-8586)': '1=44:8801,8806 47:8581,8586,9101,9106,9111,9116,9131,9136,9141,9146,9161,9166,9221,9226,9231,9236,9251,9256,9261,9266,9271,9274,9281,9286,9291,9296,9301,9306,9311,9316,9362,9372,9382,9392,9412,9422,9432,9442,9452,9462,9472,9482,9512,9522,9532,9542',
    'Canford tailboard panel 2U 5-way (47-8587)': '1=44:8802,8807 47:8582,8587,9102,9107,9112,9117,9132,9137,9142,9147,9222,9227,9232,9237,9252,9257,9262,9267,9272,9275,9282,9287,9292,9297,9302,9307,9363,9373,9383,9393,9413,9423,9433,9443,9453,9463,9473,9483,9513,9523,9533,9543',
    'Canford tailboard panel 2U 6-way (47-8588)': '1=44:8803,8808 47:8583,8588,9103,9108,9113,9118,9133,9138,9143,9148,9162,9167,9223,9228,9233,9238,9253,9258,9263,9268,9283,9288,9293,9298,9312,9317,9364,9374,9384,9394,9414,9424,9434,9444,9454,9464,9474,9484,9514,9524,9534,9544',
    'Canford tailboard panel 2U 7-way (47-8589)': '1=44:8804,8809 47:8584,8589,9104,9109,9114,9119,9134,9139,9144,9149,9224,9229,9234,9239,9254,9259,9264,9269,9284,9289,9294,9299,9365,9375,9385,9395,9415,9425,9435,9445,9455,9465,9475,9485,9515,9525,9535,9545',
    'Canford tailboard panel 2U 8-way (47-9551)': '1=44:8811~8812 47:9163,9168,9218~9219,9313,9318,9366,9376,9386,9396,9416,9426,9436,9446,9456,9466,9476,9486,9491~9498,9501~9508,9516,9526,9536,9546,9551~9554 50:2408,2418,2428,2438,2448,2458,2468,2478',
    'Canford DVI feedthrough panel 1U 4-way (45-3521)': '1=45:3521~3523',
    'Canford DVI feedthrough panel 1U 6-way (45-3524)': '1=45:3524~3526',
    'Mosses & Mitchell B-gauge 20-way, 8 mm strip (45-120 to 820)': '1=45:120|2=45:220,720|3=45:320,820|4=45:420|5=45:520|6=45:620',
    'Mosses & Mitchell B-gauge 24-way, 8 mm strip (45-124 to 824)': '1=45:124|2=45:224,724|3=45:324,824|4=45:424|5=45:524|6=45:624',
    'Mosses & Mitchell B-gauge 26-way, 8 mm strip (45-126 to 826)': '1=45:126|2=45:226,726|3=45:326,826|4=45:426|5=45:526|6=45:626',
}

def _expand_codes(text):
    """'2=48:10~12,15 45:7' → (code, rows) pairs."""
    for part in text.split('|'):
        rows, groups = part.split('=')
        for g in groups.split():
            pre, nums = g.split(':')
            for n in nums.split(','):
                a, _, b = n.partition('~')
                for k in range(int(a), int(b or a) + 1): yield f'{pre}-{k}', int(rows)

# Bittree part numbers as listed on bittree.com on 23-12-2026; "{a,b}" = one of these. Left out: products whose strip was not checked on a drawing or
#   strip template (harness 968 in 1.5 / 2RU, 481, 961, RS-422, RGB, BIPS, 12G+ Micro-Video in 1 and 1.5RU, BNC 1x32, fibre inserts).
def _bt_codes(ru, spacing, prog, rears):
    norm = f'{{FN{prog}{{B,I,L}},HN{prog}{{B,I,L}},NN{prog}{{B,I}}}}' if prog in 'IAP' else '{F,H,N}N' + prog + 'S'
    return f'B96DC-{norm}{ru}/{rears} {spacing}2OU{{12,7}}B'
_R3, _R4 = '{D25,E3,E90}', '{D25,E3,E90,ID}'
_B48 = lambda ru, prog, rears: _bt_codes(ru, 'M', prog, rears).replace('B96DC', 'B48DC')[:-1] + 'L'
_BITTREE_CODES = {
    '968 / PS96DB25i 2x48 TT 1RU (DS250-10)': [_bt_codes('S', 'M', 'I', _R3), _bt_codes('S', 'M', 'R', _R3), 'PS96DB25i',
        'B96DH-{FNI{B,I,L},HNI{B,I,L},NNI{B,I},{F,H,N}NRS}S/{E3 M2OU48B RP{1,2},ID M2OU48B RP2}'],
    '968 / 969 / PS96DB25F 2x48 TT 1.5RU (DS800-10)': [_bt_codes('H', 'M', 'I', _R4), _bt_codes('H', 'M', 'R', _R4), _bt_codes('H', 'M', 'S', _R4),
        _bt_codes('H', 'M', 'A', _R3), 'PS96DB25f'],
    '968 2x48 TT 2RU (DS870-10)': [_bt_codes('T', 'M', 'I', _R4), _bt_codes('T', 'M', 'R', _R4)],
    '969 2x48 TT 2RU front-selectable (DS800-10SA)': [_bt_codes('T', 'M', 'S', _R4), _bt_codes('T', 'M', 'A', _R3)],
    '968 2x48 TT stereo-spaced 1RU (DS250-10)': [_bt_codes('S', 'S', 'I', _R3), _bt_codes('S', 'S', 'R', _R3)],
    '968 2x48 TT stereo-spaced 1.5RU (DS800-10)': [_bt_codes('H', 'S', 'I', _R4), _bt_codes('H', 'S', 'R', _R4)],
    '968 2x48 TT stereo-spaced 2RU (DS870-10)': [_bt_codes('T', 'S', 'I', _R4), _bt_codes('T', 'S', 'R', _R4)],
    '488 long-frame 2x24 1RU (DS250-10)': [_B48('S', 'I', '{E3,E90}')],
    '489 long-frame 2x24 1.5RU (DS580-10SA)': [_B48('H', 'S', '{E3,E90,ID}'), _B48('H', 'P', '{E3,E90,ID}')],
    '489 long-frame 2x24 2RU (DS800-10SA)': [_B48('T', 'S', '{E3,E90,ID}'), _B48('T', 'P', '{E3,E90,ID}')],
    'PS48DB25F 2x24 TT desktop (DS800-04)': ['PS48DB25F'],
    'CAP0271 TT monitor patchbay 1x32 + MON 1RU (DS800-10)': ['CAP0271', 'B32DC-NNNIS/E3D25 M1OO12B'],
    'B24 ARTIST intercom 2x24 TT 2RU, 3 strips (DS580-10SA)': ['B24E3ARTIST{,/D}'],
    'Mini-WECo 1x32 1RU (DS800-10)': ['{B,G}32S-1MW{N,T}HD', 'S32S-1MWNBK'],
    'Mini-WECo 2x32 1RU (DS250-10)': ['{B,G}64S-{1,2}MW{N,T}HD', 'S64S-1MWNBK', 'B64S-AV75{,N}'],
    'Mini-WECo 2x32 1.5RU (DS800-10)': ['{B,G}64H-{1,2}MW{N,T}HD', 'S64H-1MWNBK', 'B64{H,T}-AV75{,N}'],
    'Mini-WECo 2x32 2RU (DS870-10)': ['{B,G}64T-{1,2}MW{N,T}HD', 'S64T-1MWNBK'],
    'Mini-WECo 3x32 2RU (DS430-10)': ['{B,G}96T-{1,2}MW{N,T}HD', 'S96T-1MWNBK'],
    'WECO E-series 2x24 / Mini-Triax 2x24 2RU (DS870-10)': ['EB48T-2WTHD', 'CVP{0115,3507,3508}'],
    'WECO 2x12 1RU (DS250-10)': ['{B,G}212S-{1,2}W{N,T}HD'], 'WECO 2x12 2RU (DS870-10)': ['{B,G}212T-{1,2}W{N,T}HD'],
    'WECO 3x24 2RU (DS430-10)': ['B72T-2W{N,T}XHD'],
    'Micro-Video 2x48 1RU (DS430-10)': ['B96S-{1,2}MV{N,T}HD'], 'Micro-Video 2x48 1.5RU (16.9 in strip)': ['B96H-{1,2}MV{N,T}HD'],
    '12G+ Micro-Video 2x48 2RU (16.9 in strip)': ['S96T-{1MVN,2MVT}{D,M}K'], '12G+ Micro-Video 2x32 2RU (16.9 in strip)': ['S64T-{1MVN,2MVT}{B,D,M}K'],
    '12G+ BNC / F bulkhead 1x16 1RU (DS580-10)': ['BH-B116A1B12', 'CP0326'], '12G+ BNC bulkhead 2x16 2RU (DS580-10)': ['BH-B216A2B12'],
    '12G+ BNC bulkhead 1x24 1RU (DS580-20)': ['BH-B124A{0,1}B12'], '12G+ BNC bulkhead 2x24 2RU (DS580-20)': ['BH-B224A{0,2}B12'],
    '12G+ DIN 1.0/2.3 / Micro BNC bulkhead 2x48 1RU (DS430-15)': ['BH-B248A{0,2}B12{D,M}'], 'F connector bulkhead 1x12 1RU (DS580-10)': ['CP0331'],
    'XLR bulkhead / PS16DB25QX 1x16 1RU (DS380-10)': ['PS16DB25QX{F,FM,M,Q,X}', 'SBCCRB{01,02,09}'],
    'Keystone 1x24 1RU (DS430-10)': ['DSKP124B-ST', 'DSKP124{B,N}-{SC,C6F,C6FS,LC,LCA,C6APS,C6P}'],
    'DSGIGE124D RJ45 1x24 (4 x 6) 1RU (DS580-10NH)': ['DSGIGE124D'],
}

def _braces(s):
    """'a{b,c{1,2}}' → ab, ac1, ac2"""
    i = s.find('{')
    if i < 0: return [s]
    depth, parts, start = 0, [], i + 1
    for k in range(i, len(s)):
        ch = s[k]
        if ch == '{': depth += 1
        elif ch == ',' and depth == 1: parts.append(s[start:k]); start = k + 1
        elif ch == '}':
            depth -= 1
            if not depth: parts.append(s[start:k]); break
    return [s[:i] + a + b for p in parts for a in _braces(p) for b in _braces(s[k + 1:])]

def _norm_code(s): return re.sub(r'[^a-z0-9]', '', s.lower())

def _build_product_index():
    out = []
    for name, text in _CANFORD_CODES.items():
        out += [(code, name, rows) for code, rows in _expand_codes(text)]
    for name, t in VERIFIED_TEMPLATES.items():
        src = t.get('source', '')
        if name.startswith('Mosses & Mitchell') and name not in _CANFORD_CODES:
            m = re.search(r'for Mosses & Mitchell 45-([\d, ]+):', src)
            out += [(f'45-{c.strip()}', name, None) for c in m.group(1).split(',')]
        elif name.startswith('AVP '):
            m = re.search(r'Fits (.+?)\. label_width', src)
            for item in m.group(1).split(','):                    # "AJ/AM/AU-A224E1" → AJ-A224E1, AM-A224E1, AU-A224E1
                pre, _, model = item.strip().partition('-')
                out += [(f'{x}-{model}', name, None) for x in pre.split('/')]
        elif name.startswith('Argosy '):
            out += [(c, name, None) for c in re.findall(r'\((\d{6})\)', name)]
    out += [(c, n, None) for n in VERIFIED_TEMPLATES if n.startswith('Hubbell') for c in ('HPLBL4800', 'HPJLBL4800', 'HP624', 'HP648', 'HP696', 'HPJ24', 'HPJ48', 'HPJ72')]
    return out + [(c, 'Bittree ' + n, None) for n, pats in _BITTREE_CODES.items() for p in pats for c in _braces(p)]

PRODUCT_INDEX = _build_product_index()          # (product code, template name, rows or None)

# Type letters for searching: "V 2x32". They come from the category, so no template name (old projects refer to it) contains one.
PANEL_TYPES = {'V': ('Video', '#2563EB'), 'A': ('Audio', '#15803D'), 'N': ('Network / Data', '#7C3AED'),
               'F': ('Fibre', '#0E7490'), 'I': ('Intercom', '#BE185D'), 'P': ('Power', '#B91C1C')}
CATEGORIES = [c for c, _ in PANEL_TYPES.values()] + ['Custom']
_ALSO_TYPES = {n: 'V' for n in VERIFIED_TEMPLATES if n.startswith(('Canford XLR / universal', 'Canford universal connection'))}   # any D-shape connector

def panel_types(name, t):
    """Type letters of a template, main one first; '' for the category Custom."""
    return next((k for k, (c, _) in PANEL_TYPES.items() if c == t.get('category')), '') + _ALSO_TYPES.get(name, '')

def split_type(query):
    """'v 2x32' -> ('V', '2x32'). The letter must be the first word."""
    w = query.split(None, 1)
    if w and w[0].upper() in PANEL_TYPES: return w[0].upper(), w[1] if len(w) > 1 else ''
    return '', query

def panel_category(cat, model):
    """Category of a stored bay. Factory panels take the current one: V9.16 and V9.17 saved a wrong name for 14 video panels."""
    return DEFAULT_TEMPLATES[model]['category'] if model in DEFAULT_TEMPLATES else cat

def find_panels(query, library, limit=60, kind=''):
    """Search by product code or by words. A type letter as first word, or `kind`, limits the result to that type.
    Returns [(template name, product code or '', rows or None)], best match first."""
    letter, rest = split_type(query)
    if letter or kind:
        phrase = ' '.join(query.lower().split())                                  # "F connector" is also the name of a video connector
        named = [(n, '', None) for n in library if rest.strip() and re.search(rf'(?<!\w){re.escape(phrase)}', n.lower())] if letter else []
        hits = find_panels_any(rest, {n: t for n, t in library.items() if (letter or kind) in panel_types(n, t)}, limit)
        return (named + [h for h in hits if h not in named])[:limit]
    return find_panels_any(query, library, limit)

def find_panels_any(query, library, limit=60):
    q = _norm_code(query); words = query.lower().replace('×', 'x').replace('m&m', 'mosses').split()
    if not q: return [(n, '', None) for n in library][:limit]
    out, seen = [], set()
    def add(n, code='', rows=None):
        if n in library and (n, code) not in seen and not (not code and any(k[0] == n for k in seen)):
            seen.add((n, code)); out.append((n, code, rows))
    if len(q) >= 3 and any(ch.isdigit() for ch in q):
        near = []
        for code, n, rows in PRODUCT_INDEX:
            c = _norm_code(code)
            if c == q: add(n, code, rows)
            elif c.startswith(q) or len(q) >= 4 and q in c: near.append((n, code, rows))
        first = {}                                                                # one code of every model first: Bittree lists up to 161 codes per model
        for item in near: first.setdefault(item[0], item)
        for item in (*first.values(), *near): add(*item)
    for n in library:
        if all(w in n.lower() for w in words): add(n)
    for n, t in library.items():
        if all(w in f"{n} {t.get('category', '')} {t.get('source', '')}".lower() for w in words): add(n)
    return out[:limit]

# ─────────────────────────────────────────────────────────────
# 🏠 Editions — one source, two builds
#    GitHub edition: build_exe.bat, no private data.
#    Local edition : build_local.bat bundles the file named by JACKSTRIP_LOCAL as local_templates.json inside the EXE.
# ─────────────────────────────────────────────────────────────
def load_local_templates():
    path = os.path.join(sys._MEIPASS, 'local_templates.json') if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS') \
        else os.environ.get('JACKSTRIP_LOCAL', '')
    if not path or not os.path.isfile(path): return {}
    try:
        with open(path, encoding='utf-8') as f: data = json.load(f)
        return {str(k): dict(v) for k, v in data.items() if isinstance(v, dict) and 'ports' in v and k not in PUBLIC_NAMES}
    except (OSError, ValueError, AttributeError):
        return {}

LOCAL_TEMPLATES = load_local_templates()
DEFAULT_TEMPLATES = {**LOCAL_TEMPLATES, **DEFAULT_TEMPLATES}      # private panels first in the model list
EDITION = 'LOCAL' if LOCAL_TEMPLATES else ''
VERSION_TEXT = f'{APP_VERSION} {EDITION}'.strip()
START_MODEL = next(iter(DEFAULT_TEMPLATES))

# ─────────────────────────────────────────────────────────────
# 🎯 Confidence levels — how much each template's dimensions can be trusted
# ─────────────────────────────────────────────────────────────
CONF_LEVELS = {
    'manufacturer': ('✅', 'Manufacturer data', '#22C55E'),
    'measured':     ('📏', 'Measured', '#22D3EE'),
    'estimated':    ('⚠️', 'Estimated / unverified', '#FFC233'),
    'modified':     ('✏️', 'Modified in this project', '#FFC233'),
}
TRUSTED_LEVELS = ('manufacturer', 'measured')
_DIM_KEYS = (('label_width', 'label_width'), ('label_height', 'label_height'), ('spacing', 'spacing'),
             ('center_gap', 'center_gap'), ('side_margin', 'side_margin'))

def template_confidence(t):
    """Level of a template dict. Unknown provenance (older custom templates) = estimated."""
    lvl = t.get('confidence')
    if lvl in CONF_LEVELS: return lvl
    return 'manufacturer' if t.get('verified') else 'estimated'

def conf_label(level, with_icon=True):
    icon, text, _ = CONF_LEVELS.get(level, CONF_LEVELS['estimated'])
    return f'{icon} {T(text)}' if with_icon else T(text)

def conf_color(level):
    return C(CONF_LEVELS.get(level, CONF_LEVELS['estimated'])[2])

def derive_confidence(c, library):
    """For projects/Excel files without a stored level: compare the bay with its library template."""
    t = library.get(c.panel_model)
    if not t: return 'estimated', ''
    tjx = clean_jack_x(t.get('jack_x'), safe_int(t.get('ports'), 0), safe_float(t.get('total_length'), 0.0))
    if (tjx is None) != (c.jack_x is None): return 'modified', ''
    if tjx and (any(abs(a - b) > 0.005 for a, b in zip(tjx, c.jack_x)) or abs(c.total_length - t['total_length']) > 0.005):
        return 'modified', ''
    if abs(c.right_margin - safe_float(t.get('right_margin'), t.get('side_margin', -999))) >= 0.005: return 'modified', ''
    same = all(abs(float(getattr(c, a)) - float(t.get(k, -999))) < 0.005 for k, a in _DIM_KEYS) \
        and int(t.get('ports', -1)) == int(c.ports_count) and int(t.get('rows', 2)) == int(c.rows_count)
    return (template_confidence(t), t.get('source', '')) if same else ('modified', '')

def get_resource_path(relative_path):
    """دالة استخراج الملفات المدمجة للنسخة البورتابل (PyInstaller)"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def encrypt_data(d, k=DB_KEY):
    s = json.dumps(d, ensure_ascii=False)
    return base64.b64encode(bytearray(b ^ k[i % len(k)] for i, b in enumerate(s.encode('utf-8')))).decode('utf-8')

def decrypt_data(s, k=DB_KEY):
    try:
        b = base64.b64decode(s.encode('utf-8'))
        return json.loads(bytearray(x ^ k[i % len(k)] for i, x in enumerate(b)).decode('utf-8'))
    except: return None

def app_dir():
    """Folder of the program itself (the EXE when frozen), NOT the current working directory."""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))

def _user_data_dir():
    from PySide6.QtCore import QStandardPaths
    d = QStandardPaths.writableLocation(QStandardPaths.GenericDataLocation) or os.path.expanduser('~')
    return os.path.join(d, 'JackStrip')        # independent of the display name

def library_candidates():
    """Where the template library may live, in priority order (V9.8: next to the program first).
    Before V9.8 the file was read from the *current folder*, so opening a project by double-click or from a
    shortcut with another 'Start in' folder showed no custom templates. The old location is still read."""
    out = []
    for d in (app_dir(), _user_data_dir(), os.getcwd()):
        p = os.path.join(d, ENCRYPTED_DB_FILE)
        if p not in out: out.append(p)
    return out

LIBRARY_PATH_USED = None   # where the library was found / last saved (shown in the status bar tooltip)

def load_library():
    global LIBRARY_PATH_USED
    lib = DEFAULT_TEMPLATES.copy()
    for path in library_candidates():
        if not os.path.exists(path): continue
        try:
            with open(path, 'r', encoding='utf-8') as f:
                sv = decrypt_data(f.read())
        except Exception:
            continue
        if sv is None: continue
        # factory templates always come from the code (keeps their confidence/source); file adds custom ones
        lib.update({k: v for k, v in sv.items() if k not in DEFAULT_TEMPLATES})
        LIBRARY_PATH_USED = path
        break
    return lib

def save_library(lib):
    """Store only user templates. Writes next to the program (falls back to the user's AppData folder if that
    folder is read-only) and keeps the previous file as .bak. Returns the path written."""
    global LIBRARY_PATH_USED
    custom = {k: v for k, v in lib.items() if k not in PUBLIC_NAMES}   # never drops a private panel from the user's file
    data = encrypt_data(custom)
    errors = []
    for d in (app_dir(), _user_data_dir()):
        path = os.path.join(d, ENCRYPTED_DB_FILE)
        try:
            os.makedirs(d, exist_ok=True)
            tmp = path + '.tmp'
            with open(tmp, 'w', encoding='utf-8') as f: f.write(data)
            if os.path.exists(path):
                try:
                    if os.path.exists(path + '.bak'): os.remove(path + '.bak')
                    os.replace(path, path + '.bak')
                except OSError: pass
            os.replace(tmp, path)
            LIBRARY_PATH_USED = path
            return path
        except OSError as e:
            errors.append(f'{path}: {e}')
    QMessageBox.critical(None, T('Template library not saved'),
                         T('The template library could not be written:\n\n') + '\n'.join(errors))
    return None

# ─────────────────────────────────────────────────────────────
# 🛡️ Phase-1 helpers: safe data handling & span normalisation
# ─────────────────────────────────────────────────────────────
MAX_PORTS = 96
MAX_BAYS = 20

def write_json(path, data):
    """Write next to the target first, then replace it: a power cut never leaves half a project file."""
    tmp = f'{path}.tmp'
    try:
        with open(tmp, 'w', encoding='utf-8') as f: json.dump(data, f, ensure_ascii=False, indent=4); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try: os.remove(tmp)
        except OSError: pass
        raise

def fit_list(lst, default, n=MAX_PORTS):
    """Pad / trim a loaded list to exactly n items (old or hand-edited files may be short)."""
    lst = list(lst) if isinstance(lst, (list, tuple)) else []
    lst = lst[:n]
    return lst + [default] * (n - len(lst))

def _pd():
    """pandas is imported on first Excel use only — keeps app start-up fast."""
    import pandas
    return pandas

def _is_blank(v):
    if v is None: return True
    if isinstance(v, float) and v != v: return True                       # NaN
    return type(v).__name__ in ('NAType', 'NaTType')                       # pandas NA / NaT (no pandas import needed)

def safe_int(v, default):
    if _is_blank(v): return default
    try: return int(float(v))
    except (TypeError, ValueError): return default

def safe_float(v, default):
    if _is_blank(v): return default
    try: return float(v)
    except (TypeError, ValueError): return default

def clean_jack_x(v, ports, total):
    """Validated jack centres (mm from the strip's left end) or None. Accepts a list or "1.2; 3.4; …" text (Excel)."""
    if isinstance(v, str): v = [p for p in v.replace(',', '.').split(';') if p.strip()]
    if not isinstance(v, (list, tuple)) or not v or len(v) != ports: return None
    try: x = [float(p) for p in v]
    except (TypeError, ValueError): return None
    if not all(math.isfinite(p) for p in x) or not (0 <= x[0] and x[-1] <= total): return None
    return x if all(b - a > 0.5 for a, b in zip(x, x[1:])) else None

def safe_str(v, default=''):
    if _is_blank(v): return default
    return str(v)

def safe_bool(v, default):
    if _is_blank(v): return default
    if isinstance(v, str): return v.strip().lower() in ('true', '1', 'yes', 'y')
    try: return bool(v)
    except Exception: return default

def normalize_spans(arr, n, mid=None):
    """Structural repair of a span list (replaces the old sum-based self-heal in paintEvent).
    - every head >= 1, covered cells = 0
    - no span runs past the last port
    - if mid is given (panel has a centre gap), no span crosses the centre"""
    i = 0
    while i < n:
        s = arr[i] if isinstance(arr[i], int) else safe_int(arr[i], 1)
        if s < 1: s = 1
        if i + s > n: s = n - i
        if mid is not None and i < mid < i + s: s = mid - i
        arr[i] = s
        for j in range(1, s): arr[i + j] = 0
        i += s
    return arr

def fit_pixel_size(font, text, rect, max_px, min_px, device):
    """Largest pixel size <= max_px whose text fits rect in BOTH width and height.
    Returns (pixel_size, overflow_flag). One measurement instead of a 90-step loop."""
    max_px = max(1, int(max_px)); min_px = max(1, int(min_px))
    font.setPixelSize(max_px)
    fm = QFontMetricsF(font, device)
    adv = max(fm.horizontalAdvance(text), 1.0)
    k = min(rect.width() * 0.95 / adv, rect.height() * 0.98 / max(fm.height(), 1.0), 1.0)
    px = int(max_px * k)
    if px >= min_px: return px, False
    return min_px, bool(text.strip())

class ParameterSketchWidget(QWidget):
    def __init__(self, center_gap=0.0, parent=None):
        super().__init__(parent)
        self.setFixedHeight(130); self.center_gap = center_gap

    def set_center_gap(self, gap):
        self.center_gap = gap; self.update()

    def paintEvent(self, event):
        painter = QPainter(self); painter.setRenderHint(QPainter.Antialiasing)
        painter.setLayoutDirection(Qt.LeftToRight); painter.fillRect(self.rect(), QColor(C('#0F1319')))
        painter.setPen(QPen(QColor(C('#2B3443')), 1, Qt.DashLine))
        painter.drawRect(self.rect().adjusted(2, 2, -2, -2))

        w = self.width()
        painter.setPen(QPen(QColor('#3B82F6'), 1.5)); painter.setBrush(QColor(C('#1F2532')))
        if self.center_gap > 0:
            hw = (w - 90) / 2
            painter.drawRect(QRectF(35, 25, hw, 45)); painter.drawRect(QRectF(35 + hw + 20, 25, hw, 45))
        else:
            painter.drawRect(QRectF(35, 25, w - 70, 45))

        painter.setFont(QFont(UI_FONT, 8)); painter.setPen(QPen(QColor(C('#F59E0B')), 1))
        painter.drawText(20, 92, T("◄ Side Margin")); painter.setPen(QPen(QColor('#60A5FA'), 1))
        painter.drawText(int(w / 2 - 45), 92, T("◄-- Pitch --►"))

MARGIN_TIP = ('Side margin = strip end → edge of the first jack cell (cell width = pitch).\n'
              'Negative when the end jacks sit closer to the strip ends than half a pitch (e.g. D-sub, XLR panels):\n'
              'then make the label width narrower so the end labels stay on the strip.')

def link_margins(left, right):
    """Right margin follows the left one until the user gives it its own value."""
    state = {'left': left.value()}
    def follow(v):
        if abs(right.value() - state['left']) < 0.0049: right.setValue(v)
        state['left'] = v
    left.valueChanged.connect(follow)

def edge_overhang(spacing, label_width, side_margin):
    """mm by which the first/last label would stick out past the strip end (0 = fits)."""
    return max(0.0, -(side_margin + (spacing - label_width) / 2))

def scroll_body(dialog):
    """Layout inside a scroll area, so the buttons below it stay visible on small or strongly scaled screens."""
    outer = QVBoxLayout(dialog); outer.setContentsMargins(0, 0, 0, 0); outer.setSpacing(0)
    area = QScrollArea(); area.setWidgetResizable(True); area.setFrameShape(QFrame.NoFrame)
    area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    area.setStyleSheet('QScrollArea { border: none; background: transparent; } QWidget#ScrollBody { background: transparent; }')
    body = QWidget(); body.setObjectName('ScrollBody'); area.setWidget(body); outer.addWidget(area, 1)
    dialog._body = body
    return outer, QVBoxLayout(body)

def fit_to_screen(dialog, width):
    """Full height if the screen has room for it, otherwise the height that is available (the body scrolls)."""
    scr = dialog.screen() or QApplication.primaryScreen()
    room = scr.availableGeometry().height() - 60 if scr else 700           # 60: title bar and a little air
    full = dialog._body.sizeHint().height() + 70                           # 70: button row
    width = max(width, dialog._body.sizeHint().width() + 16)                # 16: scroll bar
    dialog.setMinimumSize(width, min(300, room)); dialog.resize(width, min(full, room))

class AddTemplateDialog(QDialog):
    def __init__(self, parent=None, library=None):
        super().__init__(parent)
        self.library = library if library is not None else {}
        self.setWindowTitle(T('Add New Custom Panel'))
        outer, layout = scroll_body(self)
        self.sketch_widget = ParameterSketchWidget(0.0)
        layout.addWidget(self.sketch_widget)

        form = QFormLayout()
        self.name_edit = QLineEdit()
        self.ports_spin = QSpinBox(); self.ports_spin.setRange(1, MAX_PORTS); self.ports_spin.setValue(48)
        self.rows_spin = QSpinBox(); self.rows_spin.setRange(1, len(ROWS)); self.rows_spin.setValue(2)
        self.cat_combo = QComboBox()
        for k in CATEGORIES: self.cat_combo.addItem(T(k), k)
        self.cat_combo.setCurrentIndex(self.cat_combo.findData('Audio'))
        
        self.ts_spin = QDoubleSpinBox(); self.ts_spin.setRange(10.0, 500.0); self.ts_spin.setValue(408.0)
        self.w_spin = QDoubleSpinBox(); self.w_spin.setRange(2.0, 200.0); self.w_spin.setValue(8.46)
        self.h_spin = QDoubleSpinBox(); self.h_spin.setRange(2.0, 40.0); self.h_spin.setValue(8.0)
        self.g_spin = QDoubleSpinBox(); self.g_spin.setRange(0.0, 100.0); self.g_spin.setValue(15.0)
        self.m_spin = QDoubleSpinBox(); self.m_spin.setRange(-100.0, 200.0); self.m_spin.setValue(10.0)
        self.m_spin.setToolTip(T(MARGIN_TIP))
        self.r_spin = QDoubleSpinBox(); self.r_spin.setRange(-100.0, 200.0); self.r_spin.setValue(10.0)
        self.r_spin.setToolTip(T(MARGIN_TIP)); link_margins(self.m_spin, self.r_spin)

        self.g_spin.valueChanged.connect(lambda val: self.sketch_widget.set_center_gap(val))
        self.sketch_widget.set_center_gap(self.g_spin.value())

        form.addRow(T('Model Name:'), self.name_edit); form.addRow(T('Ports:'), self.ports_spin)
        form.addRow(T('Rows:'), self.rows_spin); form.addRow(T('Category:'), self.cat_combo)
        form.addRow(T('Total Span (pitch × ports):'), self.ts_spin); form.addRow(T('Label Width:'), self.w_spin)
        form.addRow(T('Label Height:'), self.h_spin); form.addRow(T('Center Gap:'), self.g_spin)
        form.addRow(T('Left Margin (before J01):'), self.m_spin); form.addRow(T('Right Margin:'), self.r_spin)
        self.conf_combo = QComboBox()
        for lvl in ('measured', 'manufacturer', 'estimated'):
            self.conf_combo.addItem(conf_label(lvl), lvl)
        self.src_edit = QLineEdit(); self.src_edit.setPlaceholderText(T('e.g. "Caliper on unit #2, 18-12-2026" or datasheet URL'))
        form.addRow(T('Data confidence:'), self.conf_combo); form.addRow(T('Source / notes:'), self.src_edit)
        layout.addLayout(form)
        for sp in (self.ts_spin, self.w_spin, self.h_spin, self.g_spin, self.m_spin, self.r_spin): sp.setDecimals(3)
        for sp in (self.ts_spin, self.w_spin, self.h_spin, self.g_spin, self.m_spin, self.r_spin): sp.setSuffix(' mm')
        layout.setContentsMargins(16, 16, 16, 16); layout.setSpacing(12); form.setSpacing(10)

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.button(QDialogButtonBox.Ok).setObjectName('Primary')
        btns.accepted.connect(self._check); btns.rejected.connect(self.reject)
        foot = QHBoxLayout(); foot.setContentsMargins(16, 8, 16, 14); foot.addWidget(btns); outer.addLayout(foot)
        fit_to_screen(self, 520)

    def _refuse(self, title, text, field):
        QMessageBox.warning(self, title, text); field.setFocus()

    def _check(self):
        name = self.name_edit.text().strip()
        if not name:
            return self._refuse(T('Model name missing'), T('Type a name for the panel. Nothing has been saved yet.'), self.name_edit)
        if name in DEFAULT_TEMPLATES:
            return self._refuse(T('Name already used'), T('"{0}" is a built-in panel and cannot be replaced.\nChoose another name, for example "{1} (mine)".', name, name),
                                self.name_edit)
        p, w = self.ts_spin.value() / self.ports_spin.value(), self.w_spin.value()
        if w > p + 0.005:
            return self._refuse(T('Labels overlap'), T('The pitch is {0:.3f} mm (total span / ports). Make the label width at most {1:.2f} mm.', p, p), self.w_spin)
        over = edge_overhang(p, w, min(self.m_spin.value(), self.r_spin.value()))
        if over > 0.005:
            return self._refuse(T('End labels off the strip'), T('The end labels stick out {0:.2f} mm past the strip ends.\nMake the label width smaller or the margins larger.', over), self.w_spin)
        if self.conf_combo.currentData() in TRUSTED_LEVELS and not self.src_edit.text().strip():
            QMessageBox.warning(self, T('Source required'),
                                T('Measured or manufacturer data needs a source (who/how measured, or the datasheet).'))
            return
        if name in self.library and QMessageBox.question(self, T('Replace panel?'), T('Your library already has "{0}". Replace its dimensions?', name),
                                                         QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
            return
        self.accept()

    def get_template_data(self):
        p = self.ports_spin.value(); t = self.ts_spin.value()
        return self.name_edit.text().strip(), {
            'ports': p, 'rows': self.rows_spin.value(), 'category': self.cat_combo.currentData(),
            'label_width': self.w_spin.value(), 'label_height': self.h_spin.value(),
            'spacing': t/p if p>0 else 8.5, 'total_length': round(t + self.g_spin.value() + self.m_spin.value() + self.r_spin.value(), 3),
            'center_gap': self.g_spin.value(), 'side_margin': self.m_spin.value(), 'right_margin': self.r_spin.value(),
            'confidence': self.conf_combo.currentData(), 'source': self.src_edit.text().strip(),
            'recorded': datetime.date.today().isoformat()
        }

class FineTuneDialog(QDialog):
    def __init__(self, w_val, h_val, p_val, g_val, m_val, parent=None, confidence='estimated', source='', can_save_library=False,
                 right_margin=None, jack_x=None, total=0.0):
        super().__init__(parent)
        self.jack_x, self.total = jack_x, total
        r_val = m_val if right_margin is None else right_margin
        self.setWindowTitle(T('Fine-Tune Physical Dimensions'))
        outer, layout = scroll_body(self)
        self.sketch_widget = ParameterSketchWidget(g_val)
        layout.addWidget(self.sketch_widget)

        form = QFormLayout()
        self.w_spin = QDoubleSpinBox(); self.w_spin.setRange(2.0, 200.0); self.w_spin.setValue(w_val)
        self.h_spin = QDoubleSpinBox(); self.h_spin.setRange(2.0, 40.0); self.h_spin.setValue(h_val)
        self.p_spin = QDoubleSpinBox(); self.p_spin.setRange(2.0, 200.0); self.p_spin.setValue(p_val)
        self.g_spin = QDoubleSpinBox(); self.g_spin.setRange(0.0, 100.0); self.g_spin.setValue(g_val)
        self.m_spin = QDoubleSpinBox(); self.m_spin.setRange(-100.0, 200.0); self.m_spin.setValue(m_val)
        self.m_spin.setToolTip(T(MARGIN_TIP))
        self.r_spin = QDoubleSpinBox(); self.r_spin.setRange(-100.0, 200.0); self.r_spin.setValue(r_val)
        self.r_spin.setToolTip(T(MARGIN_TIP)); link_margins(self.m_spin, self.r_spin)
        if jack_x:                                     # positions come from the manufacturer's list, not from a pitch
            for s in (self.p_spin, self.g_spin, self.m_spin, self.r_spin):
                s.setEnabled(False); s.setToolTip(T('This panel has its own position for every jack (irregular spacing),\nso pitch, gap and margins are fixed. Label width and height can be changed.'))
        self.g_spin.valueChanged.connect(lambda val: self.sketch_widget.set_center_gap(val))

        form.addRow(T('Label Width:'), self.w_spin); form.addRow(T('Label Height:'), self.h_spin)
        form.addRow(T('Jack Pitch:'), self.p_spin); form.addRow(T('Center Gap:'), self.g_spin)
        form.addRow(T('Left Margin (before J01):'), self.m_spin); form.addRow(T('Right Margin:'), self.r_spin)
        self.conf_combo = QComboBox()
        for lvl in ('measured', 'estimated'):
            self.conf_combo.addItem(conf_label(lvl), lvl)
        self.orig_conf = confidence
        self.conf_combo.setCurrentIndex(0 if confidence in TRUSTED_LEVELS else 1)
        self.src_edit = QLineEdit(source); self.src_edit.setCursorPosition(0); self.src_edit.setToolTip(source); self.src_edit.setPlaceholderText(T('Who measured, how, when'))
        self.chk_lib = QCheckBox(T('Also update this custom template in the library')); self.chk_lib.setEnabled(can_save_library)
        if not can_save_library: self.chk_lib.setToolTip(T('Factory templates are protected; changes apply to this bay only.'))
        form.addRow(T('Data confidence:'), self.conf_combo); form.addRow(T('Source / notes:'), self.src_edit); form.addRow('', self.chk_lib)
        self._orig = (w_val, h_val, p_val, g_val, m_val, r_val)
        self._spins = (self.w_spin, self.h_spin, self.p_spin, self.g_spin, self.m_spin, self.r_spin)
        for sp, v in zip(self._spins, self._orig): sp.setDecimals(3); sp.setValue(v)
        self._shown = tuple(sp.value() for sp in self._spins)        # what the fields show before any edit
        layout.addLayout(form)
        for sp in (self.w_spin, self.h_spin, self.p_spin, self.g_spin, self.m_spin, self.r_spin): sp.setSuffix(' mm')
        layout.setContentsMargins(16, 16, 16, 16); layout.setSpacing(12); form.setSpacing(10)

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.button(QDialogButtonBox.Ok).setObjectName('Primary')
        btns.accepted.connect(self.accept); btns.rejected.connect(self.reject)
        foot = QHBoxLayout(); foot.setContentsMargins(16, 8, 16, 14); foot.addWidget(btns); outer.addLayout(foot)
        fit_to_screen(self, 480)

    def _exact(self, i):
        """Field i, or the stored value with all its decimals if the field was not edited."""
        v = self._spins[i].value()
        return self._orig[i] if v == self._shown[i] else v

    def get_values(self): return tuple(self._exact(i) for i in range(5))
    def right_value(self): return self._exact(5)

    def accept(self):
        w, h, p, g, m = self.get_values()
        if self.jack_x:
            lim = min(b - a for a, b in zip(self.jack_x, self.jack_x[1:]))
            if w > lim + 0.005:
                QMessageBox.warning(self, T('Labels overlap'), T('The closest jacks are {0:.2f} mm apart. Make the label width at most {1:.2f} mm.', lim, lim))
                return
            return super().accept()
        m = min(m, self.right_value())
        over = edge_overhang(p, w, m)
        if over > 0.005:
            QMessageBox.warning(self, T('End labels off the strip'),
                T('With side margin {0:g} mm the first and last labels stick out {1:.2f} mm past the strip ends.\nMake the label width at most {2:.2f} mm, or increase the side margin.', m, over, max(2.0, p + 2 * m)))
            return
        super().accept()

    def changed(self):
        if self.jack_x:                                # only width and height can be edited; the other fields are rounded displays
            return self.get_values()[:2] != self._orig[:2]
        return (*self.get_values(), self.right_value()) != self._orig

    def result_confidence(self):
        """Level after editing: user-confirmed measurement, untouched original, or 'modified'."""
        chosen = self.conf_combo.currentData()
        if chosen == 'measured' and self.src_edit.text().strip() and (self.changed() or self.orig_conf != 'manufacturer'):
            return 'measured', self.src_edit.text().strip()
        if not self.changed():
            return self.orig_conf, self.src_edit.text().strip()
        return 'modified', ''

ROWS = 'ABC'                                  # strips per panel: A (top) … C; JackStrip supports up to 3
ROW_COLORS = {'A': '#1F497D', 'B': '#2E75B6', 'C': '#548235'}
SEL_KEYS = tuple(f'{r}{l}' for r in 'abc' for l in '12')     # a1 a2 b1 b2 c1 c2

# 📋 Wiring schedule, kept per jack: (attribute, project key, column title)
WIRING = (('sig', 'ws', 'Signal'), ('cab', 'wc', 'Cable no.'), ('dev', 'wd', 'Device / connector'), ('note', 'wn', 'Notes'))
PANEL_H = {1: 120, 2: 180, 3: 250}            # drawing height of the front view, by number of strips

class PatchPanelCanvas(QWidget):
    selectionChanged = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        t = DEFAULT_TEMPLATES[START_MODEL]
        self.ports_count, self.rows_count = t['ports'], t.get('rows', 2)
        self.category, self.panel_model, self.bay_id = t.get('category', 'Audio'), START_MODEL, 'PB-01'
        self.label_width, self.label_height, self.spacing = t['label_width'], t['label_height'], t['spacing']
        self.total_length, self.center_gap, self.side_margin = t['total_length'], t.get('center_gap', 0.0), t.get('side_margin', 5.0)
        self.right_margin = t.get('right_margin', self.side_margin)       # differs from side_margin (= left) when the jacks are not centred on the strip
        self.jack_x = None             # irregular panels: every jack centre in mm from the strip's left end

        for R in ROWS:                                  # per-port lists for every strip (96 = MAX_PORTS)
            setattr(self, f'{R}_mod', [2]*96); setattr(self, f'{R}_col', [ROW_COLORS[R]]*96)
            setattr(self, f'{R}_l1_txt', [f'VTR-{i:02d}' for i in range(1, 97)])
            setattr(self, f'{R}_l2_txt', ['L' if i % 2 != 0 else 'R' for i in range(1, 97)])
            for L in ('1', '2'):
                setattr(self, f'{R}_l{L}_sp', [1]*96); setattr(self, f'{R}_l{L}_fn', ['Segoe UI']*96)
                setattr(self, f'{R}_l{L}_sz', [0]*96); setattr(self, f'{R}_l{L}_bd', [L == '1']*96)
                setattr(self, f'{R}_l{L}_it', [False]*96)
            for k, _, _ in WIRING: setattr(self, f'{R}_w_{k}', ['']*96)       # wiring schedule, never printed on the strips

        self.setLayoutDirection(Qt.LeftToRight)                   # a panel is never mirrored: J01 is always on the left
        self.zoom = 1.0; self.setMouseTracking(True)
        self.hit = {k: {} for k in SEL_KEYS}; self.sel = {k: set() for k in SEL_KEYS}
        for k in SEL_KEYS:                              # named aliases (same objects) used across the app
            setattr(self, f'hit_{k}', self.hit[k]); setattr(self, f'sel_{k}', self.sel[k])

        self._font_cache = {}
        self.confidence, self.conf_source = 'estimated', ''
        self._anchor = None         # last label clicked without Shift
        self._hover = None          # ('a1'|'a2'|'b1'|'b2', index) under the mouse

    def calc_font(self, text, rect, painter, f_fam, f_sz, bld, itl):
        ck = (text, int(rect.width()), int(rect.height()), f_fam, f_sz, bld, itl)
        if len(self._font_cache) > 4000: self._font_cache.clear()   # 🛡️ was unbounded (grew on every keystroke)
        if ck in self._font_cache:
            o_sz, over = self._font_cache[ck]
            f = QFont(f_fam); f.setBold(bld); f.setItalic(itl); f.setPointSize(o_sz)
            return f, over

        f = QFont(f_fam); f.setBold(bld); f.setItalic(itl); over = False
        if f_sz > 0:
            f.setPointSize(f_sz); fm = QFontMetrics(f, painter.device())
            over = (fm.horizontalAdvance(text) > rect.width()*0.98 or fm.height() > rect.height()*0.98)
            o_sz = f_sz
        else:
            o_sz = 4
            for sz in range(14, 3, -1):
                f.setPointSize(sz); fm = QFontMetrics(f, painter.device())
                if fm.horizontalAdvance(text) <= rect.width()*0.95 and fm.height() <= rect.height()*0.95: 
                    o_sz = sz; break
            f.setPointSize(o_sz)
        self._font_cache[ck] = (o_sz, over)
        return f, over

    def strip_mm(self):
        """Full strip length."""
        if self.jack_x: return self.total_length
        return self.ports_count * self.spacing + self.center_gap + self.side_margin + self.right_margin

    def jack_mm(self, idx):
        """Centre of jack idx, mm from the strip's left end."""
        return self.jack_x[idx] if self.jack_x else self.get_x_mm(idx) + self.spacing / 2

    def label_edges(self, first, last=None):
        """(left, right) mm of the label covering jacks first…last. Irregular panels: end labels stop at the strip end."""
        lo = self.jack_mm(first) - self.label_width / 2
        hi = self.jack_mm(first if last is None else last) + self.label_width / 2
        return (max(0.0, lo), min(self.total_length, hi)) if self.jack_x else (lo, hi)

    def part_mm(self, ps, pe):
        """(offset, width) mm of the printed part with jacks ps…pe-1; offset is subtracted from full-strip positions."""
        n = self.ports_count
        if ps == 0 and pe == n: return 0.0, self.strip_mm()
        if self.jack_x:                                # cut halfway between the two middle jacks: halves join exactly
            cut = lambda i: (self.jack_x[i - 1] + self.jack_x[i]) / 2
            a = cut(ps) if ps > 0 else 0.0; b = cut(pe) if pe < n else self.total_length
            return a, b - a
        # each half is a strip of its own with both margins; the centre gap only exists inside a full-width strip
        return self.get_x_mm(ps) - self.side_margin, (pe - ps) * self.spacing + self.side_margin + self.right_margin

    def get_x_mm(self, idx):
        return self.side_margin + (idx * self.spacing) + (self.center_gap if self.center_gap > 0 and idx >= self.ports_count // 2 else 0)

    def center_index(self):
        """Index where the centre gap starts, or None if the panel has no gap."""
        return self.ports_count // 2 if self.center_gap > 0 else None

    def normalize(self):
        """🛡️ Repair all span lists structurally. Called after every edit/load — never inside paintEvent."""
        n = max(0, min(int(self.ports_count), MAX_PORTS)); self.ports_count = n
        mid = self.center_index()
        for R in ROWS:
            for L in ('1', '2'):
                normalize_spans(getattr(self, f'{R}_l{L}_sp'), n, mid)
        self._font_cache.clear()

    def clear_selection(self):
        for v in self.sel.values(): v.clear()

    def _row(self, r):
        R = ROWS[r]
        g = lambda k: getattr(self, f'{R}_{k}')
        return (g('mod'), g('col'),
                (g('l1_txt'), g('l1_sp'), g('l1_fn'), g('l1_sz'), g('l1_bd'), g('l1_it')),
                (g('l2_txt'), g('l2_sp'), g('l2_fn'), g('l2_sz'), g('l2_bd'), g('l2_it')))

    def _draw_jack(self, p, x, y, pitch_px=20.0):
        if self.category == 'Audio':          # TT / Bantam: tip-ring pair
            for dy in (-2.5, 3.5):
                g = QRadialGradient(QPointF(x - 0.8, y + dy - 0.8), 3.4)
                g.setColorAt(0, QColor('#5B6472')); g.setColorAt(1, QColor('#14171C'))
                p.setPen(QPen(QColor('#0A0C0F'), 0.8)); p.setBrush(g); p.drawEllipse(QPointF(x, y + dy), 2.9, 2.9)
        else:                                  # BNC / video: metal ring + pin, sized to the pitch
            rad = max(4.0, min(pitch_px * 0.22, 7.5))
            g = QRadialGradient(QPointF(x - rad * 0.3, y - rad * 0.3), rad * 1.2)
            g.setColorAt(0, QColor('#C9D0D8')); g.setColorAt(0.6, QColor('#7A838E')); g.setColorAt(1, QColor('#3A4049'))
            p.setPen(QPen(QColor('#0A0C0F'), 0.8)); p.setBrush(g); p.drawEllipse(QPointF(x, y), rad, rad)
            p.setBrush(QColor('#0B0D10')); p.setPen(Qt.NoPen); p.drawEllipse(QPointF(x, y), rad * 0.48, rad * 0.48)
            p.setBrush(QColor('#D4AF37')); p.drawEllipse(QPointF(x, y), rad * 0.17, rad * 0.17)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing); painter.setRenderHint(QPainter.TextAntialiasing)
        painter.scale(self.zoom, self.zoom)                       # everything below, hit boxes included, is in unzoomed units
        w, h = self.width() / self.zoom, self.height() / self.zoom

        # background: soft gradient + dot grid (CAD feel)
        bg = QLinearGradient(0, 0, 0, h); bg.setColorAt(0, QColor(C('#141820'))); bg.setColorAt(1, QColor(C('#0D1015')))
        painter.fillRect(QRectF(0, 0, w, h), bg)
        painter.setPen(QPen(QColor(0, 0, 0, 26) if THEME == 'light' else QColor(255, 255, 255, 14), 1.2))
        for gx in range(14, int(w), 22):
            for gy in range(14, int(h), 22): painter.drawPoint(gx, gy)

        panel_h = PANEL_H[min(max(self.rows_count, 1), 3)]
        scale = (w - 80) / 482.6; p_x = 40
        p_y = self.panel_top()
        s_w_mm = self.strip_mm()
        s_x = p_x + (((482.6 - s_w_mm) / 2) * scale)

        for d in self.hit.values(): d.clear()
        panel = QRectF(p_x, p_y, 482.6 * scale, panel_h)

        # caption above the panel
        cap = QFont(UI_FONT); cap.setPixelSize(10); cap.setBold(True); cap.setLetterSpacing(QFont.AbsoluteSpacing, 0 if LANG == 'ar' else 1.2)      # spacing would break joined letters
        painter.setFont(cap); painter.setPen(QColor(C('#5D6A82')))
        painter.drawText(QRectF(p_x, p_y - 26, panel.width(), 16), Qt.AlignLeft | Qt.AlignVCenter, T('FRONT VIEW  ·  {0}', self.bay_id))
        painter.drawText(QRectF(p_x, p_y - 26, panel.width(), 16), Qt.AlignRight | Qt.AlignVCenter,
                         f'{T(self.category).upper()}  ·  \u2066{self.rows_count}×{self.ports_count}\u2069')

        # soft drop shadow
        painter.setPen(Qt.NoPen)
        for k in range(10, 0, -2):
            painter.setBrush(QColor(0, 0, 0, 14)); painter.drawRoundedRect(panel.adjusted(-k, -k + 6, k, k + 6), 8 + k, 8 + k)

        # anodised face plate
        face = QLinearGradient(0, p_y, 0, p_y + panel_h)
        face.setColorAt(0, QColor('#343B46')); face.setColorAt(0.08, QColor('#2A3039')); face.setColorAt(1, QColor('#1B1F26'))
        painter.setBrush(face); painter.setPen(QPen(QColor('#454D5A'), 1)); painter.drawRoundedRect(panel, 6, 6)
        painter.setPen(QPen(QColor(255, 255, 255, 30), 1))
        painter.drawLine(QPointF(panel.left() + 6, panel.top() + 1.5), QPointF(panel.right() - 6, panel.top() + 1.5))

        # rack ears with slotted screw holes (19" = 482.6 mm, ~16 mm per ear)
        ear = 16.3 * scale
        for ex in (panel.left(), panel.right() - ear):
            painter.setPen(QPen(QColor(0, 0, 0, 110), 1))
            sep_x = ex + ear if ex == panel.left() else ex
            painter.drawLine(QPointF(sep_x, panel.top() + 4), QPointF(sep_x, panel.bottom() - 4))
            for hy in (p_y + panel_h * 0.2, p_y + panel_h * 0.8):
                slot = QRectF(ex + ear / 2 - 6, hy - 3.5, 12, 7)
                painter.setPen(QPen(QColor('#525B69'), 1)); painter.setBrush(QColor('#07090C'))
                painter.drawRoundedRect(slot, 3.5, 3.5)

        # model engraving
        eng = QFont(UI_FONT); eng.setPixelSize(10); eng.setBold(True)
        painter.setFont(eng); painter.setPen(QColor('#8E99AD'))
        painter.drawText(QRectF(panel.left() + ear + 8, p_y + 3, panel.width() - 2 * ear - 16, 14),
                         Qt.AlignLeft | Qt.AlignVCenter, self.panel_model)

        # centre gap marker
        if self.center_gap > 0:
            mid = self.ports_count // 2
            gx = s_x + (self.jack_mm(mid - 1) + self.jack_mm(mid)) / 2 * scale
            painter.setPen(QPen(QColor(34, 211, 238, 80), 1, Qt.DashLine))
            painter.drawLine(QPointF(gx, p_y + 16), QPointF(gx, panel.bottom() - 6))

        hov = self._hover
        for r in range(self.rows_count):
            b_y = p_y + 20 + (r * 70)
            # recessed label holder strip
            painter.setPen(QPen(QColor('#07090C'), 1)); painter.setBrush(QColor('#0E1115'))
            painter.drawRoundedRect(QRectF(s_x, b_y - 1, s_w_mm * scale, 26), 3, 3)

            mod, col, L1, L2 = self._row(r)
            key = 'abc'[r]
            h1, h2 = self.hit[key + '1'], self.hit[key + '2']
            s1, s2 = self.sel[key + '1'], self.sel[key + '2']

            for i in range(self.ports_count):
                j_x, j_y = s_x + self.jack_mm(i) * scale, (b_y + 39 if r == 0 or self.rows_count == 3 else b_y - 15)
                self._draw_jack(painter, j_x, j_y, self.spacing * scale)

            for i in range(self.ports_count):
                is2 = (mod[i] == 2)
                for line, (txt, sp, fn, sz, bd, it), hits, sel in ((1, L1, h1, s1), (2, L2, h2, s2)):
                    if line == 2 and not is2: continue
                    if sp[i] <= 0: continue
                    e0, e1 = self.label_edges(i, i + sp[i] - 1)
                    sl, ew = s_x + e0 * scale, (e1 - e0) * scale
                    if line == 1:
                        rr = QRectF(sl, b_y + 2, ew, 11.5 if is2 else 20)
                        tr = QRectF(sl, b_y + 5, ew, 8.5 if is2 else 17)
                    else:
                        rr = QRectF(sl, b_y + 13.5, ew, 8.5); tr = rr
                    hits[i] = rr

                    painter.setPen(QPen(QColor('#9AA3AF'), 0.6)); painter.setBrush(QColor('#FBFBF8'))
                    painter.drawRect(rr)
                    if line == 1:
                        hc = QColor(col[i])
                        if hc.name().upper() not in ('#FFFFFF', '#000000'):
                            painter.fillRect(QRectF(sl, b_y + 2, ew, 3), hc)

                    tag = (f'{key}{line}', i)
                    if hov == tag:
                        painter.fillRect(rr, QColor(34, 211, 238, 40))

                    dt = txt[i].replace('\n', ' ')
                    fnt, over = self.calc_font(dt, tr, painter, fn[i], sz[i], bd[i], it[i])
                    painter.setFont(fnt); painter.setPen(QColor('#0B0D10'))
                    painter.drawText(tr, Qt.AlignCenter, dt)

                    painter.setBrush(Qt.NoBrush)
                    if i in sel:
                        painter.setPen(QPen(QColor(245, 158, 11, 90), 4)); painter.drawRect(rr.adjusted(-1, -1, 1, 1))
                        painter.setPen(QPen(QColor('#F59E0B'), 1.6)); painter.drawRect(rr)
                    elif hov == tag:
                        painter.setPen(QPen(QColor(ACCENT), 1.4)); painter.drawRect(rr)
                    if over:
                        painter.setPen(QPen(QColor('#EF4444'), 1.6, Qt.DashLine)); painter.drawRect(rr)

        # dimension read-out under the panel
        info = QFont(UI_FONT); info.setPixelSize(11); painter.setFont(info); painter.setPen(QColor(C('#6B7894')))
        if self.jack_x:
            gaps = sorted({round(b - a, 1) for a, b in zip(self.jack_x, self.jack_x[1:])})
            pitch = T('Jack distances {0} mm', ' / '.join(f'{v:g}' for v in gaps[:6]))
            ends = T('First jack {0:g} mm, last jack {1:.4g} mm from the strip ends', self.jack_x[0], s_w_mm - self.jack_x[-1])
        else:
            pitch = T('Pitch {0:.2f} mm', self.spacing)
            ends = (T('Side margin {0:g} mm', self.side_margin) if abs(self.side_margin - self.right_margin) < 0.005
                    else T('Left margin {0:g} mm   ·   Right margin {1:g} mm', self.side_margin, self.right_margin))
        txt = (T('Strip {0:.1f} mm', s_w_mm) + f'   ·   {pitch}   ·   ' + T('Label {0:g} × {1:g} mm', self.label_width, self.label_height)
               + ('   ·   ' + T('Centre gap {0:g} mm', self.center_gap) if self.center_gap > 0 and not self.jack_x else '')
               + f'   ·   {ends}')
        painter.drawText(QRectF(p_x, panel.bottom() + 12, panel.width(), 18), Qt.AlignLeft | Qt.AlignVCenter, txt)
        if s_w_mm > 450:
            painter.setPen(QColor(C('#F59E0B')))
            painter.drawText(QRectF(p_x, panel.bottom() + 12, panel.width(), 18), Qt.AlignRight | Qt.AlignVCenter,
                             T('⚠ strip wider than 450 mm rack opening'))
        painter.end()

    def panel_top(self):
        return max(44.0, (self.height() / self.zoom - PANEL_H[min(max(self.rows_count, 1), 3)]) / 2 - 8)

    def _hit_at(self, pt):
        pt = pt / self.zoom
        for key, d in self.hit.items():
            for i, r in d.items():
                if r.contains(pt): return (key, i)
        return None

    def mouseMoveEvent(self, event):
        pt = event.position() if hasattr(event, 'position') else event.pos()
        hit = self._hit_at(pt)
        if hit != self._hover:
            self._hover = hit
            self.setCursor(Qt.PointingHandCursor if hit else Qt.ArrowCursor)
            self.update()
            if hit:
                key, i = hit; R = key[0].upper(); L = key[1]
                t = getattr(self, f'{R}_l{L}_txt')[i]; sp = getattr(self, f'{R}_l{L}_sp')[i]
                rng = f'J{i+1:02d}' + (f'–J{i+sp:02d}' if sp > 1 else '')
                QToolTip.showText(event.globalPosition().toPoint(), T('Row {0} · Line {1} · {2}\n{3}', R, L, rng, t or T("(empty)")), self)
            else:
                QToolTip.hideText()

    def leaveEvent(self, event):
        if self._hover is not None:
            self._hover = None; self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            pt = event.position() if hasattr(event, 'position') else event.pos()
            pt = pt / self.zoom; found = {}
            for k, d in self.hit.items():
                for i, r in d.items():
                    if r.contains(pt): found[k] = i; break

            mod = event.modifiers(); ctrl, shift = bool(mod & Qt.ControlModifier), bool(mod & Qt.ShiftModifier)
            if not ctrl and not shift: self.clear_selection()
            for k, i in found.items():
                if shift and self._anchor and self._anchor[0] == k:             # Shift: every label from the last clicked one to here
                    a, b = sorted((self._anchor[1], i)); self.sel[k].update(j for j in self.hit[k] if a <= j <= b)
                elif ctrl and i in self.sel[k]: self.sel[k].discard(i)          # Ctrl on a selected label: take it out again
                else: self.sel[k].add(i)
                if not shift: self._anchor = (k, i)
            self.selectionChanged.emit(); self.update()

class ZoomArea(QScrollArea):
    """Holds the canvas: 100 % fits the width as before, up to 400 % for panels with many jacks."""
    zoomChanged = Signal(int)
    LEVELS = (100, 125, 150, 200, 250, 300, 400)

    def __init__(self, canvas):
        super().__init__(); self.canvas = canvas; self.setLayoutDirection(Qt.LeftToRight)
        self.setObjectName('ZoomArea'); self.setFrameShape(QFrame.NoFrame); self.setMinimumHeight(350)
        self.setStyleSheet('QScrollArea#ZoomArea { border: none; padding: 0; background: ' + C('#0D1015') + '; }'); self.setWidget(canvas); self.fit()

    def fit(self):
        c, v = self.canvas, self.viewport().size(); z = c.zoom
        need = 44 + PANEL_H[min(max(c.rows_count, 1), 3)] + 50               # caption above, dimension line below
        size = (int(v.width() * z), v.height() if z == 1 else max(v.height(), int(need * z)))
        if (c.width(), c.height()) != size: c.setFixedSize(*size)

    def resizeEvent(self, e):
        super().resizeEvent(e); self.fit()

    def set_zoom(self, percent, anchor=None):
        """anchor: viewport point that stays in place; default = the selected label, else the middle of the view."""
        c = self.canvas; old = c.zoom; new = min(max(percent, self.LEVELS[0]), self.LEVELS[-1]) / 100
        if new == old: return
        h, v = self.horizontalScrollBar(), self.verticalScrollBar(); mid = QPointF(self.viewport().rect().center())
        if anchor is None:
            hit = next((c.hit[k][i] for k, sel in c.sel.items() for i in sel if i in c.hit[k]), None)
            src, dst = (hit.center(), mid) if hit is not None else ((mid + QPointF(h.value(), v.value())) / old, mid)
        else: src, dst = (QPointF(anchor) + QPointF(h.value(), v.value())) / old, QPointF(anchor)
        top = c.panel_top(); c.zoom = new; self.fit(); QApplication.sendPostedEvents(self, 0)
        src.setY(src.y() + c.panel_top() - top)                              # the drawing is centred, so its top moves with the height
        h.setValue(round(src.x() * new - dst.x())); v.setValue(round(src.y() * new - dst.y()))
        c.update(); self.zoomChanged.emit(round(new * 100))

    def show_label(self, key, i):
        """Scroll a zoomed view so that this label is visible."""
        r = self.canvas.hit[key].get(i)
        if r is not None and self.canvas.zoom > 1:
            z = self.canvas.zoom; self.ensureVisible(round(r.center().x() * z), round(r.center().y() * z), round(r.width() * z), round(r.height() * z))

    def step(self, up, anchor=None):
        z = round(self.canvas.zoom * 100); n = [x for x in self.LEVELS if (x > z if up else x < z)]
        if n: self.set_zoom(n[0] if up else n[-1], anchor)

    def wheelEvent(self, e):
        if e.modifiers() & Qt.ControlModifier:
            if e.angleDelta().y(): self.step(e.angleDelta().y() > 0, self.viewport().mapFromGlobal(e.globalPosition().toPoint()))
            e.accept()
        else: super().wheelEvent(e)

class FindPanelDialog(QDialog):
    """🔎 Find a panel model by type (V, A, N …), product code ("48-4741") or words ("bantam 2x48", "V 2x32")."""
    def __init__(self, library, parent=None):
        super().__init__(parent)
        self.library = library; self.result_item = None; self.kind = ''
        self.setWindowTitle(T('Find panel')); self.resize(780, 520)
        v = QVBoxLayout(self); v.setContentsMargins(16, 16, 16, 16); v.setSpacing(10)
        self.edit = QLineEdit(); self.edit.setClearButtonEnabled(True)
        self.edit.setPlaceholderText(T('Product code (48-4741), words (bantam 2x48) or type and words (V 2x32, N rj45)'))
        self.edit.textChanged.connect(self.refresh); self.edit.installEventFilter(self); v.addWidget(self.edit)
        row = QHBoxLayout(); row.setSpacing(6); self.kinds = {}
        all_types = [panel_types(n, t) for n, t in library.items()]
        for k in ('', *PANEL_TYPES):
            n = sum(k in x for x in all_types)
            if k and not n: continue                                              # no Power panel yet: no button
            b = QPushButton(f'{k} · {T(PANEL_TYPES[k][0])}  {n}' if k else f"{T('All')}  {n}"); b.setCheckable(True); b.setAutoDefault(False)
            b.setStyleSheet(f"QPushButton {{ padding: 5px 8px; min-width: 0px; }} QPushButton:checked {{ background: {PANEL_TYPES[k][1] if k else '#475569'}; color: #FFFFFF; }}")
            b.clicked.connect(lambda _, k=k: self.set_kind(k)); row.addWidget(b); self.kinds[k] = b
        row.addStretch(1); v.addLayout(row)
        self.list = QListWidget(); self.list.setIconSize(QSize(38, 16)); self.list.itemDoubleClicked.connect(lambda _: self.accept()); v.addWidget(self.list, 1)
        self.info = QLabel(); self.info.setObjectName('CardHint'); self.info.setWordWrap(True); v.addWidget(self.info)
        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.b_ok = btns.button(QDialogButtonBox.Ok); self.b_ok.setText(T('Use this panel')); self.b_ok.setObjectName('Primary')
        btns.accepted.connect(self.accept); btns.rejected.connect(self.reject); v.addWidget(btns)
        self.list.currentRowChanged.connect(self.show_info)
        self.refresh(''); self.edit.setFocus()

    def set_kind(self, k):
        self.kind = k; text = split_type(self.edit.text())[1]                     # a button replaces a typed letter
        if text != self.edit.text(): self.edit.setText(text)
        else: self.refresh(text)
        self.edit.setFocus()

    def refresh(self, text):
        active = split_type(text)[0] or self.kind
        for k, b in self.kinds.items(): b.setChecked(k == active)
        self.found = find_panels(text, self.library, max(60, len(self.library)), self.kind)
        self.list.clear()
        for n, code, rows in self.found:
            lvl = template_confidence(self.library[n])
            it = QListWidgetItem((f'{code}   →   ' if code else '') + n + (T('   ·   rows: {0}', rows) if rows else ''))
            it.setIcon(type_icon(panel_types(n, self.library[n]), conf_color(lvl))); it.setToolTip(conf_label(lvl)); self.list.addItem(it)
        self.b_ok.setEnabled(bool(self.found))
        if self.found: self.list.setCurrentRow(0)
        elif active == 'P' and 'P' not in self.kinds:
            self.info.setText(T('There are no power panels yet. Measure yours and add it with ➕ Add panel, category Power.'))
        else: self.info.setText(T('No panel found. Try fewer words, or measure the panel and add it with ➕ Add panel.'))

    def show_info(self, i):
        if not 0 <= i < len(self.found): return
        n, code, rows = self.found[i]; t = self.library[n]
        twin = {m for m, c, _ in self.found if code and c == code} - {n}
        msg = conf_label(template_confidence(t)) + '  ·  ' + T('strip {0:g} × {1:g} mm', t.get('total_length', 0), t.get('label_height', 0))
        if rows and rows > len(ROWS): msg += '\n' + T('This product has {0} rows; a bay holds {1}. Use a second bay for the others.', rows, len(ROWS))
        if twin: msg += '\n' + T('The dealer lists more than one strip template for this product. Compare a test strip with the panel.')
        self.info.setText(msg)

    def eventFilter(self, obj, e):
        if obj is self.edit and e.type() == QEvent.KeyPress and e.key() in (Qt.Key_Up, Qt.Key_Down):      # arrows move in the list
            r = self.list.currentRow() + (1 if e.key() == Qt.Key_Down else -1)
            if 0 <= r < self.list.count(): self.list.setCurrentRow(r)
            return True
        return super().eventFilter(obj, e)

    def accept(self):
        i = self.list.currentRow()
        if 0 <= i < len(self.found): self.result_item = self.found[i]; super().accept()

def wiring_rows(canvases, data=None, directions=True):
    """One dict per jack. Row A = sources, row B = destinations when `directions` is set (two-strip panels only); merged labels are repeated."""
    out = []
    for b, c in enumerate(canvases):
        n = c.ports_count
        for r, R in enumerate(ROWS[:c.rows_count]):
            txt = {}
            for L in ('1', '2'):
                sp, t = getattr(c, f'{R}_l{L}_sp'), getattr(c, f'{R}_l{L}_txt'); v = []
                for i in range(n): v.append(' '.join(t[i].split()) if sp[i] > 0 or not v else v[-1])
                txt[L] = v
            mode, col = getattr(c, f'{R}_mod'), getattr(c, f'{R}_col')
            for i in range(n):
                jack = f'{c.bay_id}-{R}{i + 1:02d}'
                d = {'key': (b, R, i), 'Jack': jack, 'Bay': c.bay_id, 'Panel': c.panel_model, 'Row': R, 'Port': i + 1, 'Group': txt['1'][i],
                     'Label': txt['2'][i] if mode[i] == 2 else '', 'Direction': ('Source' if R == 'A' else 'Destination') if directions and c.rows_count == 2 else '',
                     'Paired jack': f"{c.bay_id}-{'B' if R == 'A' else 'A'}{i + 1:02d}" if c.rows_count == 2 else '', 'Colour': col[i]}
                for k, _, title in WIRING: d[title] = data[b, R, k][i] if data else getattr(c, f'{R}_w_{k}')[i]
                dev = d['Device / connector']
                d['From'], d['To'] = (dev, jack) if d['Direction'] == 'Source' else (jack, dev)
                out.append(d)
    return out

def write_wiring(path, rows, paper='A4'):
    """Wiring schedule as a formatted workbook: filter, frozen header, header repeated on every printed page."""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    cols = (('Cable no.', 13), ('From', 26), ('To', 26), ('Signal', 14), ('Group', 18), ('Label', 18), ('Direction', 12), ('Paired jack', 13),
            ('Bay', 8), ('Row', 6), ('Port', 6), ('Panel', 40), ('Notes', 34))
    wb = Workbook(); ws = wb.active; ws.title = 'Wiring schedule'; thin = Side(style='thin', color='BFC5CE'); box = Border(thin, thin, thin, thin)
    for x, (name, width) in enumerate(cols, 1):
        h = ws.cell(1, x, name); h.font = Font(bold=True, color='FFFFFF'); h.fill = PatternFill('solid', fgColor='1F2937'); h.border = box
        h.alignment = Alignment(vertical='center'); ws.column_dimensions[get_column_letter(x)].width = width
    for y, d in enumerate(rows, 2):
        for x, (name, _) in enumerate(cols, 1):
            v = d[name]; v = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', v) if isinstance(v, str) else v
            k = ws.cell(y, x, v or None); k.border = box; k.alignment = Alignment(vertical='top', wrap_text=name in ('Notes', 'From', 'To'))
            if isinstance(v, str) and v.startswith('='): k.data_type = 's'                   # text, never a formula
        if re.fullmatch(r'#[0-9A-Fa-f]{6}', str(d['Colour'])): ws.cell(y, 5).border = Border(left=Side(style='thick', color=d['Colour'][1:]), right=thin, top=thin, bottom=thin)
    ws.freeze_panes = 'A2'; ws.auto_filter.ref = f'A1:{get_column_letter(len(cols))}{max(len(rows), 1) + 1}'; ws.print_title_rows = '1:1'
    ws.page_setup.orientation = 'landscape'; ws.page_setup.paperSize = 8 if paper == 'A3' else 9; ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True; ws.oddFooter.left.text = 'JackStrip PRO wiring schedule'; ws.oddFooter.right.text = 'Page &P / &N'
    wb.save(path)

class WiringDialog(QDialog):
    """📋 Signal, cable number, device and notes of every jack. The labels come from the strips; nothing here is printed on them."""
    COLS = ('Jack', 'Group', 'Label', 'Direction', 'Signal', 'Cable no.', 'Device / connector', 'Notes', 'Paired jack')

    def __init__(self, win):
        super().__init__(win); self.win = win; self.canvases = [t.canvas for t in win.bays]
        self.data = {(b, R, k): list(getattr(c, f'{R}_w_{k}')) for b, c in enumerate(self.canvases) for R in ROWS for k, _, _ in WIRING}
        self.setWindowTitle(T('Wiring schedule')); v = QVBoxLayout(self); v.setContentsMargins(16, 14, 16, 14); v.setSpacing(10)
        top = QHBoxLayout(); top.setSpacing(10)
        self.cmb = QComboBox(); self.cmb.addItems([T('All bays')] + [c.bay_id for c in self.canvases]); self.cmb.setCurrentIndex(win.tw.currentIndex() + 1)
        self.cmb.currentIndexChanged.connect(self.fill)
        self.chk_dir = QCheckBox(T('Row A = sources, row B = destinations')); self.chk_dir.setChecked(True); self.chk_dir.toggled.connect(self.fill)
        self.chk_dir.setToolTip(T('For panels with two strips. Clear it if this panel is wired the other way round or without a fixed direction.'))
        self.pre = QLineEdit('C'); self.pre.setMaximumWidth(70); self.pre.setToolTip(T('Text before the number, for example V or DSNG-A'))
        self.start = QSpinBox(); self.start.setRange(0, 99999); self.start.setValue(1)
        b_num = QPushButton(T('Number cables')); b_num.setToolTip(T('Gives the next free numbers to jacks without a cable number: the selected rows, or all rows shown'))
        b_num.clicked.connect(self.number)
        top.addWidget(self.cmb); top.addWidget(self.chk_dir); top.addStretch()
        for w in (QLabel(T('Cable prefix')), self.pre, QLabel(T('from')), self.start, b_num): top.addWidget(w)
        v.addLayout(top)
        self.tb = QTableWidget(0, len(self.COLS)); self.tb.setHorizontalHeaderLabels([T(c) for c in self.COLS]); self.tb.verticalHeader().hide(); self.tb.setAlternatingRowColors(False)
        for i, w in enumerate((110, 130, 130, 95, 110, 110, 220, 200, 110)): self.tb.setColumnWidth(i, w)
        self.tb.horizontalHeader().setSectionResizeMode(7, QHeaderView.Stretch); self.tb.itemChanged.connect(self.changed); self.tb.installEventFilter(self); v.addWidget(self.tb, 1)
        self.info = QLabel(); self.info.setObjectName('CardHint'); self.info.setWordWrap(True); v.addWidget(self.info)
        self.chk_used = QCheckBox(T('Excel: only jacks with a label, cable number or device')); self.chk_used.setChecked(True)
        bt = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel); bt.button(QDialogButtonBox.Ok).setText(T('Keep in project')); bt.button(QDialogButtonBox.Ok).setObjectName('Primary')
        for b in bt.buttons(): b.setAutoDefault(False)
        b_num.setAutoDefault(False); b_x = QPushButton(T('📊  Export Excel…')); b_x.setAutoDefault(False); b_x.clicked.connect(self.export)
        bt.accepted.connect(self.accept); bt.rejected.connect(self.reject)
        low = QHBoxLayout(); low.addWidget(self.chk_used); low.addStretch(); low.addWidget(b_x); low.addWidget(bt); v.addLayout(low)
        room = (win.screen() or QApplication.primaryScreen()).availableGeometry(); self.resize(min(1240, room.width() - 40), min(760, room.height() - 60)); self.fill()

    def rows(self, all_bays=False):
        b = -1 if all_bays else self.cmb.currentIndex() - 1
        return [d for d in wiring_rows(self.canvases, self.data, self.chk_dir.isChecked()) if b < 0 or d['key'][0] == b]

    def fill(self, *_):
        self.shown = self.rows(); field = {t: k for k, _, t in WIRING}
        self.tb.blockSignals(True); self.tb.setUpdatesEnabled(False); self.tb.setRowCount(len(self.shown))
        for y, d in enumerate(self.shown):
            for x, name in enumerate(self.COLS):
                it = QTableWidgetItem(T(d[name]) if name == 'Direction' and d[name] else str(d[name]))
                if name not in field: it.setFlags(it.flags() & ~Qt.ItemIsEditable); it.setForeground(QColor(C('#8E99AD')))
                self.tb.setItem(y, x, it)
        self.tb.setUpdatesEnabled(True); self.tb.blockSignals(False); self.note()

    def note(self):
        seen = {}
        for d in self.rows(True):
            if d['Cable no.']: seen.setdefault(d['Cable no.'].casefold(), []).append(d)
        twice = [v for v in seen.values() if len(v) > 1]
        msg = T('{0} jacks  ·  {1} cable numbers in the project  ·  Ctrl+C / Ctrl+V copy and paste cells, also with Excel  ·  Delete clears cells', len(self.shown), len(seen))
        if twice: msg += '\n' + T('⚠ {0} cable number(s) used more than once: ', len(twice)) + ', '.join(f"{v[0]['Cable no.']} ({', '.join(d['Jack'] for d in v[:3])}{'…' if len(v) > 3 else ''})" for v in twice[:4]) + ('…' if len(twice) > 4 else '')
        self.info.setText(msg)

    def changed(self, it):
        k = {t: k for k, _, t in WIRING}.get(self.COLS[it.column()])
        if k: self._set([(it.row(), it.column(), it.text())])

    def _set(self, cells):
        """[(row, column, text)] in one go; read-only columns are left alone."""
        self.tb.blockSignals(True); field = {t: k for k, _, t in WIRING}
        for y, x, text in cells:
            if 0 <= y < len(self.shown) and 0 <= x < len(self.COLS) and self.COLS[x] in field:
                b, R, i = self.shown[y]['key']; self.data[b, R, field[self.COLS[x]]][i] = text.strip(); self.tb.item(y, x).setText(text.strip())
        self.tb.blockSignals(False); self.note()

    def number(self):
        x = self.COLS.index('Cable no.'); pick = sorted({i.row() for i in self.tb.selectedIndexes()}); pick = pick if len(pick) > 1 else range(len(self.shown))
        used = {v.casefold() for (b, R, k), lst in self.data.items() if k == 'cab' for v in lst if v}; n = self.start.value(); cells = []
        for y in pick:
            if self.tb.item(y, x).text(): continue
            while f'{self.pre.text().strip()}{n:03d}'.casefold() in used: n += 1
            cells.append((y, x, f'{self.pre.text().strip()}{n:03d}')); n += 1
        self._set(cells)

    def eventFilter(self, obj, e):
        if obj is self.tb and e.type() == QEvent.KeyPress:
            sel = [(i.row(), i.column()) for i in self.tb.selectedIndexes()]
            if e.matches(QKeySequence.Copy) and sel:
                ys, xs = sorted({y for y, _ in sel}), sorted({x for _, x in sel})
                QApplication.clipboard().setText('\n'.join('\t'.join(self.tb.item(y, x).text() if (y, x) in sel else '' for x in xs) for y in ys)); return True
            if e.matches(QKeySequence.Paste) and sel:
                block = [r.split('\t') for r in QApplication.clipboard().text().replace('\r\n', '\n').rstrip('\n').split('\n')]
                if len(block) == 1 and len(block[0]) == 1: self._set([(y, x, block[0][0]) for y, x in sel])          # one value fills the selection
                else: y0, x0 = min(sel); self._set([(y0 + a, x0 + b, t) for a, r in enumerate(block) for b, t in enumerate(r)])
                return True
            if e.key() in (Qt.Key_Delete, Qt.Key_Backspace) and sel: self._set([(y, x, '') for y, x in sel]); return True
        return super().eventFilter(obj, e)

    def export(self):
        rows = [d for d in self.rows() if not self.chk_used.isChecked() or any(d[k].strip() for k in ('Group', 'Label', 'Cable no.', 'Device / connector'))]
        if not rows: QMessageBox.information(self, T('Nothing to export'), T('No jack has a label, a cable number or a device.')); return
        fp, _ = QFileDialog.getSaveFileName(self, T('Export wiring schedule'), 'JackStrip_Wiring.xlsx', 'Excel Files (*.xlsx)')
        if not fp: return
        try: write_wiring(fp, rows, get_paper()); QMessageBox.information(self, T('Exported'), T('{0} jacks written to\n{1}', len(rows), fp))
        except Exception as e: QMessageBox.critical(self, T('Error'), T('{0}\n\nIf the file is open in Excel, close it and try again.', e))

    def store(self):
        for (b, R, k), lst in self.data.items(): setattr(self.canvases[b], f'{R}_w_{k}', list(lst))

def series_text(pattern, n):
    """'CAM #' → 'CAM 7'; '##' pads with zeros; without # the number goes to the end."""
    if '#' not in pattern: pattern = f'{pattern} #'.strip()
    return re.sub('#+', lambda m: str(n).zfill(len(m[0])), pattern)

class FillDialog(QDialog):
    """🔢 Fill labels with a numbered series or from a list with one name per line."""
    def __init__(self, targets, parent=None):
        super().__init__(parent); self.targets = targets; n = len(targets)
        self.setWindowTitle(T('Fill labels ({0})', n)); v = QVBoxLayout(self); v.setContentsMargins(16, 14, 16, 14); v.setSpacing(10)
        k, i = targets[0]; where = T('Row {0} · Line {1} · from J{2:02d}', k[0].upper(), k[1], i + 1)
        cap = QLabel(T('{0} label(s): {1}. Select several labels first to fill only those.', n, where)); cap.setObjectName('CardHint'); cap.setWordWrap(True); v.addWidget(cap)
        self.r_num, self.r_list = QRadioButton(T('Numbered series')), QRadioButton(T('From a list')); self.r_num.setChecked(True)
        f = QFormLayout(); f.setHorizontalSpacing(14); f.setVerticalSpacing(8)
        self.pat = QLineEdit('CAM #'); self.pat.setToolTip(T('# is the number, ## is 01, 02 …'))
        self.start, self.step, self.rep, self.count = QSpinBox(), QSpinBox(), QSpinBox(), QSpinBox()
        self.start.setRange(0, 9999); self.start.setValue(1); self.step.setRange(-99, 99); self.step.setValue(1)
        self.rep.setRange(1, 96); self.rep.setToolTip(T('2 = every number on two labels, for L / R pairs')); self.count.setRange(1, n); self.count.setValue(n)
        for t, w in ((T('Text  (# = number)'), self.pat), (T('First number'), self.start), (T('Step'), self.step), (T('Labels per number'), self.rep), (T('How many labels'), self.count)): f.addRow(t, w)
        self.lst = QPlainTextEdit(); self.lst.setPlaceholderText(T('One name per line. An Excel column can be pasted here.')); self.lst.setMinimumHeight(110)
        v.addWidget(self.r_num); v.addLayout(f); v.addWidget(self.r_list); v.addWidget(self.lst, 1)
        self.prev = QLabel(); self.prev.setWordWrap(True); v.addWidget(self.prev)
        bt = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel); self.b_ok = bt.button(QDialogButtonBox.Ok); self.b_ok.setText(T('Fill')); self.b_ok.setObjectName('Primary')
        bt.accepted.connect(self.accept); bt.rejected.connect(self.reject); v.addWidget(bt)
        self.pat.textChanged.connect(lambda _: self.r_num.setChecked(True)); self.lst.textChanged.connect(lambda: self.r_list.setChecked(True))
        for sig in (self.pat.textChanged, self.start.valueChanged, self.step.valueChanged, self.rep.valueChanged, self.count.valueChanged, self.lst.textChanged, self.r_num.toggled): sig.connect(self.show_preview)
        self.show_preview(); self.resize(440, 500); self.pat.setFocus(); self.pat.selectAll()

    def texts(self):
        if self.r_num.isChecked(): return [series_text(self.pat.text(), self.start.value() + self.step.value() * (i // self.rep.value())) for i in range(self.count.value())]
        return [' '.join(t.split()) for t in self.lst.toPlainText().rstrip('\n').split('\n')][:len(self.targets)] if self.lst.toPlainText().strip() else []

    def pairs(self): return list(zip(self.targets, self.texts()))

    def show_preview(self, *_):
        t = self.texts(); extra = len(self.lst.toPlainText().rstrip('\n').split('\n')) - len(t) if self.r_list.isChecked() and t else 0
        self.prev.setText(T('Preview:  ') + ('  |  '.join(t[:5]) + (f'  …  {t[-1]}' if len(t) > 5 else '') if t else T('nothing to fill')) + (T('\n⚠ {0} name(s) do not fit', extra) if extra > 0 else ''))
        self.b_ok.setEnabled(bool(t))

class SingleBayTab(QWidget):
    statusChanged = Signal()
    edited = Signal(str)            # after every change by the user; equal tags in a row (typing in one label) are one undo step

    def __init__(self, bay_index, library, parent=None):
        super().__init__(parent)
        self.bay_index = bay_index; self.library = library
        layout = QVBoxLayout(self); layout.setContentsMargins(0, 10, 0, 0); layout.setSpacing(12)

        # ── Editor toolbar card ─────────────────────────────────
        tg = QFrame(); tg.setObjectName('Card')
        tl = QHBoxLayout(tg); tl.setContentsMargins(14, 10, 14, 12); tl.setSpacing(14)

        self.cmb_line = QComboBox(); self.cmb_line.addItems([T('Line 1 (Group)'), T('Line 2 (Port)')])
        self.cmb_line.setToolTip(T('Shows which line of the selected label is being edited'))
        self.cmb_line.currentIndexChanged.connect(self.sync_toolbar)
        self.f_cb = QFontComboBox(); self.f_cb.setMinimumWidth(110); self.f_cb.setMaximumWidth(190); self.f_cb.currentFontChanged.connect(self.app_fnt); self.f_cb.lineEdit().setCursorPosition(0)   # a long name shows its beginning
        self.s_sp = QSpinBox(); self.s_sp.setRange(0, 72); self.s_sp.setSpecialValueText(T('Auto')); self.s_sp.setSuffix(' pt')
        self.s_sp.setToolTip(T('Font size (Auto = fit to label)')); self.s_sp.valueChanged.connect(self.app_sz)

        self.b_b = QPushButton("B"); self.b_b.setObjectName('Square'); f_b = QFont(UI_FONT, 10); f_b.setBold(True); self.b_b.setFont(f_b)
        self.b_b.setCheckable(True); self.b_b.setToolTip(T('Bold')); self.b_b.clicked.connect(self.app_b)
        self.b_i = QPushButton("I"); self.b_i.setObjectName('Square'); f_i = QFont('Georgia', 10); f_i.setItalic(True); self.b_i.setFont(f_i)
        self.b_i.setCheckable(True); self.b_i.setToolTip(T('Italic')); self.b_i.clicked.connect(self.app_i)

        self.b_c = QPushButton(T('  Top colour')); self.b_c.setIcon(color_swatch('#1F497D')); self.b_c.clicked.connect(self.app_c)
        self.c_md = QComboBox(); self.c_md.addItems([T('2 Lines'), T('1 Line')]); self.c_md.currentIndexChanged.connect(self.app_md)
        self.b_fill = QPushButton(T('🔢  Fill')); self.b_fill.setToolTip(T('Number labels (CAM 1, CAM 2 …) or fill them from a list  (Ctrl+L)')); self.b_fill.clicked.connect(self.fill)
        self.b_m = QPushButton(T('🔗  Merge')); self.b_m.setToolTip(T('Merge selected adjacent labels (Ctrl+M)')); self.b_m.clicked.connect(self.mrg)
        self.b_sp = QPushButton(T('✂  Split')); self.b_sp.setToolTip(T('Split merged label (Ctrl+Shift+M)')); self.b_sp.clicked.connect(self.splt)

        self.cmb_mod = QComboBox(); self.cmb_mod.setMinimumWidth(150)
        self.combo_refresh(); self.cmb_mod.currentTextChanged.connect(lambda n: (self.mod_sel(n), self.edited.emit('')))
        self.b_tune = QPushButton(T('⚙  Adjust')); self.b_tune.setToolTip(T('Fine-tune physical dimensions of this panel')); self.b_tune.clicked.connect(self.open_tune)

        tl.addWidget(tool_group(T('Target'), [self.cmb_line])); tl.addWidget(v_sep())
        tl.addWidget(tool_group(T('Typography'), [self.f_cb, self.s_sp, self.b_b, self.b_i], 4)); tl.addWidget(v_sep())
        tl.addWidget(tool_group(T('Label'), [self.b_c, self.c_md])); tl.addWidget(v_sep())
        tl.addWidget(tool_group(T('Cells'), [self.b_fill, self.b_m, self.b_sp]))
        tl.addStretch()
        tl.addWidget(tool_group(T('Panel model'), [self.cmb_mod, self.b_tune]))
        layout.addWidget(tg)

        # ── Canvas card ─────────────────────────────────────────
        cc = QFrame(); cc.setObjectName('Card')
        cl = QVBoxLayout(cc); cl.setContentsMargins(14, 10, 14, 14); cl.setSpacing(8)
        hdr = QHBoxLayout()
        self.lbl_view = QLabel(); self.lbl_view.setObjectName('CardTitle')
        hint = QLabel(T('Enter: next label  ·  Shift + click: range  ·  Ctrl+A: whole row')); hint.setObjectName('CardHint')
        self.b_find = QPushButton(T('🔎  Find panel')); self.b_find.setToolTip(T('Find a panel by product code or by words  (Ctrl+F)'))
        self.b_find.setCursor(Qt.PointingHandCursor); self.b_find.clicked.connect(self.open_find)
        hdr.addWidget(self.lbl_view); hdr.addSpacing(10); hdr.addWidget(self.b_find); hdr.addStretch(); hdr.addWidget(hint); self.lbl_hint = hint
        self.b_z = {}
        for key, text, tip in (('out', '−', T('Zoom out  (Ctrl+-)')), ('fit', '100 %', T('Zoom: click for 100 %  (Ctrl+0).  Ctrl + mouse wheel zooms at the pointer')), ('in', '+', T('Zoom in  (Ctrl++)'))):
            b = QPushButton(text); b.setToolTip(tip); b.setCursor(Qt.PointingHandCursor); b.setFocusPolicy(Qt.NoFocus); self.b_z[key] = b
            if key == 'fit': b.setMinimumWidth(72)
            else: b.setObjectName('Square')
            hdr.addWidget(b)
        cl.addLayout(hdr)

        self.canvas = PatchPanelCanvas()
        self.canvas.bay_id = f'PB-{bay_index:02d}'
        self.canvas.selectionChanged.connect(self.sync_toolbar)
        self.view = ZoomArea(self.canvas); cl.addWidget(self.view, 1)
        self.b_z['out'].clicked.connect(self.zoom_out); self.b_z['in'].clicked.connect(self.zoom_in); self.b_z['fit'].clicked.connect(self.zoom_fit)
        self.view.zoomChanged.connect(self._zoomed); self._zoomed(100)
        layout.addWidget(cc, 1)

        # ── Inspector card ──────────────────────────────────────
        self.insp_grp = QFrame(); self.insp_grp.setObjectName('Card')
        i_ly = QHBoxLayout(self.insp_grp); i_ly.setContentsMargins(16, 12, 16, 12); i_ly.setSpacing(14)
        col = QVBoxLayout(); col.setSpacing(2)
        cap = QLabel(T('LIVE TEXT EDITOR')); cap.setObjectName('GroupCaption')
        self.lbl_port = QLabel(T('Nothing selected')); self.lbl_port.setObjectName('InspectorPort'); self.lbl_port.setFixedWidth(220)
        col.addWidget(cap); col.addWidget(self.lbl_port)

        self.edit_txt = QLineEdit(); self.edit_txt.setObjectName('InspectorEdit')
        self.edit_txt.setPlaceholderText(T('Click any label on the panel to edit its text here…'))
        self.edit_txt.setClearButtonEnabled(True)
        self.edit_txt.textChanged.connect(self.upd_txt)

        i_ly.addLayout(col); i_ly.addWidget(self.edit_txt, 1)
        layout.addWidget(self.insp_grp)

        if self.cmb_mod.count() > 0: self.mod_sel(self.cmb_mod.itemText(0))

    def zoom_in(self): self.view.step(True)
    def zoom_out(self): self.view.step(False)
    def zoom_fit(self): self.view.set_zoom(100)
    def _zoomed(self, z):
        self.b_z['fit'].setText(f'{z} %'); self.b_z['fit'].setLayoutDirection(Qt.LeftToRight); self.b_z['out'].setEnabled(z > ZoomArea.LEVELS[0]); self.b_z['in'].setEnabled(z < ZoomArea.LEVELS[-1])

    def status_text(self):
        c = self.canvas
        wm = c.strip_mm()
        n = sum(len(v) for v in c.sel.values())
        return (T('{0}   ·   {1}   ·   {2}   ·   {3}   ·   {4} × {5} ports   ·   strip {6:.1f} mm', c.bay_id, c.panel_model, conf_label(c.confidence), T(c.category), c.rows_count, c.ports_count, wm)
                + ('   ·   ' + T('{0} label(s) selected', n) if n else ''))

    def combo_refresh(self):
        """Rebuild the model list WITHOUT losing the model this bay's canvas actually uses."""
        cur = getattr(self, 'canvas', None).panel_model if hasattr(self, 'canvas') else None
        self.cmb_mod.blockSignals(True); self.cmb_mod.setIconSize(QSize(38, 16))
        self.cmb_mod.clear(); self.cmb_mod.addItems(list(self.library.keys()))
        for i in range(self.cmb_mod.count()):
            t = self.library.get(self.cmb_mod.itemText(i), {})
            lvl = template_confidence(t)
            self.cmb_mod.setItemData(i, type_icon(panel_types(self.cmb_mod.itemText(i), t), conf_color(lvl)), Qt.DecorationRole)
            self.cmb_mod.setItemData(i, conf_label(lvl) + (' · ' + t['source'] if t.get('source') else ''), Qt.ToolTipRole)
        if cur:
            if self.cmb_mod.findText(cur) < 0:
                self.cmb_mod.addItem(cur)   # model lives only in the project (deleted / imported) — keep it visible
            self.cmb_mod.setCurrentText(cur)
        self.cmb_mod.blockSignals(False)

    def set_model_text(self, name):
        """Show the canvas' model in the combo without re-applying template dimensions."""
        self.cmb_mod.blockSignals(True)
        if self.cmb_mod.findText(name) < 0: self.cmb_mod.addItem(name)
        self.cmb_mod.setCurrentText(name)
        self.cmb_mod.blockSignals(False)

    def mod_sel(self, n):
        if n in self.library:
            t = self.library[n]; c = self.canvas
            c.panel_model, c.ports_count, c.rows_count = n, min(int(t['ports']), MAX_PORTS), t.get('rows', 2)
            c.category, c.label_width, c.label_height = t.get('category', 'Audio'), t.get('label_width', 8.5), t.get('label_height', 9.0)
            c.spacing, c.center_gap, c.side_margin = t.get('spacing', 8.5), t.get('center_gap', 0.0), t.get('side_margin', 5.0)
            c.total_length = t.get('total_length', 415.0)
            c.right_margin = safe_float(t.get('right_margin'), c.side_margin)
            c.jack_x = clean_jack_x(t.get('jack_x'), c.ports_count, c.total_length)
            c.confidence, c.conf_source = template_confidence(t), t.get('source', '')
            c.clear_selection(); c.normalize(); self.sync_toolbar(); c.update()

    def resizeEvent(self, e):
        super().resizeEvent(e); self.lbl_hint.setVisible(self.width() >= 1400)      # room for long model names first

    def open_find(self):
        d = FindPanelDialog(self.library, self)
        if d.exec() == QDialog.Accepted and d.result_item: self.use_panel(*d.result_item)

    def use_panel(self, name, code='', rows=None):
        """Apply a template; a product code also sets the product's own number of rows (up to 3 per bay)."""
        if name not in self.library: return
        self.set_model_text(name); self.mod_sel(name)
        if rows and min(rows, len(ROWS)) != self.canvas.rows_count:
            self.canvas.rows_count = min(rows, len(ROWS)); self.canvas.normalize(); self.sync_toolbar(); self.canvas.update()
        self.edited.emit('')

    def open_tune(self):
        c = self.canvas
        custom = c.panel_model in self.library and c.panel_model not in DEFAULT_TEMPLATES
        d = FineTuneDialog(c.label_width, c.label_height, c.spacing, c.center_gap, c.side_margin, self,
                           confidence=c.confidence, source=c.conf_source, can_save_library=custom,
                           right_margin=c.right_margin, jack_x=c.jack_x, total=c.total_length)
        if d.exec() == QDialog.Accepted:
            w, h, p, g, m = d.get_values()
            c.label_width, c.label_height, c.spacing, c.center_gap, c.side_margin = w, h, p, g, m
            if not c.jack_x:
                c.right_margin = d.right_value()
                if d.changed(): c.total_length = round((c.ports_count * p) + g + m + c.right_margin, 3)
            c.confidence, c.conf_source = d.result_confidence()
            if custom and d.chk_lib.isChecked():
                t = self.library[c.panel_model]
                t.update({'label_width': w, 'label_height': h, 'spacing': p, 'center_gap': g, 'side_margin': m,
                          'right_margin': c.right_margin, 'total_length': c.total_length, 'confidence': c.confidence, 'source': c.conf_source,
                          'recorded': datetime.date.today().isoformat()})
                save_library(self.library)
                win = self.window()
                for b in getattr(win, 'bays', [self]): b.combo_refresh()
            c.normalize(); c.update(); self.sync_toolbar()   # gap may have appeared → split any merge that now crosses it
            self.edited.emit('')

    def _apply(self, k, v):
        c = self.canvas
        def act(s, d):
            for i in s: d[i] = v
        
        attr = {'font': 'fn', 'size': 'sz', 'bold': 'bd', 'italic': 'it'}
        for key, sel in c.sel.items():
            R, L = key[0].upper(), key[1]
            act(sel, getattr(c, f'{R}_l{L}_{attr[k]}') if k in attr else getattr(c, f'{R}_{"col" if k == "col" else "mod"}'))
        c.update(); self.edited.emit(self._tag(k) if k in ('size', 'font') else '')

    def _tag(self, what): return f'{what} {self.canvas.bay_id} {sorted((k, *sorted(v)) for k, v in self.canvas.sel.items() if v)}'

    def app_fnt(self, f): self._apply('font', f.family())
    def app_sz(self, s): self._apply('size', s)
    def app_b(self): self._apply('bold', self.b_b.isChecked())
    def app_i(self): self._apply('italic', self.b_i.isChecked())
    def app_md(self, idx): self._apply('mod', idx==0 and 2 or 1)
    def app_c(self):
        c = self.canvas; cur = QColor('#1F497D')
        for key, s in c.sel.items():
            if s: cur = QColor(getattr(c, f'{key[0].upper()}_col')[next(iter(s))]); break
        col = QColorDialog.getColor(cur, self, T('Label top colour'))
        if col.isValid():
            self._apply('col', col.name().upper()); self.b_c.setIcon(color_swatch(col.name()))

    def mrg(self):
        c = self.canvas; mid = c.center_index(); blocked = []
        def mx(s, arr, tag):
            if not s: return
            si = sorted(s)
            # selection is made of label HEADS; the merged range runs to the end of the last head's span
            start = si[0]; end = si[-1] + max(arr[si[-1]], 1) - 1
            covered = []; i = start
            while i <= end:
                covered.append(i); i += max(arr[i], 1)
            if set(si) != set(covered): return          # not contiguous → ignore (same as before)
            if mid is not None and start < mid <= end:   # 🛡️ never across the centre gap
                blocked.append(tag); return
            arr[start] = end - start + 1
            for j in range(start + 1, end + 1): arr[j] = 0
            s.clear(); s.add(start)
        for key, sel in c.sel.items():
            mx(sel, getattr(c, f'{key[0].upper()}_l{key[1]}_sp'), f'{key[0].upper()}-L{key[1]}')
        c.normalize(); c.update(); self.sync_toolbar(); self.edited.emit('')
        if blocked:
            QMessageBox.warning(self, T('Merge blocked'),
                T('Cannot merge across the centre gap (between J{0:02d} and J{1:02d}).\nThe label strip is physically split there. Affected: {2}', mid, mid+1, ", ".join(blocked)))

    def splt(self):
        c = self.canvas
        def sp(s, arr):
            # 🛡️ Split every merged label that contains a selected cell
            for i in range(c.ports_count):
                span = arr[i]
                if span > 1 and any(i <= k < i + span for k in s):
                    for j in range(span): arr[i + j] = 1
        for key, sel in c.sel.items(): sp(sel, getattr(c, f'{key[0].upper()}_l{key[1]}_sp'))
        c.normalize(); c.update(); self.edited.emit('')

    def sync_toolbar(self):
        self.view.fit()                                             # the number of strips may have changed
        c = self.canvas; s = None; p_info = ""; t_val = ""
        R = None
        for key in SEL_KEYS:
            if c.sel[key]:
                R, L = key[0].upper(), key[1]; i = next(iter(c.sel[key])); g = lambda a: getattr(c, f'{R}_l{L}_{a}')
                s = (i, g('fn'), g('sz'), g('bd'), g('it'), getattr(c, f'{R}_mod'))
                p_info = T('Row {0} - Line {1} (J{2:02d})', R, L, i + 1); t_val = g('txt')[i]; self.cmb_line.setCurrentIndex(int(L) - 1)
                break

        if s:
            i, fn, sz, bd, it, md = s
            self.f_cb.blockSignals(True); self.s_sp.blockSignals(True); self.c_md.blockSignals(True)
            self.f_cb.setCurrentFont(QFont(fn[i])); self.f_cb.lineEdit().setCursorPosition(0); self.s_sp.setValue(sz[i])
            self.b_b.setChecked(bd[i]); self.b_i.setChecked(it[i])
            self.c_md.setCurrentIndex(0 if md[i] == 2 else 1)
            self.b_c.setIcon(color_swatch(getattr(c, f'{R}_col')[i]))
            self.f_cb.blockSignals(False); self.s_sp.blockSignals(False); self.c_md.blockSignals(False)
            
            self.lbl_port.setText(p_info)
            self.edit_txt.blockSignals(True); self.edit_txt.setText(t_val); self.edit_txt.setFocus(); self.edit_txt.blockSignals(False)
        else:
            self.lbl_port.setText(T('Nothing selected'))
            self.edit_txt.blockSignals(True); self.edit_txt.clear(); self.edit_txt.blockSignals(False)
        self.lbl_view.setTextFormat(Qt.RichText)
        self.lbl_view.setText(f'{c.bay_id}  ·  {c.panel_model}&nbsp;&nbsp;&nbsp;<span style="color:{conf_color(c.confidence)}; font-weight:600;">'
                              f'{conf_label(c.confidence)}</span>')
        self.lbl_view.setToolTip(c.conf_source or conf_label(c.confidence, False))
        self.statusChanged.emit()

    # ── Fast entry: keyboard, series, paste ─────────────────────
    def line_keys(self):
        """Label lines of this panel from top to bottom: a1, a2, b1 …"""
        return [k for k in SEL_KEYS if 'abc'.index(k[0]) < self.canvas.rows_count]

    def heads(self, key):
        """Ports that carry a label of their own on this line: no covered cells, no second line on one-line labels."""
        c = self.canvas; R = key[0].upper(); sp, mod = getattr(c, f'{R}_l{key[1]}_sp'), getattr(c, f'{R}_mod')
        return [i for i in range(c.ports_count) if sp[i] > 0 and (key[1] == '1' or mod[i] == 2)]

    def first_selected(self):
        return next(((k, min(self.canvas.sel[k])) for k in self.line_keys() if self.canvas.sel[k]), None)

    def select(self, key, i):
        c = self.canvas; c.clear_selection(); c.sel[key].add(i); c._anchor = (key, i); self.sync_toolbar(); self.edit_txt.selectAll(); c.update(); self.view.show_label(key, i)

    def move(self, step):
        """Next / previous label on the same line; after the last one, the first label of the same line on the next strip."""
        at = self.first_selected()
        if not at: return
        keys = [k for k in self.line_keys() if k[1] == at[0][1]]; every = [(k, i) for k in keys for i in self.heads(k)]
        if at in every: self.select(*every[(every.index(at) + step) % len(every)])

    def move_line(self, step):
        """Up / down: the label above or below, across the strips."""
        at = self.first_selected()
        if not at: return
        keys = self.line_keys(); n = keys.index(at[0]) + step
        while 0 <= n < len(keys):
            h = [i for i in self.heads(keys[n]) if i <= at[1]]
            if h and (keys[n][1] == '1' or getattr(self.canvas, f'{keys[n][0].upper()}_mod')[at[1]] == 2): return self.select(keys[n], h[-1])
            n += step

    def select_row(self):
        k = (self.first_selected() or ('a1', 0))[0]; c = self.canvas; c.clear_selection(); c.sel[k].update(self.heads(k)); self.sync_toolbar(); self.edit_txt.selectAll(); c.update()

    def set_texts(self, pairs):
        """[((line key, port), text)] as one undo step."""
        for (k, i), text in pairs: getattr(self.canvas, f'{k[0].upper()}_l{k[1]}_txt')[i] = text
        self.canvas.update(); self.sync_toolbar(); self.edited.emit('')

    def targets(self):
        """Labels a series is written to: the selected ones; with one selected, that label and all after it on the line."""
        c = self.canvas; sel = [(k, i) for k in self.line_keys() for i in sorted(c.sel[k])]
        if len(sel) > 1: return sel
        k, i = sel[0] if sel else ('a1', 0)
        return [(k, j) for j in self.heads(k) if j >= i]

    def fill(self):
        d = FillDialog(self.targets(), self)
        if d.exec() == QDialog.Accepted: self.set_texts(d.pairs())

    def copy_labels(self):
        c = self.canvas; rows = [[' '.join(getattr(c, f'{k[0].upper()}_l{k[1]}_txt')[i].split()) for i in sorted(c.sel[k])] for k in self.line_keys() if c.sel[k]]
        QApplication.clipboard().setText('\n'.join('\t'.join(r) for r in rows))

    def paste_labels(self, text):
        """A block from Excel or from other labels, starting at the first selected label. The longer side of the block runs along the ports."""
        block = [r.split('\t') for r in text.replace('\r\n', '\n').replace('\r', '\n').rstrip('\n').split('\n')]
        wide = max(map(len, block)); block = [r + [''] * (wide - len(r)) for r in block]
        if len(block) > wide: block = [list(r) for r in zip(*block)]
        k, i = self.first_selected() or ('a1', 0); keys = self.line_keys(); keys = keys[keys.index(k):]; pairs, lost = [], max(0, len(block) - len(keys)) * wide
        for key, line in zip(keys, block):
            to = [j for j in self.heads(key) if j >= i]; lost += max(0, len(line) - len(to))
            pairs += [((key, j), ' '.join(t.split())) for j, t in zip(to, line)]
        self.set_texts(pairs)
        if lost: QMessageBox.information(self, T('Pasted'), T('{0} label(s) filled. {1} more did not fit after the selected label.', len(pairs), lost))

    def upd_txt(self, text):
        c = self.canvas
        for key, sel in c.sel.items():
            arr = getattr(c, f'{key[0].upper()}_l{key[1]}_txt')
            for i in sel: arr[i] = text
        c.update(); self.edited.emit(self._tag('text'))

class JackStripApp(QMainWindow):
    # (project-file key, canvas attribute) for every per-port list
    PROJECT_LIST_KEYS = [
        ('A_md', 'A_mod'), ('B_md', 'B_mod'), ('A_col', 'A_col'), ('B_col', 'B_col'),
        ('A1_txt', 'A_l1_txt'), ('A1_sp', 'A_l1_sp'), ('A1_f', 'A_l1_fn'), ('A1_s', 'A_l1_sz'), ('A1_b', 'A_l1_bd'), ('A1_i', 'A_l1_it'),
        ('A2_txt', 'A_l2_txt'), ('A2_sp', 'A_l2_sp'), ('A2_f', 'A_l2_fn'), ('A2_s', 'A_l2_sz'), ('A2_b', 'A_l2_bd'), ('A2_i', 'A_l2_it'),
        ('B1_txt', 'B_l1_txt'), ('B1_sp', 'B_l1_sp'), ('B1_f', 'B_l1_fn'), ('B1_s', 'B_l1_sz'), ('B1_b', 'B_l1_bd'), ('B1_i', 'B_l1_it'),
        ('B2_txt', 'B_l2_txt'), ('B2_sp', 'B_l2_sp'), ('B2_f', 'B_l2_fn'), ('B2_s', 'B_l2_sz'), ('B2_b', 'B_l2_bd'), ('B2_i', 'B_l2_it'),
        ('C_md', 'C_mod'), ('C_col', 'C_col'),
        ('C1_txt', 'C_l1_txt'), ('C1_sp', 'C_l1_sp'), ('C1_f', 'C_l1_fn'), ('C1_s', 'C_l1_sz'), ('C1_b', 'C_l1_bd'), ('C1_i', 'C_l1_it'),
        ('C2_txt', 'C_l2_txt'), ('C2_sp', 'C_l2_sp'), ('C2_f', 'C_l2_fn'), ('C2_s', 'C_l2_sz'), ('C2_b', 'C_l2_bd'), ('C2_i', 'C_l2_it'),
        *((f'{R}_{key}', f'{R}_w_{k}') for R in 'ABC' for k, key, _ in (('sig', 'ws', ''), ('cab', 'wc', ''), ('dev', 'wd', ''), ('note', 'wn', ''))),
    ]
    BAY_ATTRS = ('panel_model', 'category', 'ports_count', 'rows_count', 'label_width', 'label_height', 'spacing', 'center_gap', 'side_margin',
                 'right_margin', 'total_length', 'jack_x', 'confidence', 'conf_source')
    UNDO_STEPS = 200

    @staticmethod
    def _list_default(attr):
        if attr.endswith('_mod'): return 2
        if attr.endswith('_col'): return ROW_COLORS.get(attr[0], '#1F497D')
        if attr.endswith('_txt') or '_w_' in attr: return ''
        if attr.endswith('_sp'): return 1
        if attr.endswith('_fn'): return 'Segoe UI'
        if attr.endswith('_sz'): return 0
        if attr.endswith('_bd'): return '_l1_' in attr
        return False   # italic

    def __init__(self):
        super().__init__()
        self.setWindowTitle(f'{APP_NAME} {VERSION_TEXT}')
        self._prv_dlg = None
        self.path = None; self._saved = None                       # project file, and the state it holds
        self._lock = None; self._auto = QTimer(self); self._auto.setSingleShot(True); self._auto.setInterval(4000); self._auto.timeout.connect(self.autosave)
        self._hist, self._pos, self._tag = [], -1, ''              # undo history: one tuple of bay snapshots per step

        self.setWindowIcon(logo_icon())   # 🖼️ embedded logo — no icon.ico file needed

        room = QApplication.primaryScreen().availableGeometry()        # e.g. 1536 x 816 on a full-HD screen at 125 %
        self.setMinimumSize(1240, min(700, room.height() - 40)); self.resize(min(1440, room.width() - 20), min(900, room.height() - 40)); self.library = load_library()
        cw = QWidget(self); self.setCentralWidget(cw)
        ml = QVBoxLayout(cw); ml.setContentsMargins(0, 0, 0, 0); ml.setSpacing(0)

        # ── Top bar ─────────────────────────────────────────────
        top = QFrame(); top.setObjectName('TopBar')
        fb = QHBoxLayout(top); fb.setContentsMargins(18, 10, 18, 10); fb.setSpacing(10)

        brand = QHBoxLayout(); brand.setSpacing(12)
        brand.addWidget(logo_label(42, self.devicePixelRatioF()))
        bt = QVBoxLayout(); bt.setSpacing(0)
        b1 = QLabel(T('Jack<span style="color:#22D3EE;">Strip</span>')); b1.setLayoutDirection(Qt.LeftToRight); b1.setObjectName('Brand'); b1.setTextFormat(Qt.RichText)
        b2 = QLabel(T('PRO  ·  {0}', VERSION_TEXT)); b2.setObjectName('BrandSub')
        bt.addWidget(b1); bt.addWidget(b2); brand.addLayout(bt)
        bw = QWidget(); bw.setLayout(brand)

        def btn(text, slot, tip, obj=None, shortcut=None):
            b = QPushButton(text); b.clicked.connect(slot)
            if obj: b.setObjectName(obj)
            if shortcut: tip = f'{tip}  ({shortcut})'
            b.setToolTip(tip); b.setCursor(Qt.PointingHandCursor); return b

        b_n = btn(T('📁  New'), self.nw_p, T('New project'), shortcut='Ctrl+N')
        b_o = btn(T('📂  Open'), self.op_p, T('Open a JackStrip project (.jackstrip)'), shortcut='Ctrl+O')
        b_s = btn(T('💾  Save'), self.sv_p, T('Save project'), shortcut='Ctrl+S')
        b_more = btn('▾', self.project_menu, T('Save as, recent projects'), obj='Square'); self.b_more = b_more
        b_i = btn(T('📥  Import'), self.imp_x, T('Import labels from Excel'))
        b_e = btn(T('📊  Export'), self.exp_x, T('Export labels to Excel'))
        b_w = btn(T('📋  Wiring'), self.wiring, T('Wiring schedule: signal, cable number and device of every jack, with Excel export'), shortcut='Ctrl+W')
        self.b_undo = btn('↶', self.undo, T('Undo'), obj='Square', shortcut='Ctrl+Z'); self.b_redo = btn('↷', self.redo, T('Redo'), obj='Square', shortcut='Ctrl+Y')
        b_add = btn(T('➕  Add panel'), self.add_tmpl, T('Add a custom panel template to the library'))
        b_del = btn(T('🗑  Delete model'), self.del_tmpl, T("Delete the current tab's custom template from the library"), obj='Danger')
        b_prv = btn(T('🖨  Print / Export PDF'), self.prv, T('Print preview, print or save as PDF'), obj='Primary', shortcut='Ctrl+P')
        b_cal = btn(T('📐  Calibrate'), self.calibrate, T('Calibrate a printer so prints are exact (per printer)'))
        self.b_ui = btn('🌐', self.ui_menu, T('Language and theme'), obj='Square')
        for b in (self.b_undo, self.b_redo): b.setFocusPolicy(Qt.NoFocus)
        self._bar = {b: b.text() for b in (b_n, b_o, b_s, b_i, b_e, b_w, b_cal, b_add, b_del, b_prv)}; self._bar_full, self._bar_save = None, {}      # full captions, see _fit_bar
        self.cmb_paper = QComboBox(); self.cmb_paper.addItems(list(PAPER_SIZES)); self.cmb_paper.setCurrentText(get_paper())
        self.cmb_paper.setMinimumWidth(70)
        self.cmb_paper.setToolTip(T('Paper size for Print / Export PDF (landscape).\nA4: 297 mm wide · A3: 420 mm wide.\nA3: full-width 19" strips are printed whole, rotated diagonally (true size).\nA4: strips wider than the page are printed in two halves (Left / Right).'))
        self.cmb_paper.currentTextChanged.connect(lambda t: (set_paper(t), self.update_status()))

        self.sp_b = QSpinBox(); self.sp_b.setRange(1, MAX_BAYS); self.sp_b.setMinimumWidth(70)
        self.sp_b.setToolTip(T('Number of patch bays in this project')); self.sp_b.valueChanged.connect(lambda n: (self.upd_bays(n), self.checkpoint()))

        fb.addWidget(bw); fb.addSpacing(10); fb.addWidget(v_sep())
        fb.addWidget(tool_group(T('Project'), [b_n, b_o, b_s, b_more])); fb.addWidget(v_sep())
        fb.addWidget(tool_group(T('Edit'), [self.b_undo, self.b_redo], 4)); fb.addWidget(v_sep())
        fb.addWidget(tool_group(T('Excel'), [b_i, b_e, b_w])); fb.addWidget(v_sep())
        fb.addWidget(tool_group(T('Template library'), [b_add, b_del])); fb.addWidget(v_sep())
        fb.addWidget(tool_group(T('Bays'), [self.sp_b]))
        fb.addStretch(); fb.addWidget(tool_group(T('Output'), [self.b_ui, b_cal, self.cmb_paper, b_prv]))
        ml.addWidget(top); self._top = top

        # ── Body ────────────────────────────────────────────────
        body = QWidget(); bl = QVBoxLayout(body); bl.setContentsMargins(18, 8, 18, 12)
        self.tw = QTabWidget(); self.tw.setDocumentMode(True); self.tw.tabBar().setDrawBase(False)
        bl.addWidget(self.tw); ml.addWidget(body, 1)

        # ── Status bar ──────────────────────────────────────────
        self.lbl_status = QLabel(); self.lbl_lib = QLabel()
        sb = QStatusBar(); sb.setSizeGripEnabled(False); self.setStatusBar(sb)
        sb.addWidget(self.lbl_status, 1); sb.addPermanentWidget(self.lbl_lib)

        self.bays = []; self.upd_bays(1)
        self.tw.currentChanged.connect(lambda _: self.update_status())

        # ⌨ window-level shortcuts (one per window → no clash between bays; Merge/Split go to the active bay)
        def on_tab(name):
            t = self.tw.currentWidget()
            if t: getattr(t, name)()
        for seq, fn in (('Ctrl+N', self.nw_p), ('Ctrl+O', self.op_p), ('Ctrl+S', self.sv_p), ('Ctrl+Shift+S', self.sv_as), ('Ctrl+P', self.prv),
                        ('Ctrl+L', lambda: on_tab('fill')), ('Ctrl+A', lambda: on_tab('select_row')),
                        ('Ctrl+F', lambda: on_tab('open_find')), ('Ctrl+M', lambda: on_tab('mrg')), ('Ctrl+Shift+M', lambda: on_tab('splt')),
                        ('Ctrl+Z', self.undo), ('Ctrl+Y', self.redo), ('Ctrl+Shift+Z', self.redo), ('Ctrl+W', self.wiring),
                        ('Ctrl++', lambda: on_tab('zoom_in')), ('Ctrl+=', lambda: on_tab('zoom_in')), ('Ctrl+-', lambda: on_tab('zoom_out')),
                        ('Ctrl+0', lambda: on_tab('zoom_fit'))):
            QShortcut(QKeySequence(seq), self, fn)
        self.sp_b.findChild(QLineEdit).installEventFilter(self)
        self.reset_history()
        self.update_status()

    def showEvent(self, e):
        super().showEvent(e)
        if self._bar_full is None:                                   # measured once, with the final fonts and all captions in place
            self._bar_full = self._top.layout().minimumSize().width()
            for b, text in self._bar.items():
                w = b.sizeHint().width(); b.setText(text.split()[0]); self._bar_save[b] = w - b.sizeHint().width(); b.setText(text)
            self._fit_bar()

    def resizeEvent(self, e):
        super().resizeEvent(e); self._fit_bar()

    def _fit_bar(self):
        """Narrow window: as many buttons as needed show only their icon (the tooltips stay), so nothing is cut off."""
        if self._bar_full is None: return
        over = self._bar_full - self.width()
        for b, text in self._bar.items():
            b.setText(text.split()[0] if over > 0 else text)
            if over > 0: over -= self._bar_save[b]
        for g in (*self._top.findChildren(QWidget, options=Qt.FindDirectChildrenOnly), self._top):          # new sizes now, not one step later
            if g.layout(): QApplication.sendPostedEvents(g, QEvent.LayoutRequest); g.layout().activate()

    # ── Undo / redo ─────────────────────────────────────────────
    def _snapshot(self):
        lists = [a for _, a in self.PROJECT_LIST_KEYS]; old = self._hist[self._pos] if self._hist else ()
        new = [tuple(tuple(v) if isinstance(v := getattr(t.canvas, a), list) else v for a in (*self.BAY_ATTRS, *lists)) for t in self.bays]
        return tuple(old[i] if i < len(old) and old[i] == b else b for i, b in enumerate(new))     # unchanged bays share memory

    def reset_history(self):
        self._hist, self._pos, self._tag = [], 0, ''; self._hist = [self._snapshot()]; self._undo_buttons(); self.set_file(None)

    # ── Project file, title, recovery ───────────────────────────
    def set_file(self, path):
        """The project now equals this file (None = new project without a file)."""
        self.path = os.path.abspath(path) if path else None; self._saved = self._hist[self._pos]; self._auto.stop(); self.drop_recovery(); self.show_title()
        if path:
            st = _settings(); r = [x for x in self.recent() if os.path.normcase(x) != os.path.normcase(self.path)]; st.setValue('files/recent', json.dumps([self.path] + r[:7]))

    def recent(self):
        try: r = json.loads(_settings().value('files/recent', '[]') or '[]')
        except (TypeError, ValueError): r = []
        return [x for x in r if isinstance(x, str)] if isinstance(r, list) else []

    def is_dirty(self):
        return self._snapshot() != self._saved

    def show_title(self):
        name = os.path.basename(self.path) if self.path else (T('Untitled') if self.is_dirty() else '')
        self.setWindowTitle((f"{name}{' *' if self.is_dirty() else ''}  –  " if name else '') + f'{APP_NAME} {VERSION_TEXT}')

    def ask_save(self, title, text):
        """True = go on. Asks only when something was changed since the last save."""
        if not self.is_dirty(): return True
        r = QMessageBox.question(self, title, text, QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel)
        return bool(self.sv_p()) if r == QMessageBox.Save else r == QMessageBox.Discard

    def project_menu(self):
        m = QMenu(self); m.addAction(T('Save as…\tCtrl+Shift+S'), self.sv_as); m.addSeparator(); found = [f for f in self.recent() if os.path.isfile(f)]
        for f in found: m.addAction(os.path.basename(f), lambda f=f: self.op_p(f)).setToolTip(f)
        if not found: m.addAction(T('No recent projects')).setEnabled(False)
        m.setToolTipsVisible(True); m.exec(self.b_more.mapToGlobal(self.b_more.rect().bottomLeft()))

    def _recovery_dir(self): return os.path.join(_user_data_dir(), 'Recovery')

    def autosave(self):
        """Copy of unsaved work, a few seconds after the last change. The lock file tells a crashed program from one that is still running."""
        if not self.is_dirty(): return
        try:
            if self._lock is None:
                os.makedirs(self._recovery_dir(), exist_ok=True); base = os.path.join(self._recovery_dir(), f'{os.getpid()}_{id(self):x}')
                self._lock = QLockFile(base + '.lock'); self._lock.setStaleLockTime(0); self._lock.tryLock(0); self._rec = base + '.jackstrip'
            write_json(self._rec, {**self.project_data(), 'recovered_from': self.path or ''})
        except OSError: pass                                        # never disturb the work because of the safety copy

    def drop_recovery(self):
        if self._lock is None: return
        try: os.remove(self._rec)
        except OSError: pass
        self._lock.unlock(); self._lock = None

    def offer_recovery(self):
        """At start: work of a program that did not close normally."""
        try: files = sorted((f for f in os.listdir(self._recovery_dir()) if f.endswith('.jackstrip')), key=lambda f: -os.path.getmtime(os.path.join(self._recovery_dir(), f)))
        except OSError: return
        for f in files:
            f = os.path.join(self._recovery_dir(), f); lock = QLockFile(f[:-len('.jackstrip')] + '.lock'); lock.setStaleLockTime(0)
            if not lock.tryLock(0): continue                        # belongs to a JackStrip that is still open
            try:
                with open(f, encoding='utf-8') as h: src = json.load(h).get('recovered_from') or ''
            except (OSError, ValueError, AttributeError): src = None
            when = datetime.datetime.fromtimestamp(os.path.getmtime(f)).strftime('%d-%m-%Y %H:%M'); done = src is None
            if not done:
                r = QMessageBox.question(self, T('Recover unsaved work'), T('JackStrip did not close normally. Unsaved work from {0} was found:\n{1}\n\nOpen it now? "No" deletes this copy; your saved project file is not changed either way.', when, src or T("a project that was never saved")), QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel, QMessageBox.Yes)
                done = r == QMessageBox.No
                if r == QMessageBox.Yes and self.load_project(f):
                    self.path = src or None; self._saved = None; self.autosave(); self.show_title(); done = self._lock is not None and os.path.isfile(self._rec)      # stays unsaved until the user saves it
            if done:
                try: os.remove(f)
                except OSError: pass
            lock.unlock()
            if self._saved is None: break

    def checkpoint(self, tag=''):
        """Record the project after a change. The same non-empty tag again replaces the last step (typing, size arrows)."""
        if not self._hist: return
        now = self._snapshot()
        if now == self._hist[self._pos]: return
        self._auto.start()
        joined = bool(tag) and tag == self._tag and self._pos > 0
        del self._hist[self._pos + (0 if joined else 1):]
        self._hist.append(now); del self._hist[:-self.UNDO_STEPS - 1]
        self._pos, self._tag = len(self._hist) - 1, tag; self._undo_buttons(); self.show_title()

    def _undo_buttons(self):
        self.b_undo.setEnabled(self._pos > 0); self.b_redo.setEnabled(self._pos < len(self._hist) - 1)

    def take_back(self, before):
        """A failed Open or Import: back to the project as it was, so that Save cannot overwrite it with half of another one."""
        self.checkpoint()
        if self._hist[self._pos] is not before: self.undo(); del self._hist[self._pos + 1:]; self._undo_buttons(); self.show_title()

    def undo(self): self._go(-1)
    def redo(self): self._go(1)

    def ui_menu(self):
        m = QMenu(self); st = _settings(); now = (st.value('ui/language', 'en'), st.value('ui/theme', 'dark'))
        for title, key, items, cur in ((T('Language'), 'ui/language', LANGUAGES, now[0]), (T('Theme'), 'ui/theme', {k: T(v) for k, v in THEMES.items()}, now[1])):
            m.addSection(title); a = m.addAction(title); a.setEnabled(False)
            for k, name in items.items():
                a = m.addAction(name, lambda key=key, k=k: self.set_ui(key, k)); a.setCheckable(True); a.setChecked(k == cur)
        m.exec(self.b_ui.mapToGlobal(self.b_ui.rect().bottomLeft()))

    def set_ui(self, key, value):
        """Another language or theme, at once: a new window takes over the open project with its undo history."""
        st = _settings()
        if st.value(key) == value: return None
        self.checkpoint(); st.setValue(key, value); st.sync(); app = QApplication.instance(); apply_theme(app)
        w = JackStripApp(); w._hist, w._pos, w.path, w._saved, w._lock, w._rec = self._hist, self._pos, self.path, self._saved, self._lock, getattr(self, '_rec', '')
        w._show_state(w._hist[w._pos]); w._undo_buttons(); w.show_title(); w.update_status(); w.tw.setCurrentIndex(self.tw.currentIndex())
        w.setGeometry(self.geometry()); app._window = w                          # keep a reference: the first window belongs to the start code
        w.showMaximized() if self.isMaximized() else w.show()
        self._auto.stop(); self._lock = None; self._gone = True; self.hide(); self.deleteLater()
        if w.is_dirty(): w._auto.start()
        return w

    def _go(self, step):
        self.checkpoint()                                           # nothing may be lost, whatever changed the bays
        if not 0 <= self._pos + step < len(self._hist): return
        now = self._hist[self._pos]; self._pos += step; self._tag = ''; want = self._hist[self._pos]
        shown = self._show_state(want, now)
        if shown is not None: self.tw.setCurrentIndex(shown)
        self._undo_buttons(); self.update_status(); self._auto.start(); self.show_title()

    def _show_state(self, want, now=()):
        """Put a snapshot into the bays; bays equal to `now` are left alone. Returns the first changed bay."""
        if len(want) != len(self.bays):
            self.sp_b.blockSignals(True); self.upd_bays(len(want)); self.sp_b.setValue(len(want)); self.sp_b.blockSignals(False)
        attrs = (*self.BAY_ATTRS, *(a for _, a in self.PROJECT_LIST_KEYS)); shown = None
        for i, (t, b) in enumerate(zip(self.bays, want)):
            if i < len(now) and now[i] == b: continue
            c = t.canvas; shown = i if shown is None else shown
            for a, v in zip(attrs, b): setattr(c, a, list(v) if isinstance(v, tuple) else v)
            c.normalize()
            for k, sel in c.sel.items():                            # keep the selection where the label still exists
                sp = getattr(c, f'{k[0].upper()}_l{k[1]}_sp'); sel.intersection_update([j for j in range(c.ports_count) if sp[j] > 0] if ROWS.index(k[0].upper()) < c.rows_count else [])
            t.set_model_text(c.panel_model); t.sync_toolbar(); c.update()
        return shown

    def eventFilter(self, obj, e):
        """Text fields have an undo of their own that knows nothing about the labels: Ctrl+Z / Ctrl+Y always go to the project."""
        if e.type() in (QEvent.ShortcutOverride, QEvent.KeyPress) and isinstance(obj, QLineEdit) and (e.matches(QKeySequence.Undo) or e.matches(QKeySequence.Redo)):
            if e.type() == QEvent.KeyPress: (self.undo if e.matches(QKeySequence.Undo) else self.redo)()
            else: e.ignore()
            return True
        t = self.tw.currentWidget() if hasattr(self, 'tw') else None
        if t is not None and obj is t.edit_txt and e.type() in (QEvent.ShortcutOverride, QEvent.KeyPress):
            press = e.type() == QEvent.KeyPress; k = e.key(); many = sum(map(len, t.canvas.sel.values())) > 1; clip = QApplication.clipboard().text() if e.matches(QKeySequence.Paste) else ''
            if k in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Up, Qt.Key_Down):
                if press: t.move(-1 if e.modifiers() & Qt.ShiftModifier else 1) if k in (Qt.Key_Return, Qt.Key_Enter) else t.move_line(1 if k == Qt.Key_Down else -1)
                return press
            if e.matches(QKeySequence.Copy) and many and not obj.hasSelectedText():
                if press: t.copy_labels()
                else: e.accept()
                return True
            if clip and ('\t' in clip or '\n' in clip.rstrip('\r\n')):
                if press: t.paste_labels(clip)
                else: e.accept()
                return True
            if clip and clip != clip.rstrip('\r\n'):                 # one Excel cell: without its line end
                if press: obj.insert(clip.rstrip('\r\n'))
                else: e.accept()
                return True
            if e.matches(QKeySequence.SelectAll):                    # the field has only one label's text; Ctrl+A means the row
                if press: t.select_row()
                else: e.ignore()
                return True
        return super().eventFilter(obj, e)

    def wiring(self):
        d = WiringDialog(self)
        if d.exec() == QDialog.Accepted: d.store(); self.checkpoint()

    def calibrate(self):
        CalibrationDialog(self).exec()
        self.update_status()

    def update_status(self):
        t = self.tw.currentWidget()
        self.lbl_status.setText(t.status_text() if t else '')
        dflt = QPrinterInfo.defaultPrinterName()
        cal = get_calibration(dflt) if dflt else None
        if not dflt: cal_txt = T('🖨 no printer')
        elif any(k in dflt.lower() for k in ('pdf', 'xps', 'onenote', 'fax')): cal_txt = T('🖨 {0}: file output, exact 1:1', dflt)
        else: cal_txt = T('🖨 {0}: calibrated ✓', dflt) if cal else T('🖨 {0}: not calibrated (📐 Calibrate)', dflt)
        self.lbl_lib.setText(T('{0}   ·   Paper {1} landscape   ·   Template library: {2} models', cal_txt, get_paper(), len(self.library)))
        self.lbl_lib.setToolTip(T('Custom templates file: ') + (LIBRARY_PATH_USED or os.path.join(app_dir(), ENCRYPTED_DB_FILE) + T(' (not created yet)')))

    def closeEvent(self, event: QCloseEvent):
        if self.ask_save(T('Confirm Exit'), T('Do you want to save changes before exiting?')): self._auto.stop(); self.drop_recovery(); event.accept()
        else: event.ignore()

    def upd_bays(self, c):
        while len(self.bays) < c:
            t = SingleBayTab(len(self.bays)+1, self.library); t.statusChanged.connect(self.update_status); t.edited.connect(self.checkpoint)
            for e in (t.edit_txt, t.s_sp.findChild(QLineEdit), t.f_cb.lineEdit()): e.installEventFilter(self)
            self.bays.append(t); self.tw.addTab(t, T('  Bay {0:02d}  ', len(self.bays)))
        while len(self.bays) > c:
            self.tw.removeTab(len(self.bays)-1); w = self.bays.pop(); w.deleteLater()   # free the widget (was leaking)

    def reset_bays(self, count):
        """Destroy all bays and create `count` fresh ones (used by New / Open / Import)."""
        count = max(1, min(int(count), MAX_BAYS))
        self.sp_b.blockSignals(True); self.upd_bays(0)
        self.sp_b.setValue(count); self.sp_b.blockSignals(False)
        self.upd_bays(count)

    def nw_p(self): 
        if not self.ask_save(T('New Project'), T('Save current project before creating a new one?')): return
        self.reset_bays(1); self.reset_history()

    def add_tmpl(self):
        d = AddTemplateDialog(self, self.library)
        if d.exec() == QDialog.Accepted:
            n, dt = d.get_template_data()
            self.library[n] = dt; save_library(self.library)
            for t in self.bays: t.combo_refresh()
            self.update_status()
            tab = self.tw.currentWidget()
            if tab is not None and QMessageBox.question(
                    self, T('Panel saved'), T('"{0}" is in your library.\n\nUse it for {1} now? The label texts are kept.', n, self.tw.tabText(self.tw.currentIndex())),
                    QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes) == QMessageBox.Yes:
                tab.use_panel(n)

    def del_tmpl(self):
        tab = self.tw.currentWidget()          # 🛡️ the bay the user is looking at, not always Bay 01
        if tab is None: return
        curr_model = tab.cmb_mod.currentText()
        if curr_model in DEFAULT_TEMPLATES:
            QMessageBox.warning(self, T('Warning'), T('Cannot delete default system templates!'))
            return
        if curr_model not in self.library:
            QMessageBox.information(self, T('Not in library'),
                T('"{0}" exists only inside this project (imported or already deleted), so there is nothing to delete from the template library.', curr_model))
            return

        reply = QMessageBox.question(self, T('Confirm Delete'), T('Are you sure you want to delete template "{0}"?', curr_model), QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            if curr_model in self.library:
                del self.library[curr_model]
                save_library(self.library)
                for t in self.bays: t.combo_refresh()
                self.update_status()
                QMessageBox.information(self, T('Success'), T('Template deleted successfully!'))

    def project_data(self):
        d = {'app': 'JackStrip', 'version': APP_VERSION.lstrip('V'), 'bays': []}
        for t in self.bays:
            c = t.canvas
            d['bays'].append({
                'mod': c.panel_model, 'cat': c.category, 'pc': c.ports_count, 'rc': c.rows_count,
                'lw': c.label_width, 'lh': c.label_height, 'sp': c.spacing, 
                'cg': c.center_gap, 'sm': c.side_margin, 'tl': c.total_length,
                'mr': c.right_margin, 'jx': c.jack_x,
                'conf': c.confidence, 'src': c.conf_source,
                **{key: getattr(c, attr) for key, attr in self.PROJECT_LIST_KEYS},
            })
        return d

    def sv_p(self):
        """Save to the project's own file; the first time, ask for a name."""
        return self._save_to(self.path) if self.path else self.sv_as()

    def sv_as(self):
        start = self.path or os.path.join(os.path.dirname(self.recent()[0]) if self.recent() else '', '')
        fp, _ = QFileDialog.getSaveFileName(self, T('Save'), start, 'JackStrip project (*.jackstrip)')
        return self._save_to(fp) if fp else False

    def _save_to(self, fp):
        try: write_json(fp, self.project_data())
        except OSError as e:
            QMessageBox.critical(self, T('Not saved'), T('The project could not be saved:\n{0}\n\nChoose another place with Save as (Ctrl+Shift+S).', e)); return False
        self.checkpoint(); self._tag = ''; self.set_file(fp); self.statusBar().showMessage(T('Saved: {0}', fp), 5000)
        return True

    def op_p(self, fp=None):
        if not self.ask_save(T('Open Project'), T('Save current project before opening another?')): return
        if not fp: fp, _ = QFileDialog.getOpenFileName(self, T('Open'), os.path.dirname(self.path or (self.recent() or [''])[0]), 'JackStrip project (*.jackstrip);;All files (*)')
        if fp and self.load_project(fp): self.set_file(fp); self.statusBar().showMessage(T('Opened: {0}', fp), 5000)

    def load_project(self, fp):
        """Read a project file into fresh bays. If it cannot be read, the open project stays as it was and the result is False."""
        self.checkpoint(); before = self._hist[self._pos]
        try:
            with open(fp, 'r', encoding='utf-8') as f: d = json.load(f)
            bd = d.get('bays', [])
            if not isinstance(bd, list) or not bd:
                raise ValueError(T('The file contains no bays.'))
            skipped = max(0, len(bd) - MAX_BAYS); bd = bd[:MAX_BAYS]   # 🛡️ >20 bays used to raise IndexError

            self.reset_bays(len(bd))

            for i, x in enumerate(bd):
                t = self.bays[i]; c = t.canvas
                c.panel_model = safe_str(x.get('mod'), c.panel_model)
                c.category = panel_category(safe_str(x.get('cat'), 'Audio'), c.panel_model)
                c.ports_count = min(safe_int(x.get('pc'), 48), MAX_PORTS)
                c.rows_count = min(max(safe_int(x.get('rc'), 2), 1), len(ROWS))

                c.label_width = safe_float(x.get('lw'), 8.46)
                c.label_height = safe_float(x.get('lh'), 8.0)
                c.spacing = safe_float(x.get('sp'), 8.5)
                c.center_gap = safe_float(x.get('cg'), 15.0)
                c.side_margin = safe_float(x.get('sm'), 10.0)
                c.total_length = safe_float(x.get('tl'), 438.0)
                c.right_margin = safe_float(x.get('mr'), c.side_margin)          # not in files before V9.11
                c.jack_x = clean_jack_x(x.get('jx'), c.ports_count, c.total_length)
                if x.get('conf') in CONF_LEVELS:
                    c.confidence, c.conf_source = x['conf'], safe_str(x.get('src'), '')
                else:                                        # older files: compare with the library template
                    c.confidence, c.conf_source = derive_confidence(c, self.library)

                if x.get('jx') and not c.jack_x: c.confidence, c.conf_source = 'modified', ''   # damaged position list

                # 🛡️ every per-port list is padded/trimmed to 96 so short or hand-edited files can't crash
                for key, attr in self.PROJECT_LIST_KEYS:
                    setattr(c, attr, fit_list(x.get(key, getattr(c, attr)), self._list_default(attr)))

                c.clear_selection(); c.normalize()
                t.set_model_text(c.panel_model)   # 🛡️ combo now shows the loaded model
                t.sync_toolbar(); c.update()
            self.reset_history()
            if skipped:
                QMessageBox.warning(self, T('Bays skipped'), T('{0} bay(s) beyond the {1}-bay limit were not loaded.', skipped, MAX_BAYS))
            return True
        except Exception as e:
            self.take_back(before)
            QMessageBox.critical(self, T('Error'), T('Failed to load project:\n{0}', str(e))); return False

    def exp_x(self):
        if not self.bays: return
        fp, _ = QFileDialog.getSaveFileName(self, T('Export Excel'), 'JackStrip_Bays.xlsx', 'Excel Files (*.xlsx)')
        if not fp: return
        try:
            pd = _pd()
            with pd.ExcelWriter(fp, engine='openpyxl') as w:
                for i, t in enumerate(self.bays):
                    c = t.canvas
                    n = c.ports_count; d = {'Port #': [f'J{j+1:02d}' for j in range(n)]}
                    for R in ROWS[:c.rows_count]:
                        d[f'{R} Mode (1/2)'] = getattr(c, f'{R}_mod')[:n]; d[f'{R} Color'] = getattr(c, f'{R}_col')[:n]
                        for L in ('1', '2'):
                            for col, a in (('Txt', 'txt'), ('Spn', 'sp'), ('Fnt', 'fn'), ('Sz', 'sz'), ('Bld', 'bd'), ('Itl', 'it')):
                                d[f'{R} L{L} {col}'] = getattr(c, f'{R}_l{L}_{a}')[:n]
                        for k, _, title in WIRING: d[f'{R} {title}'] = getattr(c, f'{R}_w_{k}')[:n]
                    pd.DataFrame(d).to_excel(w, sheet_name=f'PB_{i+1:02d}', index=False)
                    p_d = {'Parameter': ['Bay ID', 'Model', 'Category', 'Ports', 'Rows', 'L_W', 'L_H', 'Pitch', 'Gap', 'Margin', 'Length', 'Confidence', 'Source', 'Right margin', 'Jack positions'],
                           'Value': [c.bay_id, c.panel_model, c.category, c.ports_count, c.rows_count, c.label_width, c.label_height, c.spacing, c.center_gap, c.side_margin, c.total_length, c.confidence, c.conf_source,
                                     c.right_margin, '; '.join(f'{v:g}' for v in c.jack_x) if c.jack_x else '']}
                    pd.DataFrame(p_d).to_excel(w, sheet_name=f'Params_{i+1:02d}', index=False)
            QMessageBox.information(self, T('Success'), T('Exported!'))
        except Exception as e: QMessageBox.critical(self, T('Error'), str(e))

    def imp_x(self):
        if not self.ask_save(T('Import Excel'), T('Importing replaces the current project. Save it first?')): return
        fp, _ = QFileDialog.getOpenFileName(self, T('Import'), '', 'Excel (*.xlsx)')
        if not fp: return
        self.checkpoint(); before = self._hist[self._pos]
        def cell_text(v):
            if _is_blank(v): return ''
            if isinstance(v, float) and v.is_integer(): return str(int(v))   # "12" typed in Excel, not "12.0"
            return str(v)

        try:
            pd = _pd()
            x = pd.ExcelFile(fp)
            ls = [s for s in x.sheet_names if not s.startswith('Params_')]
            if not ls: raise ValueError(T('No bay sheets found in this workbook.'))
            skipped = max(0, len(ls) - MAX_BAYS); ls = ls[:MAX_BAYS]

            self.reset_bays(len(ls))   # 🛡️ start from clean bays — no leftovers from the previous project

            for idx, s in enumerate(ls):
                df = pd.read_excel(x, sheet_name=s, dtype=object); t = self.bays[idx]; c = t.canvas
                # match the params sheet by name (PB_03 → Params_03), fall back to position
                ps = s.replace('PB_', 'Params_', 1) if s.startswith('PB_') else f'Params_{idx+1:02d}'
                if ps in x.sheet_names:
                    pdf = pd.read_excel(x, sheet_name=ps)          # read once (was read twice)
                    p = dict(zip(pdf['Parameter'], pdf['Value']))
                    c.panel_model = safe_str(p.get('Model'), c.panel_model)
                    c.category = panel_category(safe_str(p.get('Category'), c.category), c.panel_model)
                    c.ports_count = min(safe_int(p.get('Ports'), c.ports_count), MAX_PORTS)
                    c.rows_count = min(max(safe_int(p.get('Rows'), c.rows_count), 1), len(ROWS))
                    c.label_width = safe_float(p.get('L_W'), c.label_width)
                    c.label_height = safe_float(p.get('L_H'), c.label_height)
                    c.spacing = safe_float(p.get('Pitch'), c.spacing)
                    c.center_gap = safe_float(p.get('Gap'), c.center_gap)
                    c.side_margin = safe_float(p.get('Margin'), c.side_margin)
                    c.total_length = safe_float(p.get('Length'), c.total_length)
                    c.right_margin = safe_float(p.get('Right margin'), c.side_margin)
                    jx = safe_str(p.get('Jack positions'), '').strip()
                    c.jack_x = clean_jack_x(jx, c.ports_count, c.total_length)
                    lvl = safe_str(p.get('Confidence'), '')
                    if lvl in CONF_LEVELS: c.confidence, c.conf_source = lvl, safe_str(p.get('Source'), '')
                    else: c.confidence, c.conf_source = derive_confidence(c, self.library)
                    if jx and not c.jack_x: c.confidence, c.conf_source = 'modified', ''   # ports / list edited in Excel

                rows = list(ROWS[:c.rows_count])
                for i, r in df.iterrows():
                    if i >= MAX_PORTS: break
                    for R in rows:
                        g = lambda col: r.get(f'{R} {col}')
                        getattr(c, f'{R}_mod')[i] = 1 if safe_int(g('Mode (1/2)'), 2) == 1 else 2
                        getattr(c, f'{R}_col')[i] = safe_str(g('Color'), self._list_default(f'{R}_col'))
                        for L in ('1', '2'):
                            pre = f'{R}_l{L}_'
                            getattr(c, pre + 'txt')[i] = cell_text(g(f'L{L} Txt'))
                            getattr(c, pre + 'sp')[i] = safe_int(g(f'L{L} Spn'), 1)
                            getattr(c, pre + 'fn')[i] = safe_str(g(f'L{L} Fnt'), 'Segoe UI')
                            getattr(c, pre + 'sz')[i] = max(0, safe_int(g(f'L{L} Sz'), 0))
                            getattr(c, pre + 'bd')[i] = safe_bool(g(f'L{L} Bld'), L == '1')
                            getattr(c, pre + 'it')[i] = safe_bool(g(f'L{L} Itl'), False)
                        for k, _, title in WIRING: getattr(c, f'{R}_w_{k}')[i] = cell_text(g(title))

                c.clear_selection(); c.normalize()
                t.set_model_text(c.panel_model); t.sync_toolbar(); c.update()
            self.path = None; self.checkpoint(); self.show_title()              # Save must not overwrite the project that was open before
            if skipped:
                QMessageBox.warning(self, T('Sheets skipped'), T('{0} sheet(s) beyond the {1}-bay limit were not imported.', skipped, MAX_BAYS))
            QMessageBox.information(self, T('Success'), T('Imported!'))
        except Exception as e: self.take_back(before); QMessageBox.critical(self, T('Error'), str(e))

    def untrusted_bays(self):
        return [t.canvas for t in self.bays if t.canvas.confidence not in TRUSTED_LEVELS]

    def prv(self):
        if not self.bays: return
        weak = self.untrusted_bays()
        if weak:
            lines = '\n'.join(f'• {c.bay_id}: {c.panel_model} ({conf_label(c.confidence)})' for c in weak[:12])
            more = '\n' + T('… and {0} more', len(weak) - 12) if len(weak) > 12 else ''
            r = QMessageBox.question(self, T('Unverified dimensions'),
                T('{0} bay(s) use dimensions that are not manufacturer data or a recorded measurement:\n\n{1}{2}\n\nLabels may not line up. Print a single test strip first, or confirm the dimensions in ⚙ Adjust (Data confidence = Measured).\n\nContinue to print preview?', len(weak), lines, more),
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if r != QMessageBox.Yes: return
        ptr = make_print_printer(self.cmb_paper.currentText())

        pd_d = QPrintPreviewDialog(ptr, self)
        pd_d.setWindowFlags(Qt.Window | Qt.WindowMaximizeButtonHint | Qt.WindowCloseButtonHint)
        pd_d.resize(1000, 700)
        pd_d.paintRequested.connect(self.r_pr)
        self._prv_dlg = pd_d; self._overflow_warned = False
        pd_d.exec()
        self._prv_dlg = None

    def r_pr(self, ptr):
        ptr_p = QPainter(ptr); ptr_p.setLayoutDirection(Qt.LeftToRight)      # print the same in every interface language
        cal_sx, cal_sy, cal_status = calibration_for(ptr)       # 📐 per-printer correction (1.0 for PDF)
        mx, my = ptr.logicalDpiX() / 25.4 * cal_sx, ptr.logicalDpiY() / 25.4 * cal_sy
        pw, ph = ptr.pageRect(QPrinter.DevicePixel).width(), ptr.pageRect(QPrinter.DevicePixel).height()
        pw_mm = pw / mx
        dev = ptr_p.device()
        self._last_calibration = (cal_sx, cal_sy, cal_status)
        overflow = []          # 🛡️ labels whose text cannot fit — reported to the user, never silently clipped

        yc = 10 * my

        # 🖼️ اللوجو المدمج في رأس ورقة الطباعة (لا يحتاج ملف icon.ico)
        ptr_p.setRenderHint(QPainter.SmoothPixmapTransform)
        lp = logo_pixmap()
        ptr_p.drawPixmap(QRectF(10*mx, yc - 4*my, 8*mx, 8*my), lp, QRectF(lp.rect()))

        ptr_p.setPen(QPen(QColor('#000000'), 0.4 * mx, Qt.SolidLine, Qt.FlatCap))   # 0.4 mm, flat ends keep the length exact
        ptr_p.drawLine(QPointF(20*mx, yc), QPointF(120*mx, yc))      # exactly 100 mm
        f_calib = QFont(UI_FONT); f_calib.setPixelSize(int(3*my)); ptr_p.setFont(f_calib)
        ptr_p.drawText(int(125*mx), int(yc - 1*my), "<- 100 mm CHECK LINE · print at ACTUAL SIZE (100 %)")
        f_cs = QFont(UI_FONT); f_cs.setPixelSize(int(2.4*my)); ptr_p.setFont(f_cs)
        ptr_p.drawText(int(125*mx), int(yc + 3*my), cal_status)
        yc += 15 * my

        def make_font(fam, sz, bold, italic, text, rect, max_mm, tag, my=my):
            f = QFont(fam); f.setBold(bold); f.setItalic(italic)
            if sz > 0:
                f.setPixelSize(max(1, round(float(sz) / 72.0 * 25.4 * my)))   # true points, incl. printer calibration
                fm = QFontMetricsF(f, dev)
                if fm.horizontalAdvance(text) > rect.width() * 0.98 or fm.height() > rect.height() * 1.02:
                    overflow.append(tag)
            else:
                px, over = fit_pixel_size(f, text, rect, max_mm * my, 1.0 * my, dev)   # width AND height
                f.setPixelSize(px)
                if over: overflow.append(tag)
            return f

        def head_of(sp, i):
            """Head index of the label covering cell i (handles a merge that continues from the previous part)."""
            m = i
            while m > 0 and sp[m] == 0: m -= 1
            return m

        for b_i, tb in enumerate(self.bays):
            c = tb.canvas
            n = c.ports_count; mid = n // 2
            wm = c.strip_mm()
            lh = c.label_height

            ptr_p.save()

            if wm > pw_mm - 10 and not diagonal_fit(wm, c.rows_count, lh, pw_mm - 10, ph / my - 20):
                pts = [(0, mid, "(Left)"), (mid, n, "(Right)")]
            else:
                pts = [(0, n, "")]

            # real height of one printed part: title + rows*(label+15) + spacing  (🛡️ was under-estimated)
            part_h = (5 + c.rows_count * (lh + 15) + 10) * my
            dy = yc

            def draw_part(ps, pe, pti, sx, dy, mx, my):
                """Draw one printed part (title, strip rows, jack guides) with its top-left at (sx, dy) pixels."""
                off, sw = c.part_mm(ps, pe); sw *= mx

                ptr_p.setPen(QPen(QColor('#000000'), 1))
                f_tit = QFont(UI_FONT); f_tit.setPixelSize(int(3*my)); f_tit.setBold(True); ptr_p.setFont(f_tit)
                ptr_p.drawText(int(sx), int(dy), f'{c.bay_id} {pti}'.strip())
                f_meta = QFont(UI_FONT); f_meta.setPixelSize(int(2.3*my)); ptr_p.setFont(f_meta)
                ptr_p.setPen(QPen(QColor('#555555'), 1))
                ptr_p.drawText(int(sx + 40*mx), int(dy), f'{c.panel_model}   ·   {CONF_LEVELS.get(c.confidence, CONF_LEVELS["estimated"])[1]}')       # printed pages are always English
                ptr_p.setPen(QPen(QColor('#000000'), 1))
                dy += 5 * my

                for r in range(c.rows_count):
                    R = ROWS[r]
                    mod = getattr(c, f'{R}_mod'); col = getattr(c, f'{R}_col')
                    lines = {L: tuple(getattr(c, f'{R}_l{L}_{k}') for k in ('txt', 'sp', 'fn', 'sz', 'bd', 'it')) for L in (1, 2)}

                    ptr_p.setPen(QPen(QColor('#000000'), 1, Qt.DashLine)); ptr_p.drawRect(QRectF(sx, dy, sw, lh * my))

                    # jacks + numbers
                    f_num = QFont(UI_FONT); f_num.setPixelSize(int(2*my))
                    for i in range(ps, pe):
                        jx = sx + (c.jack_mm(i) - off) * mx
                        sy = dy + (lh * my) + (4 * my) if r == 0 or c.rows_count == 3 else dy - (6 * my)
                        ptr_p.setPen(QPen(QColor('#000000'), 1)); ptr_p.setBrush(Qt.NoBrush)
                        ptr_p.drawEllipse(QPointF(jx, sy), 2.5 * mx, 2.5 * my)
                        ptr_p.setFont(f_num)
                        ptr_p.drawText(QRectF(jx - 3*mx, sy - 2.5*my, 6*mx, 5*my), Qt.AlignCenter, str(i+1))
                        if r == 0 and c.rows_count == 2:
                            ary = dy + (lh * my) + (10 * my); ptr_p.drawLine(QPointF(jx, ary + my), QPointF(jx, ary + 4*my))

                    # labels
                    for L in (1, 2):
                        txt, sp, fn, sz, bd, it = lines[L]
                        i = ps
                        while i < pe:
                            h = head_of(sp, i) if sp[i] == 0 else i
                            if sp[h] < 1: i += 1; continue
                            last = min(h + sp[h] - 1, pe - 1)          # clip a merge at the part boundary
                            is2 = (mod[h] == 2)
                            if L == 2 and not is2: i = last + 1; continue

                            e0, e1 = c.label_edges(i, last)
                            slx, ew = sx + (e0 - off) * mx, (e1 - e0) * mx
                            half = (lh - 1.5) / 2
                            dt = txt[h].replace('\n', ' ')
                            tag = f'{c.bay_id} Row {R} L{L} J{h+1:02d}'

                            if L == 1:
                                rr = QRectF(slx, dy, ew, (half + 1.5) * my if is2 else lh * my)
                                tr = QRectF(slx, dy + 1.5*my, ew, half * my if is2 else (lh - 1.5) * my)
                                ptr_p.setPen(QPen(QColor('#000000'), 1)); ptr_p.setBrush(Qt.NoBrush); ptr_p.drawRect(rr)
                                hc = QColor(col[h])
                                if hc.name().upper() not in ('#FFFFFF', '#000000'): ptr_p.fillRect(QRectF(slx, dy, ew, 1.5 * my), hc)
                                max_mm = 3.0
                            else:
                                rr = QRectF(slx, dy + (half + 1.5) * my, ew, half * my)
                                tr = rr
                                ptr_p.setPen(QPen(QColor('#000000'), 1)); ptr_p.setBrush(Qt.NoBrush); ptr_p.drawRect(rr)
                                max_mm = 2.5

                            if dt:   # a merge continued into the right half repeats its text there
                                ptr_p.setFont(make_font(fn[h], sz[h], bd[h], it[h], dt, tr, max_mm, tag, my))
                                ptr_p.setPen(QPen(QColor('#000000'), 1))
                                ptr_p.setClipRect(tr); ptr_p.drawText(tr, Qt.AlignCenter, dt); ptr_p.setClipping(False)
                            i = last + 1

                    dy += (lh * my) + (15 * my)

            m0 = ptr.logicalDpiX() / 25.4                       # uncalibrated px/mm (calibration goes in the transform)
            for ps, pe, pti in pts:
                sw_mm = c.part_mm(ps, pe)[1]
                rot = diagonal_fit(sw_mm, c.rows_count, lh, pw_mm - 10, ph / my - 20) if len(pts) == 1 and sw_mm > pw_mm - 10 else None
                if rot:                                         # 📐 whole strip, rotated to fit the page diagonally
                    ang, (bx0, by0, bw, bh) = rot
                    if dy + bh * my > ph:
                        ptr.newPage(); dy = 10 * my
                    ptr_p.save()
                    ptr_p.translate((pw - bw * mx) / 2 - bx0 * mx, dy - by0 * my)
                    ptr_p.scale(mx / m0, my / m0)               # exact mm in X and Y, incl. printer calibration
                    ptr_p.rotate(-ang)
                    draw_part(ps, pe, f'↗ {ang:g}°', 0.0, 0.0, m0, m0)
                    ptr_p.restore()
                    dy += (bh + 8) * my
                else:
                    sx = max((pw - sw_mm * mx) / 2, 5 * mx)
                    if dy + part_h > ph:
                        ptr.newPage()
                        dy = 10 * my
                    draw_part(ps, pe, pti, sx, dy, mx, my)
                    dy += part_h
            ptr_p.restore()
            yc = dy

        ptr_p.end()
        self._last_print_overflow = sorted(set(overflow))
        if self._last_print_overflow and not getattr(self, '_overflow_warned', True):
            self._overflow_warned = True
            lst = self._last_print_overflow
            msg = '\n'.join(lst[:15]) + ('\n' + T('… and {0} more', len(lst) - 15) if len(lst) > 15 else '')
            QTimer.singleShot(0, lambda: QMessageBox.warning(self._prv_dlg or self, T('Text does not fit'),
                T('{0} label(s) have text too long for the printed label even at the minimum size:\n\n{1}\n\nShorten the text, merge cells, or reduce the manual font size.', len(lst), msg)))

if __name__ == '__main__':
    if sys.platform == 'win32':
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('Ebada.JackStrip.PRO')
        except Exception:
            pass
    QLocale.setDefault(QLocale(QLocale.English, QLocale.UnitedStates))
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    apply_theme(app)
    if '--export-splash' in sys.argv:            # build helper: writes splash.png for the EXE bootloader
        out = sys.argv[sys.argv.index('--export-splash') + 1]
        sys.exit(0 if export_splash_png(out) else 1)
    splash = JackSplash(); splash.show(); app.processEvents()
    close_bootloader_splash()                   # hand over from the EXE's unpack splash to the live one
    splash.step(0.25, 'Loading theme and fonts…')
    splash.step(0.50, 'Loading template library…')
    window = app._window = JackStripApp()
    splash.step(0.90, 'Preparing workspace…')
    window.show()
    splash.finish_when_ready(window)
    def first_steps():                          # after the splash: unsaved work of a crash, else the project that was double-clicked
        window.offer_recovery()
        f = next((a for a in sys.argv[1:] if a.lower().endswith('.jackstrip') and os.path.isfile(a)), None)
        if f and not window.is_dirty(): window.op_p(f)
    wait = QTimer(window); wait.timeout.connect(lambda: None if splash.isVisible() else (wait.stop(), first_steps())); wait.start(200)
    sys.exit(app.exec())