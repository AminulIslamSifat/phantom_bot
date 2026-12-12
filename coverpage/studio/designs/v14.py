import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, INK, MUT, paste_logo, sans, sans_b,
                  sans_sb, black, serif_sb, serif_i, fit_font, wrap_text)

RED = (178, 42, 42)
PAL = Palette(bg=(252, 250, 244), primary=INK, accent=RED, ink=INK,
              muted=MUT, line=(220, 214, 200), tint=(252, 250, 244))
META = {"id": "v14", "name": "Editorial, logo above masthead",
        "tags": ["editorial", "newspaper", "serif", "red"],
        "palette": PAL.as_dict()}


def render(data):
    c = Canvas(PAL.bg)
    d = c.d
    X = 300
    RIGHT = W - 300
    y = 240
    d.line([X, y, RIGHT, y], fill=INK, width=8)
    y += 40
    paste_logo(c.img, W // 2, y, 320)
    c.refresh()
    d = c.d
    y += 370
    c.center('THE RUET CSE GAZETTE', y,
             fit_font(c, 'THE RUET CSE GAZETTE', black, 72, RIGHT - X,
                      spacing=4), INK, spacing=4)
    y += 125
    d.line([X, y, RIGHT, y], fill=INK, width=3)
    y += 50
    c.text(X, y, data.university,
           fit_font(c, data.university, sans_sb, 44, RIGHT - X - 340), MUT)
    c.right(data.course_code, RIGHT, y,
            fit_font(c, data.course_code, sans_b, 46, 320), RED)
    y += 115
    d.line([X, y, RIGHT, y], fill=INK, width=3)
    y += 165
    c.center(data.eyebrow, y,
             fit_font(c, data.eyebrow, sans_b, 48, RIGHT - X, spacing=16),
             RED, spacing=16)
    y += 135
    tall = len(data.title_lines) > 3
    tsize, tdy = (112, 142) if tall else (124, 158)
    for line in data.title_lines:
        c.center(line, y, fit_font(c, line, serif_sb, tsize, RIGHT - X), INK)
        y += tdy
    y += 70
    d.line([W // 2 - 300, y, W // 2 + 300, y], fill=RED, width=5)
    y += 110
    course_lines = wrap_text(c, data.course_name, serif_i(58), RIGHT - X)
    for ln in course_lines:
        c.center(ln, y, serif_i(58), MUT)
        y += 72
    y += 215 - 72
    mid = W // 2
    cols = [(X, 840, 'BY THE STUDENT', data.submitted_by,
             data.submitted_by_details),
            (mid + 140, 800, 'FOR THE TEACHER', data.submitted_to,
             data.submitted_to_details)]
    prepared = []
    for x, col_w, head, name, lines in cols:
        nl = wrap_text(c, name, serif_sb(62), col_w)
        dl = []
        for ln in lines:
            dl += wrap_text(c, ln, sans(50), col_w)
        prepared.append((x, col_w, head, nl, dl))
    max_dl = max(len(dl) for _, _, _, _, dl in prepared)
    ddy = 84 if max_dl <= 3 else 72
    block_h = max(105 + 78 * len(nl) + 37 + ddy * len(dl)
                  for _, _, _, nl, dl in prepared)
    d.line([mid, y, mid, y + max(620, block_h)], fill=(220, 214, 200),
           width=3)
    for x, col_w, head, nl, dl in prepared:
        c.text(x, y, head,
               fit_font(c, head, sans_b, 42, col_w, spacing=6), RED,
               spacing=6)
        yy = y + 105
        for ln in nl:
            c.text(x, yy, ln, serif_sb(62), INK)
            yy += 78
        yy += 37
        for ln in dl:
            c.text(x, yy, ln, sans(50), MUT)
            yy += ddy
    y += max(740, block_h + 90)
    d.line([X, y, RIGHT, y], fill=INK, width=3)
    y += 65
    c.center(data.motto, y, fit_font(c, data.motto, serif_i, 54, RIGHT - X),
             MUT)
    if data.date:
        c.center(data.date, y + 85,
                 fit_font(c, data.date, sans, 44, RIGHT - X), MUT)
    return c.img
