import math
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

META = {"id": "v42",
        "name": "Tide — shallower tide, amber diamonds at motto",
        "tags": ["tide", "waves", "navy", "teal", "left-masthead"],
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


def render(data):
    c = Canvas(); d = c.d

    def wave(base_y, amp, phase, col):
        pts = [(x, base_y + amp * math.sin(x / W * math.pi * 1.6 + phase))
               for x in range(0, W + 1, 20)]
        d.polygon(pts + [(W, H), (0, H)], fill=col)

    wave(3175, 55, 0.4, PALE2)
    wave(3245, 48, 1.6, PALE)
    wave(3315, 40, 2.8, (238, 244, 249))
    paste_logo(c.img, 575, 230, 435); c.refresh(); d = c.d
    X = 905; y = 330
    for line in data.university_lines:
        c.text(X, y, line,
               fit_font(c, line, serif_sb, 76, W - 340 - X), NAVY)
        y += 112
    y += 28
    for ln in wrap_text(c, data.department, sans(50), 700):
        c.text(X, y, ln, fit_font(c, ln, sans, 50, W - 340 - X), MUT)
        y += 80
    d.line([340, 885, W - 340, 885], fill=LINE, width=3)
    d.rectangle([340, 882, 520, 889], fill=TEAL)
    RIGHT = W - 340; y = 1045
    tall = _tall(data)
    y = _title_block(c, data, 340, y, RIGHT); y += 45 if tall else 90
    y = _course_card(c, data, 340, y, RIGHT); y += 80 if tall else 175
    y = _info_cards(c, data, 340, y, RIGHT)
    motto_y = max(3288, y + (150 if data.date else 70))
    if data.date:
        c.center(data.date, motto_y - 92, sans(46), NAVY)
    s = data.motto
    fnt = fit_font(c, s, serif_i, 56, RIGHT - 340 - 280)
    c.center(s, motto_y, fnt, NAVY)
    tw = c.text_width(s, fnt)
    for dx in (-tw / 2 - 70, tw / 2 + 70):
        px, py = W // 2 + dx, motto_y + 34
        d.polygon([(px, py - 14), (px + 14, py), (px, py + 14),
                   (px - 14, py)], fill=AMBER)
    return c.img
