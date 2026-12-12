import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, INK, MUT, LINE, TINT,
                  paste_logo, sans, sans_b, sans_sb, black, serif_sb,
                  serif_i, fit_font, wrap_text)

PALE = (225, 236, 246)
PALE2 = (214, 230, 242)
PAL = Palette((255, 255, 255), NAVY, TEAL, INK, MUT, LINE, TINT)

META = {"id": "v33",
        "name": "Stepped blocks: offset stacked blocks left, logo in top block",
        "tags": ["stepped", "blocks", "sidebar", "logo"],
        "palette": PAL.as_dict()}


def _tall(data):
    return (len(data.title_lines) > 3 or len(data.submitted_by_details) > 3
            or len(data.submitted_to_details) > 3)


def _course_card(c, data, X, y, RIGHT):
    d = c.d
    lines = wrap_text(c, data.course_name, sans(48), RIGHT - X - 140)
    h = max(320, 254 + 68 * len(lines))
    d.rounded_rectangle([X, y, RIGHT, y + h], radius=32, fill=TINT)
    d.rectangle([X, y, X + 18, y + h], fill=TEAL)
    c.text(X + 70, y + 48, 'COURSE', sans_b(40), TEAL, spacing=10)
    c.text(X + 70, y + 118, data.course_code,
           fit_font(c, data.course_code, black, 88, RIGHT - X - 140), NAVY)
    yy = y + 238
    for ln in lines:
        c.text(X + 70, yy, ln, sans(48), MUT)
        yy += 68
    return y + h


def _info_cards(c, data, X, y, RIGHT, h_min=520):
    d = c.d
    card_w = (RIGHT - X - 60) // 2
    prepared = []
    for head, name, lines in [
            (data.submitted_by_label, data.submitted_by,
             data.submitted_by_details),
            (data.submitted_to_label, data.submitted_to,
             data.submitted_to_details)]:
        name_lines = wrap_text(c, name, sans_sb(54), card_w - 110)
        detail_lines = []
        for ln in lines:
            detail_lines += wrap_text(c, ln, sans(48), card_w - 110)
        prepared.append((head, name_lines, detail_lines))
    h = max([h_min] + [140 + 72 * len(nl) + 28 + 74 * len(dl) + 40
                       for _, nl, dl in prepared])
    for i, (head, name_lines, detail_lines) in enumerate(prepared):
        x = X + i * (card_w + 60)
        d.rounded_rectangle([x, y, x + card_w, y + h], radius=30,
                            fill=(255, 255, 255), outline=LINE, width=3)
        c.text(x + 55, y + 55, head,
               fit_font(c, head, sans_b, 38, card_w - 110, spacing=6),
               TEAL, spacing=6)
        yy = y + 140
        for ln in name_lines:
            c.text(x + 55, yy, ln, sans_sb(54), INK)
            yy += 72
        yy += 28
        for ln in detail_lines:
            c.text(x + 55, yy, ln, sans(48), MUT)
            yy += 74
    return y + h


def _title_block(c, data, X, y, RIGHT, size=104):
    c.text(X, y, data.eyebrow,
           fit_font(c, data.eyebrow, sans_b, 46, RIGHT - X, spacing=12),
           TEAL, spacing=12)
    y += 125
    sz = size - 12 if len(data.title_lines) > 3 else size
    dy = int(size * 1.28) - (16 if len(data.title_lines) > 3 else 0)
    for line in data.title_lines:
        c.text(X, y, line, fit_font(c, line, black, sz, RIGHT - X), INK)
        y += dy
    return y


def render(data):
    tall = _tall(data)
    c = Canvas(PAL.bg)
    d = c.d
    # stepped rounded blocks down the left edge, decreasing width / alternating tints
    blocks = [(0, 0, 760, 820, TINT), (0, 860, 620, 1500, PALE),
              (0, 1540, 500, 2140, (220, 234, 244)), (0, 2180, 390, 2780, PALE2),
              (0, 2820, 300, H, NAVY)]
    for x0, y0, x1, y1, col in blocks:
        d.rounded_rectangle([x0 - 60, y0, x1, y1], radius=44, fill=col)
    # teal edge accents on each step
    for x0, y0, x1, y1, col in blocks[:-1]:
        d.line([x1, y0 + 50, x1, y1 - 50], fill=TEAL, width=6)
    # logo in top block on white badge
    d.rounded_rectangle([70, 110, 680, 720], radius=36, fill=(255, 255, 255))
    paste_logo(c.img, 375, 155, 500)
    c.refresh()
    d = c.d
    X = 880
    y = 300
    c.text(X, y, 'RUET · CSE', sans_b(44), TEAL, spacing=9)
    y += 125
    for ln in wrap_text(c, data.university, serif_sb(72), 760):
        c.text(X, y, ln, serif_sb(72), NAVY)
        y += 104
    y += 16
    for ln in wrap_text(c, data.department, sans(50), 760):
        c.text(X, y, ln, sans(50), MUT)
        y += 78
    # body starts lower, indented past the widest lower blocks where needed
    BX = 700
    BRIGHT = W - 300
    y = max(1060 if tall else 1120, y + 60)
    y = _title_block(c, data, BX, y, BRIGHT, size=104)
    y += 40 if tall else 65
    y = _course_card(c, data, BX, y, BRIGHT)
    y += 85 if tall else 140
    y = _info_cards(c, data, BX, y, BRIGHT, h_min=520)
    y += 75 if tall else 145
    c.text(BX, y, data.motto,
           fit_font(c, data.motto, serif_i, 52, BRIGHT - BX), MUT)
    if data.date:
        c.text(BX, y + 85, data.date, sans(46), MUT)
    return c.img
