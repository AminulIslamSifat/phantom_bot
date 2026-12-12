import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, INK, MUT, LINE, TINT,
                  paste_logo, sans, sans_b, sans_sb, black, serif_sb, serif_i,
                  fit_font, wrap_text)

PALE = (228, 238, 247); PALE2 = (205, 224, 239); RING = (175, 202, 224)
AMBER = (198, 132, 58); GREEN = (94, 143, 120); LGREEN = (205, 226, 211)
PAL = Palette(bg=(255, 255, 255), primary=NAVY, accent=TEAL, ink=INK,
              muted=MUT, line=LINE, tint=TINT)

META = {"id": "v44",
        "name": "Network — branching, grid-aligned",
        "tags": ["network", "nodes", "navy", "teal", "left-masthead"],
        "palette": PAL.as_dict()}


def _tall(data):
    return (len(data.title_lines) > 3 or len(data.submitted_by_details) > 3
            or len(data.submitted_to_details) > 3)


def _course_card(c, data, X, y, R):
    lines = wrap_text(c, data.course_name, sans(48), R - X - 160)
    h = 330 + (len(lines) - 1) * 60
    c.d.rounded_rectangle([X, y, R, y + h], radius=32, fill=TINT)
    c.text(X + 80, y + 52, 'COURSE', sans_b(40), TEAL, spacing=10)
    c.text(X + 80, y + 122, data.course_code,
           fit_font(c, data.course_code, black, 90, R - X - 160), NAVY)
    yy = y + 246
    for ln in lines:
        c.text(X + 80, yy, ln, sans(48), MUT); yy += 60
    return y + h


def _info_cards(c, data, X, y, R):
    d = c.d; cw = (R - X - 60) // 2; tall = _tall(data)
    name_dy = 64 if tall else 70
    detail_dy = 68 if tall else 78
    people = []
    for head, name, lines in [
            (data.submitted_by_label, data.submitted_by,
             data.submitted_by_details),
            (data.submitted_to_label, data.submitted_to,
             data.submitted_to_details)]:
        name_lines = wrap_text(c, name, sans_sb(53), cw - 116)
        detail_lines = []
        for ln in lines:
            detail_lines += wrap_text(c, ln, sans(48), cw - 116)
        people.append((head, name_lines, detail_lines))
    starts = [146 + len(nl) * name_dy + (24 if tall else 36)
              for _, nl, _ in people]
    h = max([540] + [s + len(dl) * detail_dy + 36
                     for s, (_, _, dl) in zip(starts, people)])
    for i, (head, name_lines, detail_lines) in enumerate(people):
        x = X + i * (cw + 60)
        d.rounded_rectangle([x, y, x + cw, y + h], radius=30,
                            fill=(255, 255, 255), outline=LINE, width=3)
        c.text(x + 58, y + 58, head,
               fit_font(c, head, sans_b, 38, cw - 116, spacing=6),
               TEAL, spacing=6)
        yy = y + 146
        for ln in name_lines:
            c.text(x + 58, yy, ln, sans_sb(53), INK); yy += name_dy
        yy = y + starts[i]
        for ln in detail_lines:
            c.text(x + 58, yy, ln, sans(48), MUT); yy += detail_dy
    return y + h


def _title_block(c, data, X, y, R):
    c.d.rectangle([X, y + 14, X + 54, y + 22], fill=AMBER)
    c.text(X + 82, y, data.eyebrow,
           fit_font(c, data.eyebrow, sans_b, 46, R - X - 82, spacing=12),
           TEAL, spacing=12)
    y += 132
    size = 106 if len(data.title_lines) > 3 else 118
    for line in data.title_lines:
        c.text(X, y, line, fit_font(c, line, black, size, R - X), INK)
        y += int(size * 1.30)
    return y


def _motto(c, data, y, X=340, R=None, color=MUT):
    R = W - X if R is None else R
    s = data.motto
    fnt = fit_font(c, s, serif_i, 54, R - X - 260)
    tw = c.text_width(s, fnt); cy = y + 34
    c.d.line([X, cy, W // 2 - tw / 2 - 56, cy], fill=LINE, width=3)
    c.d.line([W // 2 + tw / 2 + 56, cy, R, cy], fill=LINE, width=3)
    c.center(s, y, fnt, color)
    for dx in (-tw / 2 - 56, tw / 2 + 56):
        px = W // 2 + dx
        c.d.polygon([(px, cy - 13), (px + 13, cy), (px, cy + 13),
                     (px - 13, cy)], fill=AMBER)
    if data.date:
        c.center(data.date, y + 92, sans(46), MUT)
    return y + 90


def _body(c, data, y, X=340, motto_y=3150):
    R = W - X; tall = _tall(data)
    y = _title_block(c, data, X, y, R); y += 40 if tall else 78
    y = _course_card(c, data, X, y, R); y += 60 if tall else 160
    y = _info_cards(c, data, X, y, R)
    _motto(c, data, max(motto_y, y + 60), X, R)
    return y


def _masthead_left(c, data):
    paste_logo(c.img, 575, 215, 430); c.refresh()
    X = 905; y = 315
    for line in data.university_lines:
        c.text(X, y, line,
               fit_font(c, line, serif_sb, 76, W - 340 - X), NAVY)
        y += 112
    y += 26
    for ln in wrap_text(c, data.department, sans(50), 700):
        c.text(X, y, ln, fit_font(c, ln, sans, 50, W - 340 - X), MUT)
        y += 80
    return 820


def render(data):
    c = Canvas(); d = c.d
    _masthead_left(c, data)
    d = c.d
    nodes = [(420, 1120), (700, 925), (980, 1015), (1240, 930), (1500, 1015),
             (1780, 925), (2060, 1120), (840, 1105), (1240, 1120), (1640, 1105)]
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (1, 7), (2, 7),
             (7, 8), (3, 8), (4, 9), (5, 9), (8, 9), (2, 8), (4, 8)]
    d.line([340, 1120, 2140, 1120], fill=LINE, width=3)
    for a, b in edges:
        d.line([nodes[a], nodes[b]], fill=TEAL, width=5)
    for i, (nx, ny) in enumerate(nodes):
        if i == 8:
            d.ellipse([nx - 22, ny - 22, nx + 22, ny + 22], fill=AMBER)
        else:
            d.ellipse([nx - 15, ny - 15, nx + 15, ny + 15],
                      outline=TEAL, width=6, fill=(255, 255, 255))
    _body(c, data, 1260, motto_y=3180)
    return c.img
