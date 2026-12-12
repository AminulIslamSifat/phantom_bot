import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, INK, MUT, LINE, TINT,
                  paste_logo, sans, sans_b, sans_sb, black, serif_sb, serif_i,
                  fit_font, wrap_text)

PALE = (228, 238, 247); PALE2 = (211, 228, 241); RING = (188, 211, 228)
AMBER = (198, 132, 58)
PAL = Palette(bg=(255, 255, 255), primary=NAVY, accent=TEAL, ink=INK,
              muted=MUT, line=LINE, tint=TINT)

META = {"id": "v41",
        "name": "Bridge — sagging cable between two towers",
        "tags": ["bridge", "navy", "teal", "centred-masthead"],
        "palette": PAL.as_dict()}


def _tall(data):
    return (len(data.title_lines) > 3 or len(data.submitted_by_details) > 3
            or len(data.submitted_to_details) > 3)


def _course_card(c, data, X, y, RIGHT):
    lines = wrap_text(c, data.course_name, sans(48), RIGHT - X - 160)
    h = 330 + (len(lines) - 1) * 60
    c.d.rounded_rectangle([X, y, RIGHT, y + h], radius=32, fill=TINT)
    c.text(X + 80, y + 52, 'COURSE', sans_b(40), TEAL, spacing=10)
    c.text(X + 80, y + 122, data.course_code,
           fit_font(c, data.course_code, black, 90, RIGHT - X - 160), NAVY)
    yy = y + 246
    for ln in lines:
        c.text(X + 80, yy, ln, sans(48), MUT); yy += 60
    return y + h


def _info_cards(c, data, X, y, RIGHT):
    d = c.d; card_w = (RIGHT - X - 60) // 2; tall = _tall(data)
    name_dy = 64 if tall else 70
    detail_dy = 68 if tall else 78
    people = []
    for head, name, lines in [
            (data.submitted_by_label, data.submitted_by,
             data.submitted_by_details),
            (data.submitted_to_label, data.submitted_to,
             data.submitted_to_details)]:
        name_lines = wrap_text(c, name, sans_sb(53), card_w - 116)
        detail_lines = []
        for ln in lines:
            detail_lines += wrap_text(c, ln, sans(48), card_w - 116)
        people.append((head, name_lines, detail_lines))
    starts = [146 + len(nl) * name_dy + (24 if tall else 36)
              for _, nl, _ in people]
    h = max([540] + [s + len(dl) * detail_dy + 36
                     for s, (_, _, dl) in zip(starts, people)])
    for i, (head, name_lines, detail_lines) in enumerate(people):
        x = X + i * (card_w + 60)
        d.rounded_rectangle([x, y, x + card_w, y + h], radius=30,
                            fill=(255, 255, 255), outline=LINE, width=3)
        c.text(x + 58, y + 58, head,
               fit_font(c, head, sans_b, 38, card_w - 116, spacing=6),
               TEAL, spacing=6)
        yy = y + 146
        for ln in name_lines:
            c.text(x + 58, yy, ln, sans_sb(53), INK); yy += name_dy
        yy = y + starts[i]
        for ln in detail_lines:
            c.text(x + 58, yy, ln, sans(48), MUT); yy += detail_dy
    return y + h


def _title_block(c, data, X, y, RIGHT):
    c.d.rectangle([X, y + 14, X + 54, y + 22], fill=AMBER)
    c.text(X + 82, y, data.eyebrow,
           fit_font(c, data.eyebrow, sans_b, 46, RIGHT - X - 82, spacing=12),
           TEAL, spacing=12)
    y += 132
    size = 106 if len(data.title_lines) > 3 else 118
    for line in data.title_lines:
        c.text(X, y, line, fit_font(c, line, black, size, RIGHT - X), INK)
        y += int(size * 1.30)
    return y


def _body(c, data, y, X=340, motto_y=None):
    RIGHT = W - X; tall = _tall(data)
    y = _title_block(c, data, X, y, RIGHT); y += 40 if tall else 78
    y = _course_card(c, data, X, y, RIGHT); y += 70 if tall else 160
    y = _info_cards(c, data, X, y, RIGHT)
    if motto_y is None:
        motto_y = y + 190
    motto_y = max(motto_y, y + 60)  # flow down if stress content collides
    s = data.motto
    fnt = fit_font(c, s, serif_i, 54, RIGHT - X - 260)
    tw = c.text_width(s, fnt)
    cy = motto_y + 34
    c.d.line([X, cy, W // 2 - tw / 2 - 56, cy], fill=LINE, width=3)
    c.d.line([W // 2 + tw / 2 + 56, cy, RIGHT, cy], fill=LINE, width=3)
    c.center(s, motto_y, fnt, MUT)
    for dx in (-tw / 2 - 56, tw / 2 + 56):
        px = W // 2 + dx
        c.d.polygon([(px, cy - 13), (px + 13, cy), (px, cy + 13),
                     (px - 13, cy)], fill=AMBER)
    if data.date:
        c.center(data.date, motto_y + 92, sans(46), MUT)
    return motto_y + 90


def render(data):
    c = Canvas(); d = c.d
    paste_logo(c.img, W // 2, 140, 440); c.refresh(); d = c.d
    y = 665
    c.center(data.university_upper, y,
             fit_font(c, data.university_upper, serif_sb, 59, W - 480), NAVY)
    y += 104
    c.center(data.department, y,
             fit_font(c, data.department, sans, 50, W - 480), MUT)
    deck = 1095; tx0, tx1, ttop = 660, W - 660, 905

    def cable_y(x):
        t = (x - tx0) / (tx1 - tx0)
        return ttop + 118 * (1 - (2 * t - 1) ** 2)

    d.line([(340, deck), (tx0, ttop)], fill=(150, 180, 205), width=4)
    d.line([(tx1, ttop), (W - 340, deck)], fill=(150, 180, 205), width=4)
    pts = [(x, cable_y(x)) for x in range(tx0, tx1 + 1, 14)]
    d.line(pts, fill=TEAL, width=6, joint='curve')
    for x in range(tx0 + 110, tx1, 145):
        d.line([x, cable_y(x), x, deck], fill=(165, 192, 214), width=3)
    for tx in (tx0, tx1):
        d.line([tx, ttop, tx, deck], fill=NAVY, width=9)
    d.line([340, deck, W - 340, deck], fill=NAVY, width=5)
    _body(c, data, 1280, motto_y=3150)
    return c.img
