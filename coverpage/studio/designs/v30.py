import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, INK, MUT, LINE, TINT,
                  paste_logo, sans, sans_b, sans_sb, serif_sb, serif_i,
                  fit_font, wrap_text)

PAL = Palette((253, 252, 249), NAVY, TEAL, INK, MUT, LINE, TINT)

META = {"id": "v30",
        "name": "Editorial badge: logo badge on a rule, three-column footer",
        "tags": ["editorial", "badge", "columns", "logo"],
        "palette": PAL.as_dict()}


def _tall(data):
    return (len(data.title_lines) > 3 or len(data.submitted_by_details) > 3
            or len(data.submitted_to_details) > 3)


def render(data):
    tall = _tall(data)
    c = Canvas(PAL.bg)
    d = c.d
    X = 320
    RIGHT = W - 320
    y = 300
    # header split either side of the badge, double rule through badge centre
    c.text(X, y + 120, 'RUET', sans_b(46), NAVY, spacing=10)
    c.right(data.course_code, RIGHT - 40, y + 120,
            fit_font(c, data.course_code, sans_b, 46, 600), TEAL)
    d.line([X, y + 210, W // 2 - 320, y + 210], fill=NAVY, width=4)
    d.line([W // 2 + 320, y + 210, RIGHT, y + 210], fill=NAVY, width=4)
    d.line([X, y + 232, W // 2 - 320, y + 232], fill=TEAL, width=2)
    d.line([W // 2 + 320, y + 232, RIGHT, y + 232], fill=TEAL, width=2)
    # circular badge
    d.ellipse([W // 2 - 300, y - 90, W // 2 + 300, y + 510],
              fill=(255, 255, 255), outline=LINE, width=3)
    d.ellipse([W // 2 - 300, y - 90, W // 2 + 300, y + 510],
              outline=TEAL, width=3)
    paste_logo(c.img, W // 2, y - 35, 450)
    c.refresh()
    d = c.d
    y = 940
    uni = data.university_upper
    c.center(uni, y, fit_font(c, uni, serif_sb, 58, RIGHT - X), NAVY)
    y += 100
    c.center(data.department,
             y, fit_font(c, data.department, sans, 50, RIGHT - X), MUT)
    y += 110 if tall else 165
    d.line([W // 2 - 90, y, W // 2 + 90, y], fill=TEAL, width=5)
    y += 90 if tall else 130
    c.center(data.eyebrow, y,
             fit_font(c, data.eyebrow, sans_b, 48, RIGHT - X, spacing=16),
             TEAL, spacing=16)
    y += 120 if tall else 140
    # title reflowed as wrapped serif lines, as in the original
    size, dy = (94, 130) if len(data.title_lines) > 3 else (106, 146)
    for line in wrap_text(c, data.title_text, serif_sb(size), RIGHT - X):
        c.center(line, y, serif_sb(size), INK)
        y += dy
    y += 50 if tall else 90
    for ln in wrap_text(c, data.course_name, serif_i(56), RIGHT - X):
        c.center(ln, y, serif_i(56), MUT)
        y += 72
    y += 70 if tall else 138
    # three columns: course / submitted by / submitted to
    d.line([X, y, RIGHT, y], fill=LINE, width=3)
    y += 70 if tall else 90
    cols = [(X, 600, 'COURSE', data.course_code, [data.course_name]),
            (X + 640, 720, data.submitted_by_label, data.submitted_by,
             data.submitted_by_details),
            (X + 1400, RIGHT - (X + 1400), data.submitted_to_label,
             data.submitted_to, data.submitted_to_details)]
    prepared = []
    for x, col_w, head, name, lines in cols:
        name_lines = wrap_text(c, name, sans_sb(50), col_w)
        detail_lines = []
        for ln in lines:
            detail_lines += wrap_text(c, ln, sans(47), col_w)
        prepared.append((x, col_w, head, name_lines, detail_lines))
    col_h = max(100 + 84 * len(nl) + 76 * len(dl)
                for _, _, _, nl, dl in prepared)
    col_h = max(col_h + 40, 470 if not tall else 0)
    for x, col_w, head, name_lines, detail_lines in prepared:
        c.text(x, y, head,
               fit_font(c, head, sans_b, 38, col_w, spacing=5),
               TEAL, spacing=5)
        yy = y + 100
        for ln in name_lines:
            c.text(x, yy, ln, sans_sb(50), INK)
            yy += 84
        for ln in detail_lines:
            c.text(x, yy, ln, sans(47), MUT)
            yy += 76
    y += col_h
    d.line([X, y, RIGHT, y], fill=LINE, width=3)
    y += 70 if tall else 90
    c.center(data.motto, y, fit_font(c, data.motto, serif_i, 54, RIGHT - X), MUT)
    if data.date:
        c.center(data.date, y + 85, sans(46), MUT)
    return c.img
