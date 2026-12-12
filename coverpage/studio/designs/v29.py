import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, INK, MUT, LINE, TINT,
                  paste_logo, sans, sans_b, sans_sb, black, serif_sb,
                  serif_i, fit_font, wrap_text)

PALE = (225, 236, 246)
TEAL_L = (20, 145, 155)
PAL = Palette((255, 255, 255), NAVY, TEAL, INK, MUT, LINE, TINT)

META = {"id": "v29",
        "name": "Curved corners: logo in top-right quarter disc, navy foot corner",
        "tags": ["curved", "corners", "disc", "logo"],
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


def render(data):
    tall = _tall(data)
    c = Canvas(PAL.bg)
    d = c.d
    # top-right quarter disc (light) with teal edge arc
    d.pieslice([W - 1180, -1180, W + 1180, 1180], start=90, end=180, fill=TINT)
    d.arc([W - 1180, -1180, W + 1180, 1180], start=90, end=180, fill=TEAL, width=6)
    d.pieslice([W - 980, -980, W + 980, 980], start=90, end=180, fill=PALE)
    paste_logo(c.img, W - 430, 130, 460)
    c.refresh()
    d = c.d
    # bottom-left navy quarter disc + teal arc, motto sits clear of it
    d.pieslice([-680, H - 680, 680, H + 680], start=270, end=360, fill=NAVY)
    d.arc([-680, H - 680, 680, H + 680], start=270, end=360, fill=TEAL_L, width=6)
    X = 340
    RIGHT = W - 340
    y = 330
    c.text(X, y, 'RUET · CSE', sans_b(44), TEAL, spacing=9)
    y += 125
    for line in data.university_lines:
        c.text(X, y, line, fit_font(c, line, serif_sb, 74, 1300), NAVY)
        y += 108
    y += 20
    for ln in wrap_text(c, data.department, sans(50), 760):
        c.text(X, y, ln, sans(50), MUT)
        y += 78
    y += 182 if tall else 260 - 78
    c.text(X, y, data.eyebrow,
           fit_font(c, data.eyebrow, sans_b, 46, RIGHT - X, spacing=12),
           TEAL, spacing=12)
    y += 125
    size, dy = (104, 132) if len(data.title_lines) > 3 else (116, 148)
    for line in data.title_lines:
        c.text(X, y, line, fit_font(c, line, black, size, RIGHT - X), INK)
        y += dy
    y += 40 if tall else 75
    y = _course_card(c, data, X, y, RIGHT)
    y += 90 if tall else 140
    y = _info_cards(c, data, X, y, RIGHT, h_min=520)
    y += 80 if tall else 130
    # motto right-aligned, clear of the navy corner
    c.right(data.motto, RIGHT, y,
            fit_font(c, data.motto, serif_i, 52, RIGHT - X), MUT)
    if data.date:
        c.right(data.date, RIGHT, y + 85, sans(46), MUT)
    return c.img
