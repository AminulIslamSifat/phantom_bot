import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, paste_logo, sans, sans_b, sans_sb,
                  black, serif_sb, serif_i, fit_font, wrap_text)

TERRA = (186, 106, 76)
TERRA_D = (140, 72, 50)
CREAM = (250, 244, 234)
CHAR = (44, 38, 34)
MUT35 = (122, 106, 96)
LINE35 = (232, 214, 196)
TINT35 = (247, 233, 220)
PAL = Palette(CREAM, TERRA_D, TERRA, CHAR, MUT35, LINE35, TINT35)

META = {"id": "v35",
        "name": "Terracotta block: bold title block + pixel squares, cream",
        "tags": ["terracotta", "block", "pixel", "cream", "logo"],
        "palette": PAL.as_dict()}


def _tall(data):
    return (len(data.title_lines) > 3 or len(data.submitted_by_details) > 3
            or len(data.submitted_to_details) > 3)


def _info(c, data, X, y, RIGHT, h_min=500):
    d = c.d
    cw = (RIGHT - X - 60) // 2
    prepared = []
    for head, name, lines in [
            (data.submitted_by_label, data.submitted_by,
             data.submitted_by_details),
            (data.submitted_to_label, data.submitted_to,
             data.submitted_to_details)]:
        name_lines = wrap_text(c, name, sans_sb(54), cw - 110)
        detail_lines = []
        for ln in lines:
            detail_lines += wrap_text(c, ln, sans(48), cw - 110)
        prepared.append((head, name_lines, detail_lines))
    h = max([h_min] + [132 + 72 * len(nl) + 24 + 74 * len(dl) + 36
                       for _, nl, dl in prepared])
    for i, (head, name_lines, detail_lines) in enumerate(prepared):
        x = X + i * (cw + 60)
        d.rounded_rectangle([x, y, x + cw, y + h], radius=28,
                            fill=(255, 252, 247), outline=LINE35, width=3)
        d.rectangle([x, y + 28, x + 14, y + h - 28], fill=TERRA_D)
        c.text(x + 55, y + 48, head,
               fit_font(c, head, sans_b, 38, cw - 110, spacing=6),
               TERRA_D, spacing=6)
        yy = y + 132
        for ln in name_lines:
            c.text(x + 55, yy, ln, sans_sb(54), CHAR)
            yy += 72
        yy += 24
        for ln in detail_lines:
            c.text(x + 55, yy, ln, sans(48), MUT35)
            yy += 74
    return y + h


def _course(c, data, X, y, RIGHT):
    d = c.d
    lines = wrap_text(c, data.course_name, sans(47), RIGHT - X - 130)
    h = max(310, 240 + 66 * len(lines))
    d.rounded_rectangle([X, y, RIGHT, y + h], radius=28, fill=TINT35)
    c.text(X + 65, y + 42, 'COURSE', sans_b(40), TERRA_D, spacing=10)
    c.text(X + 65, y + 112, data.course_code,
           fit_font(c, data.course_code, black, 86, RIGHT - X - 130), CHAR)
    yy = y + 228
    for ln in lines:
        c.text(X + 65, yy, ln, sans(47), MUT35)
        yy += 66
    return y + h


def render(data):
    tall = _tall(data)
    c = Canvas(CREAM)
    d = c.d
    # pixel squares cluster top-right
    cols = [TERRA, (214, 150, 110), (122, 90, 70), (232, 190, 150)]
    for i in range(5):
        for j in range(3):
            if (i + j) % 3 == 0:
                continue
            x = 1780 + i * 105
            y = 150 + j * 105
            d.rectangle([x, y, x + 72, y + 72], fill=cols[(i + j) % 4])
    # logo left top on white badge
    d.rounded_rectangle([300, 130, 860, 730], radius=36,
                        fill=(255, 255, 255), outline=LINE35, width=3)
    paste_logo(c.img, 580, 180, 470)
    c.refresh()
    d = c.d
    y = 250
    for ln in wrap_text(c, data.university_upper, serif_sb(64), 760):
        c.text(950, y, ln, serif_sb(64), CHAR)
        y += 90
    y = max(545, y + 25)
    for ln in wrap_text(c, data.department, sans(50), 760):
        c.text(950, y, ln, sans(50), MUT35)
        y += 70
    X = 340
    RIGHT = W - 340
    y = max(840 if tall else 880, y + 150)
    # bold terracotta title block
    d.rectangle([X, y, RIGHT, y + 210], fill=TERRA)
    c.text(X + 65, y + 58, data.eyebrow,
           fit_font(c, data.eyebrow, black, 92, RIGHT - X - 130, spacing=8),
           (255, 255, 255), spacing=8)
    y += 235 if tall else 250
    d.rectangle([X, y, RIGHT, y + 130], fill=CHAR)
    bar = f"{data.course_code}  ·  {data.course_name.upper()}"
    c.text(X + 65, y + 34, bar,
           fit_font(c, bar, sans_b, 52, RIGHT - X - 130, spacing=3),
           (255, 244, 230), spacing=3)
    y += 210 if tall else 240
    size, dy = (104, 132) if len(data.title_lines) > 3 else (116, 148)
    for ln in data.title_lines:
        c.text(X, y, ln, fit_font(c, ln, black, size, RIGHT - X), CHAR)
        y += dy
    y += 35 if tall else 55
    y = _course(c, data, X, y, RIGHT)
    y += 80 if tall else 130
    y = _info(c, data, X, y, RIGHT)
    y += 75 if tall else 135
    c.center(data.motto, y,
             fit_font(c, data.motto, serif_i, 54, RIGHT - X), TERRA_D)
    if data.date:
        c.center(data.date, y + 85, sans(46), MUT35)
    return c.img
