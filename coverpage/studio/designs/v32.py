import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, INK, MUT, LINE, TINT,
                  paste_logo, sans, sans_b, sans_sb, black, serif_sb,
                  serif_i, fit_font, wrap_text)

PAL = Palette((255, 255, 255), NAVY, TEAL, INK, MUT, LINE, TINT)

META = {"id": "v32",
        "name": "Arch frame: big arch outline framing content, logo at apex",
        "tags": ["arch", "frame", "centred", "logo"],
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


def _info_cards(c, data, X, y, RIGHT, h_min=500):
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


def _title_block(c, data, X, y, RIGHT, size=108):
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
    # arch: rounded top, straight sides, double outline
    ax0, ax1, atop, abot = 240, W - 240, 210, H - 210
    # pale fill inside arch (very light)
    d.pieslice([ax0, atop, ax1, atop + (ax1 - ax0)], start=180, end=360,
               fill=(243, 247, 251))
    d.rectangle([ax0, atop + (ax1 - ax0) // 2, ax1, abot],
                fill=(243, 247, 251))
    for inset, col, wd in [(0, TEAL, 6), (36, (190, 212, 228), 3)]:
        x0, x1, t = ax0 + inset, ax1 - inset, atop + inset
        d.arc([x0, t, x1, t + (x1 - x0)], start=180, end=360, fill=col, width=wd)
        mid = t + (x1 - x0) // 2
        d.line([x0, mid, x0, abot - inset], fill=col, width=wd)
        d.line([x1, mid, x1, abot - inset], fill=col, width=wd)
        d.line([x0, abot - inset, x1, abot - inset], fill=col, width=wd)
    # logo at apex, white badge breaking the arch line
    d.ellipse([W // 2 - 290, 120, W // 2 + 290, 700],
              fill=(255, 255, 255), outline=LINE, width=3)
    paste_logo(c.img, W // 2, 180, 440)
    c.refresh()
    d = c.d
    X = 430
    RIGHT = W - 430
    y = 800
    for line in [ln.upper() for ln in data.university_lines]:
        c.center(line, y, fit_font(c, line, serif_sb, 68, RIGHT - X), NAVY)
        y += 98
    y += 14
    c.center(data.department, y,
             fit_font(c, data.department, sans, 50, RIGHT - X), MUT)
    y += 90 if tall else 155
    y = _title_block(c, data, X, y, RIGHT, size=108)
    y += 35 if tall else 60
    y = _course_card(c, data, X, y, RIGHT)
    y += 75 if tall else 125
    y = _info_cards(c, data, X, y, RIGHT, h_min=500)
    y += 60 if tall else 110
    c.center(data.motto, y, fit_font(c, data.motto, serif_i, 52, RIGHT - X), MUT)
    if data.date:
        c.center(data.date, y + 85, sans(46), MUT)
    return c.img
