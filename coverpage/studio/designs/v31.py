import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, INK, MUT, LINE, TINT,
                  paste_logo, sans, sans_b, sans_sb, black, serif_sb,
                  serif_i, fit_font, wrap_text)

PAL = Palette((255, 255, 255), NAVY, TEAL, INK, MUT, LINE, TINT)

META = {"id": "v31",
        "name": "Contour: topographic contour lines in corners, logo centred top",
        "tags": ["contour", "topographic", "centred", "logo"],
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
    # contour rings centred off-page top-right and bottom-left
    for cx, cy in [(W + 150, -150), (-150, H + 150)]:
        for r in range(260, 1250, 110):
            # slightly wobbled ellipse for topographic feel
            pts = []
            for a in range(0, 361, 4):
                t = math.radians(a)
                rr = r * (1 + 0.06 * math.sin(3 * t + r))
                pts.append((cx + rr * math.cos(t), cy + rr * 0.82 * math.sin(t)))
            d.line(pts, fill=(196, 216, 232), width=4)
    # white disc + ring behind logo so contours don't cross it
    d.ellipse([W // 2 - 320, 130, W // 2 + 320, 770], fill=(255, 255, 255))
    d.ellipse([W // 2 - 320, 130, W // 2 + 320, 770],
              outline=(190, 212, 228), width=4)
    paste_logo(c.img, W // 2, 195, 460)
    c.refresh()
    d = c.d
    X = 340
    RIGHT = W - 340
    y = 850
    uni = data.university_upper
    c.center(uni, y, fit_font(c, uni, serif_sb, 60, RIGHT - X), NAVY)
    y += 105
    c.center(data.department, y,
             fit_font(c, data.department, sans, 50, RIGHT - X), MUT)
    y += 110 if tall else 175
    y = _title_block(c, data, X, y, RIGHT)
    y += 40 if tall else 70
    y = _course_card(c, data, X, y, RIGHT)
    y += 90 if tall else 145
    y = _info_cards(c, data, X, y, RIGHT)
    y += 80 if tall else 140
    c.center(data.motto, y, fit_font(c, data.motto, serif_i, 52, RIGHT - X), MUT)
    if data.date:
        c.center(data.date, y + 85, sans(46), MUT)
    return c.img
