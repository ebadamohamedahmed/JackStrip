"""JackStrip visual identity generator (logo mark, icon, wordmarks, brand sheet)."""
import os, sys
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
from PySide6.QtGui import (QGuiApplication, QImage, QPainter, QColor, QLinearGradient, QRadialGradient,
                           QPen, QFont, QFontMetricsF, QPainterPath)
from PySide6.QtCore import Qt, QRectF, QPointF

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'
os.makedirs(OUT, exist_ok=True)
app = QGuiApplication(sys.argv)

# ── Palette ────────────────────────────────────────────────
INK      = '#0B1220'   # deep background
INK_2    = '#141C2E'
SLATE    = '#1F2937'
STRIP    = '#F8FAFC'   # label-strip white
CELL     = '#CBD5E1'
TEXTBAR  = '#334155'
CYAN     = '#22D3EE'   # Signal Cyan  (primary)
CYAN_D   = '#0891B2'
AMBER    = '#FFC233'   # Tally Amber
RED      = '#EF4444'   # Tally Red
GREEN    = '#22C55E'   # Tally Green
RING     = '#94A3B8'
TALLY    = [CYAN, AMBER, RED, GREEN]
FONT     = 'Inter Display'


def draw_mark(p, x, y, s, detail=True):
    """JackStrip mark: a designation strip (with tally-coloured group bars) above a row of 4 jacks."""
    k = s / 1024.0
    R = lambda a, b, w, h: QRectF(x + a * k, y + b * k, w * k, h * k)
    p.setRenderHint(QPainter.Antialiasing)
    # tile
    g = QLinearGradient(x, y, x, y + s); g.setColorAt(0, QColor(INK_2)); g.setColorAt(1, QColor(INK))
    p.setPen(Qt.NoPen); p.setBrush(g); p.drawRoundedRect(R(0, 0, 1024, 1024), 228 * k, 228 * k)
    p.setPen(QPen(QColor(255, 255, 255, 22), max(1.0, 6 * k))); p.setBrush(Qt.NoBrush)
    p.drawRoundedRect(R(3, 3, 1018, 1018), 225 * k, 225 * k)

    # designation strip (compact = bolder geometry for 16–48 px icons)
    compact = not detail
    sx, sy, sw, sh = (96, 150, 832, 330) if compact else (140, 250, 744, 250)
    path = QPainterPath(); path.addRoundedRect(R(sx, sy, sw, sh), 44 * k, 44 * k)
    p.setPen(Qt.NoPen); p.setBrush(QColor(STRIP)); p.drawPath(path)
    cw = sw / 4.0
    p.save(); p.setClipPath(path)
    for i, c in enumerate(TALLY):                       # coloured group bars (like the app's top colour)
        p.fillRect(R(sx + i * cw, sy, cw + 1, 110 if compact else 62), QColor(c))
    p.restore()
    if detail:
        p.setPen(QPen(QColor(CELL), 10 * k))            # cell dividers
        for i in range(1, 4):
            p.drawLine(QPointF(x + (sx + i * cw) * k, y + (sy + 62) * k), QPointF(x + (sx + i * cw) * k, y + (sy + sh) * k))
        p.setPen(Qt.NoPen); p.setBrush(QColor(TEXTBAR))  # abstract text lines
        for i in range(4):
            cx = sx + i * cw + cw / 2
            p.drawRoundedRect(R(cx - 58, sy + 110, 116, 30), 15 * k, 15 * k)
            p.setBrush(QColor('#64748B')); p.drawRoundedRect(R(cx - 36, sy + 166, 72, 24), 12 * k, 12 * k)
            p.setBrush(QColor(TEXTBAR))

    # jacks (one per strip cell, perfectly aligned = the product promise)
    for i in range(4):
        cx = x + (sx + i * cw + cw / 2) * k; cy = y + (735 if compact else 712) * k
        rg = QRadialGradient(QPointF(cx - 22 * k, cy - 22 * k), 140 * k)
        rg.setColorAt(0, QColor('#E2E8F0')); rg.setColorAt(0.55, QColor(RING)); rg.setColorAt(1, QColor('#475569'))
        ro = 98 if compact else 82
        p.setPen(Qt.NoPen); p.setBrush(rg); p.drawEllipse(QPointF(cx, cy), ro * k, ro * k)
        p.setBrush(QColor(INK)); p.drawEllipse(QPointF(cx, cy), ro * 0.58 * k, ro * 0.58 * k)
        p.setBrush(QColor(CYAN)); p.drawEllipse(QPointF(cx, cy), ro * 0.24 * k, ro * 0.24 * k)
    # alignment guide: thin cyan tick from strip to jacks (only at large sizes)
    if detail:
        p.setPen(QPen(QColor(34, 211, 238, 120), 6 * k, Qt.DashLine))
        for i in range(4):
            cx = x + (sx + i * cw + cw / 2) * k
            p.drawLine(QPointF(cx, y + (sy + sh + 18) * k), QPointF(cx, y + 612 * k))


def mark_image(size, detail=True):
    im = QImage(size, size, QImage.Format_ARGB32); im.fill(Qt.transparent)
    p = QPainter(im); draw_mark(p, 0, 0, size, detail); p.end(); return im


