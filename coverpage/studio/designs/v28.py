import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, INK, MUT, LINE, TINT,
                  paste_logo, sans, sans_b, sans_sb, black, serif_sb, serif_i,
                  fit_font, wrap_text)

import math

PAL = Palette()
PALE = (225, 236, 246)
PALE2 = (214, 230, 242)

META = {"id": "v28",
        "name": "Orbit rings: logo top-left in offset rings, dotted timeline spine",
        "tags": ["orbit", "rings", "timeline", "logo"],
        "palette": PAL.as_dict()}


def _course_card(c, data, X, y, RIGHT):
    """Original course_card(), with wrapped course name / fitted code."""
    d = c.d
    lines = wrap_text(c, data.course_name, sans(48), RIGHT - X - 140)
    card_h = 320 + 62 * (len(lines) - 1)
    d.rounded_rectangle([X, y, RIGHT, y + card_h], radius=32, fill=TINT)
    d.rectangle([X, y, X + 18, y + card_h], fill=TEAL)
    c.text(X + 70, y + 48, 'COURSE', sans_b(40), TEAL, spacing=10)
    c.text(X + 70, y + 118, data.course_code,
           fit_font(c, data.course_code, black, 88, RIGHT - X - 140), NAVY)
    yy = y + 238
    for ln in lines:
        c.text(X + 70, yy, ln, sans(48), MUT)
        yy += 62
    return y + card_h


def _info_cards(c, data, X, y, RIGHT, h=520, compact=False):
    """Original info_cards(); names/details wrap, card grows if needed."""
    d = c.d
    card_w = (RIGHT - X - 60) // 2
    people = [(data.submitted_by_label, data.submitted_by,
               data.submitted_by_details),
              (data.submitted_to_label, data.submitted_to,
               data.submitted_to_details)]
    prepared = []
    for head, name, lines in people:
        name_lines = wrap_text(c, name, sans_sb(54), card_w - 110)
        detail_lines = []
        for ln in lines:
            detail_lines += wrap_text(c, ln, sans(48), card_w - 110)
        prepared.append((head, name_lines, detail_lines))
    if compact:
        need = max(120 + 64 * len(nl) + 20 + 66 * len(dl) + 30
                   for _, nl, dl in prepared)
    else:
        need = max(240 + 72 * (len(nl) - 1) + 74 * len(dl) + 30
                   for _, nl, dl in prepared)
    card_h = max(h, need)
    for i, (head, name_lines, detail_lines) in enumerate(prepared):
        x = X + i * (card_w + 60)
        d.rounded_rectangle([x, y, x + card_w, y + card_h], radius=30,
                            fill=(255, 255, 255), outline=LINE, width=3)
        c.text(x + 55, y + (45 if compact else 55), head,
               fit_font(c, head, sans_b, 38, card_w - 110, spacing=6),
               TEAL, spacing=6)
        yy = y + (120 if compact else 140)
        for ln in name_lines:
            c.text(x + 55, yy, ln, sans_sb(54), INK)
            yy += 64 if compact else 72
        yy = (yy + 20) if compact else (y + 240 + 72 * (len(name_lines) - 1))
        for ln in detail_lines:
            c.text(x + 55, yy, ln, sans(48), MUT)
            yy += 66 if compact else 74
    return y + card_h


def render(data):
    c = Canvas(PAL.bg)
    d = c.d
    # offset concentric rings, top-left, clipped by page edge
    for r, col, wd in [(500, PALE2, 30), (400, PALE, 24), (315, TINT, 54)]:
        d.ellipse([470 - r, 500 - r, 470 + r, 500 + r], outline=col, width=wd)
    d.ellipse([470 - 300, 200, 470 + 300, 800], fill=(255, 255, 255))
    paste_logo(c.img, 470, 265, 450)
    c.refresh()
    d = c.d
    # small orbit dots on the rings
    for ang, r in [(175, 500), (235, 400)]:
        a = math.radians(ang)
        cx, cy = 470 + r * math.cos(a), 500 + r * math.sin(a)
        d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=TEAL)
    X = 1010
    RIGHT = W - 300
    y = 330
    c.text(X, y, 'RUET · CSE', sans_b(44), TEAL, spacing=9)
    y += 120
    # original broke the university name over three lines, department over two
    for line in wrap_text(c, data.university, serif_sb(76), 920):
        c.text(X, y, line, fit_font(c, line, serif_sb, 76, RIGHT - X), NAVY)
        y += 108
    y += 17
    for line in wrap_text(c, data.department, sans(50), 920):
        c.text(X, y, line, fit_font(c, line, sans, 50, RIGHT - X), MUT)
        y += 78
    # dotted timeline spine down the left, section dots
    tall = (len(data.title_lines) > 3 or len(data.submitted_by_details) > 3
            or len(data.submitted_to_details) > 3)
    spine_x = 470
    for yy in range(1010, 3320 if tall else 3120, 46):
        d.ellipse([spine_x - 6, yy, spine_x + 6, yy + 12],
                  fill=(190, 212, 228))
    BX = 700
    BRIGHT = W - 300
    y = 1010

    def section_dot(yy):
        d.ellipse([spine_x - 26, yy + 6, spine_x + 26, yy + 58], fill=TEAL)
        d.ellipse([spine_x - 10, yy + 22, spine_x + 10, yy + 42],
                  fill=(255, 255, 255))

    section_dot(y)
    c.text(BX, y, data.eyebrow,
           fit_font(c, data.eyebrow, sans_b, 46, BRIGHT - BX, spacing=12),
           TEAL, spacing=12)
    y += 115 if tall else 125
    title_size, title_dy = (96, 124) if len(data.title_lines) > 3 else (108, 140)
    for line in data.title_lines:
        c.text(BX, y, line, fit_font(c, line, black, title_size, BRIGHT - BX),
               INK)
        y += title_dy
    y += 55 if tall else 80
    section_dot(y + 40)
    y = _course_card(c, data, BX, y, BRIGHT)
    y += 100 if tall else 150
    section_dot(y + 40)
    y = _info_cards(c, data, BX, y, BRIGHT, h=520, compact=tall)
    y += 100 if tall else 150
    c.text(BX, y, data.motto,
           fit_font(c, data.motto, serif_i, 52, BRIGHT - BX), MUT)
    if data.date:
        c.text(BX, y + 80, data.date, sans(46), MUT)
    return c.img
