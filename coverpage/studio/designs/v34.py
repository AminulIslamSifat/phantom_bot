import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, INK, MUT, LINE, TINT,
                  paste_logo, sans, sans_b, sans_sb, black, serif_sb,
                  serif_i, fit_font, wrap_text)

PAL = Palette((255, 255, 255), NAVY, TEAL, INK, MUT, LINE, TINT)

META = {"id": "v34",
        "name": "S-curve: curved split header panel, logo left in panel",
        "tags": ["s-curve", "header", "panel", "logo"],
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


def _title_block(c, data, X, y, RIGHT, size=116):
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
    # S-curve header: pale panel whose bottom edge sweeps down on left, up on right
    pts_top = [(0, 0), (W, 0)]
    curve = []
    for x in range(W, -1, -40):
        t = x / W
        yy = 760 + 340 * math.sin((t - 0.15) * math.pi)  # rises in middle-right
        # make left deeper than right: add slope
        yy += 260 * (1 - t)
        curve.append((x, yy))
    d.polygon(pts_top + curve, fill=TINT)
    # teal line along the curve, plus a second offset pale line
    d.line(list(reversed(curve)), fill=TEAL, width=6, joint='curve')
    curve2 = [(x, yy + 46) for x, yy in reversed(curve)]
    d.line(curve2, fill=(190, 212, 228), width=4, joint='curve')
    # logo left inside panel on white disc
    d.ellipse([300, 150, 920, 770], fill=(255, 255, 255), outline=LINE, width=3)
    paste_logo(c.img, 610, 210, 470)
    c.refresh()
    d = c.d
    X = 1030
    y = 300
    c.text(X, y, 'RUET · CSE', sans_b(44), TEAL, spacing=9)
    y += 125
    for ln in wrap_text(c, data.university, serif_sb(72), 760):
        c.text(X, y, ln, serif_sb(72), NAVY)
        y += 104
    y += 14
    for ln in wrap_text(c, data.department, sans(50), 760):
        c.text(X, y, ln, sans(50), MUT)
        y += 78
    BX = 340
    BRIGHT = W - 340
    y = 1240 if tall else 1330
    y = _title_block(c, data, BX, y, BRIGHT)
    y += 30 if tall else 70
    y = _course_card(c, data, BX, y, BRIGHT)
    y += 70 if tall else 145
    y = _info_cards(c, data, BX, y, BRIGHT)
    y += 60 if tall else 140
    c.center(data.motto, y,
             fit_font(c, data.motto, serif_i, 52, BRIGHT - BX), MUT)
    dot_y = y + 105
    if data.date:
        c.center(data.date, y + 85, sans(46), MUT)
        dot_y = y + 185
    # small teal dot trio under motto
    for i in range(3):
        cx = W // 2 + (i - 1) * 70
        d.ellipse([cx - 11, dot_y, cx + 11, dot_y + 22],
                  fill=TEAL if i == 1 else (190, 212, 228))
    return c.img