def wordmark(path, dark=True, h=320):
    f = QFont(FONT); f.setPixelSize(int(h * 0.42)); f.setWeight(QFont.ExtraBold); f.setLetterSpacing(QFont.PercentageSpacing, 98)
    fs = QFont(FONT); fs.setPixelSize(int(h * 0.105)); fs.setWeight(QFont.DemiBold); fs.setLetterSpacing(QFont.AbsoluteSpacing, h * 0.012)
    fm = QFontMetricsF(f); w_jack = fm.horizontalAdvance('Jack'); w_strip = fm.horizontalAdvance('Strip')
    pad = h * 0.12; mark = h - 2 * pad; gap = h * 0.14
    W = int(pad + mark + gap + w_jack + w_strip + pad * 1.6)
    im = QImage(W, h, QImage.Format_ARGB32); im.fill(QColor(INK) if dark else QColor('#FFFFFF'))
    p = QPainter(im); p.setRenderHint(QPainter.Antialiasing); p.setRenderHint(QPainter.TextAntialiasing)
    draw_mark(p, pad, pad, mark)
    tx = pad + mark + gap; base = h * 0.60
    p.setFont(f); p.setPen(QColor('#FFFFFF' if dark else INK)); p.drawText(QPointF(tx, base), 'Jack')
    p.setPen(QColor(CYAN if dark else CYAN_D)); p.drawText(QPointF(tx + w_jack, base), 'Strip')
    p.setFont(fs); p.setPen(QColor('#8B97AD' if dark else '#475569'))
    p.drawText(QPointF(tx + 4, h * 0.80), 'PATCHBAY LABEL STUDIO')
    p.end(); im.save(path)
    return im


# ── Outputs ────────────────────────────────────────────────
mark_image(1024).save(f'{OUT}/jackstrip_mark_1024.png')
mark_image(256).save(f'{OUT}/jackstrip_mark_256.png')
wordmark(f'{OUT}/jackstrip_wordmark_dark.png', True)
wordmark(f'{OUT}/jackstrip_wordmark_light.png', False)
# small sizes for the ICO: simplified (no text lines / guides) below 64 px
for s in (16, 20, 24, 32, 40, 48, 64, 128, 256):
    mark_image(s, detail=s >= 64).save(f'{OUT}/ico_{s}.png')

# ── Brand sheet ────────────────────────────────────────────
W, H = 1600, 1000
im = QImage(W, H, QImage.Format_ARGB32); im.fill(QColor('#0E1320'))
p = QPainter(im); p.setRenderHint(QPainter.Antialiasing); p.setRenderHint(QPainter.TextAntialiasing)
def T(txt, x, y, px, wgt=QFont.Normal, col='#E3E8F0', ls=0):
    f = QFont(FONT); f.setPixelSize(px); f.setWeight(wgt)
    if ls: f.setLetterSpacing(QFont.AbsoluteSpacing, ls)
    p.setFont(f); p.setPen(QColor(col)); p.drawText(QPointF(x, y), txt)
T('JACKSTRIP  ·  VISUAL IDENTITY', 60, 70, 18, QFont.DemiBold, '#6B7894', 3)
draw_mark(p, 60, 110, 380)
wm = QImage(f'{OUT}/jackstrip_wordmark_dark.png')
p.drawImage(QRectF(490, 150, wm.width() * 0.95, wm.height() * 0.95), wm)
T('The strip, aligned to the jack.', 500, 520, 30, QFont.Bold, '#FFFFFF')
T('A designation strip with tally-coloured groups, sitting exactly over its jacks:', 500, 560, 20, QFont.Normal, '#AEB8CA')
T('what JackStrip prints, and the precision it promises.', 500, 588, 20, QFont.Normal, '#AEB8CA')
# palette
sw = [('Ink', INK, 'Backgrounds'), ('Slate', SLATE, 'Surfaces'), ('Strip White', STRIP, 'Labels'),
      ('Signal Cyan', CYAN, 'Primary accent'), ('Tally Amber', AMBER, 'Selection / group'),
      ('Tally Red', RED, 'Errors / group'), ('Tally Green', GREEN, 'OK / group')]
T('COLOUR', 60, 660, 16, QFont.DemiBold, '#6B7894', 3)
for i, (n, c, u) in enumerate(sw):
    x = 60 + i * 215
    p.setPen(QPen(QColor(255, 255, 255, 30), 1)); p.setBrush(QColor(c)); p.drawRoundedRect(QRectF(x, 680, 195, 110), 14, 14)
    T(n, x, 820, 18, QFont.Bold, '#FFFFFF'); T(c.upper(), x, 845, 16, QFont.Normal, '#AEB8CA'); T(u, x, 868, 15, QFont.Normal, '#6B7894')
# small-size check
T('APP ICON  ·  16 / 24 / 32 / 48 / 64 px', 60, 925, 16, QFont.DemiBold, '#6B7894', 3)
xx = 520
for s in (16, 24, 32, 48, 64):
    p.drawImage(QPointF(xx, 965 - s), QImage(f'{OUT}/ico_{s}.png')); xx += s + 30
T('Typeface: Inter Display ExtraBold (wordmark) · Segoe UI / Inter (interface)', 900, 950, 16, QFont.Normal, '#6B7894')
p.end(); im.save(f'{OUT}/jackstrip_brand_sheet.png')
print('done')
