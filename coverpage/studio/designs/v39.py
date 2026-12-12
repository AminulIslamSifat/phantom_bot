import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, paste_logo, sans, sans_b, sans_sb,
                  black, serif_sb, serif_i, fit_font, wrap_text)

COBALT = (46, 63, 119); CORAL = (232, 93, 74); PAPER = (247, 245, 230)
INK39 = (38, 40, 58); MUT39 = (110, 110, 118); LINE39 = (222, 218, 196)
TINT39 = (240, 238, 220)
PAL = Palette(bg=PAPER, primary=COBALT, accent=CORAL, ink=INK39,
              muted=MUT39, line=LINE39, tint=TINT39)

META = {"id": "v39",
        "name": "Cobalt coral editorial — warm paper, oversized type, coral accent",
        "tags": ["cobalt", "coral", "editorial", "warm-paper"],
        "palette": PAL.as_dict()}


def _tall(data):
    return (len(data.title_lines) > 3 or len(data.submitted_by_details) > 3
            or len(data.submitted_to_details) > 3)


def _course(c, data, X, y, RIGHT):
    lines = wrap_text(c, data.course_name, sans(47), RIGHT - X - 130)
    h = 310 + (len(lines) - 1) * 58
    c.d.rounded_rectangle([X, y, RIGHT, y + h], radius=28, fill=TINT39)
    c.text(X + 65, y + 42, 'COURSE', sans_b(40), CORAL, spacing=10)
    c.text(X + 65, y + 112, data.course_code,
           fit_font(c, data.course_code, black, 86, RIGHT - X - 130), INK39)
    yy = y + 228
    for ln in lines:
        c.text(X + 65, yy, ln, sans(47), MUT39); yy += 58
    return y + h


def _info(c, data, X, y, RIGHT):
    d = c.d; cw = (RIGHT - X - 60) // 2; tall = _tall(data)
    name_dy = 66 if tall else 72
    detail_dy = 66 if tall else 74
    people = []
    for head, name, lines in [
            (data.submitted_by_label, data.submitted_by,
             data.submitted_by_details),
            (data.submitted_to_label, data.submitted_to,
             data.submitted_to_details)]:
        name_lines = wrap_text(c, name, sans_sb(54), cw - 110)
        detail_lines = []
        for ln in lines:
            detail_lines += wrap_text(c, ln, sans(48), cw - 110)
        people.append((head, name_lines, detail_lines))
    starts = [132 + len(nl) * name_dy + 24 for _, nl, _ in people]
    h = max([500] + [s + len(dl) * detail_dy + 30
                     for s, (_, _, dl) in zip(starts, people)])
    for i, (head, name_lines, detail_lines) in enumerate(people):
        x = X + i * (cw + 60)
        d.rounded_rectangle([x, y, x + cw, y + h], radius=28,
                            fill=(255, 254, 248), outline=LINE39, width=3)
        d.rectangle([x, y + 28, x + 14, y + h - 28], fill=COBALT)
        c.text(x + 55, y + 48, head,
               fit_font(c, head, sans_b, 38, cw - 110, spacing=6),
               COBALT, spacing=6)
        yy = y + 132
        for ln in name_lines:
            c.text(x + 55, yy, ln, sans_sb(54), INK39); yy += name_dy
        yy = y + starts[i]
        for ln in detail_lines:
            c.text(x + 55, yy, ln, sans(48), MUT39); yy += detail_dy
    return y + h


def render(data):
    c = Canvas(PAPER); d = c.d
    X = 340; RIGHT = W - 340
    c.text(X, 210, 'RUET', sans_b(48), COBALT, spacing=14)
    c.right(data.course_code, RIGHT, 210,
            fit_font(c, data.course_code, sans_b, 48, 700, spacing=6),
            CORAL, spacing=6)
    d.line([X, 320, RIGHT, 320], fill=COBALT, width=5)
    d.ellipse([W // 2 - 300, 400, W // 2 + 300, 1000],
              fill=(255, 255, 255), outline=LINE39, width=3)
    paste_logo(c.img, W // 2, 465, 450); c.refresh(); d = c.d
    y = 1090
    c.center(data.university_upper, y,
             fit_font(c, data.university_upper, serif_sb, 56, RIGHT - X), COBALT)
    y += 100
    c.center(data.department, y,
             fit_font(c, data.department, sans, 50, RIGHT - X), MUT39)
    y += 170
    c.text(X, y, data.eyebrow,
           fit_font(c, data.eyebrow, sans_b, 46, RIGHT - X, spacing=12),
           CORAL, spacing=12)
    y += 120
    size, dy = (102, 129) if len(data.title_lines) > 3 else (114, 145)
    for ln in data.title_lines:
        c.text(X, y, ln, fit_font(c, ln, black, size, RIGHT - X), INK39)
        y += dy
    tall = _tall(data)
    y += 30 if tall else 55
    y = _course(c, data, X, y, RIGHT); y += 65 if tall else 125
    y = _info(c, data, X, y, RIGHT); y += 65 if tall else 130
    c.center(data.motto, y, fit_font(c, data.motto, serif_i, 54, RIGHT - X), COBALT)
    if data.date:
        c.center(data.date, y + 84, sans(46), MUT39)
    return c.img
