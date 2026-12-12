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

META = {"id": "v27",
        "name": "Horizon hills: logo in pale sun disc, layered hills at foot",
        "tags": ["hills", "disc", "logo"], "palette": PAL.as_dict()}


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
    # pale disc behind logo, thin teal ring
    d.ellipse([W // 2 - 330, 120, W // 2 + 330, 780], fill=TINT)
    d.ellipse([W // 2 - 330, 120, W // 2 + 330, 780],
              outline=(190, 212, 228), width=4)
    paste_logo(c.img, W // 2, 190, 470)
    c.refresh()
    d = c.d
    tall = (len(data.title_lines) > 3 or len(data.submitted_by_details) > 3
            or len(data.submitted_to_details) > 3)
    y = 850
    uni = data.university_upper
    c.center(uni, y, fit_font(c, uni, serif_sb, 60, W - 360), NAVY)
    y += 105
    c.center(data.department, y,
             fit_font(c, data.department, sans, 50, W - 360), MUT)
    y += 130 if tall else 170
    X = 340
    RIGHT = W - 340
    c.text(X, y, data.eyebrow,
           fit_font(c, data.eyebrow, sans_b, 46, RIGHT - X, spacing=12),
           TEAL, spacing=12)
    y += 115 if tall else 125
    title_size, title_dy = (104, 130) if len(data.title_lines) > 3 else (116, 148)
    for line in data.title_lines:
        c.text(X, y, line, fit_font(c, line, black, title_size, RIGHT - X), INK)
        y += title_dy
    y += 50 if tall else 75
    y = _course_card(c, data, X, y, RIGHT)
    y += 100 if tall else 150
    y = _info_cards(c, data, X, y, RIGHT, h=520, compact=tall)
    # layered hills across the foot (drawn after cards, well below them)
    for base, amp, col in [(3220, 90, PALE), (3320, 80, PALE2),
                           (3420, 70, (198, 220, 236))]:
        pts = [(x, base + amp * math.sin(x / W * math.pi * 2.2 + base))
               for x in range(0, W + 1, 40)]
        d.polygon(pts + [(W, H), (0, H)], fill=col)
    d.line([(x, 3220 + 90 * math.sin(x / W * math.pi * 2.2 + 3220))
            for x in range(0, W + 1, 40)], fill=TEAL, width=5)
    motto_y = (y + 90) if tall else 3020
    c.center(data.motto, motto_y,
             fit_font(c, data.motto, serif_i, 52, RIGHT - X), MUT)
    if data.date:
        c.center(data.date, motto_y + 80, sans(46), MUT)
    return c.img
