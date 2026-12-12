"""v56 Sky — deep sky, left masthead/title, horizon arc with sun
and motto between."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, black, fit_font, paste_logo, sans, sans_b, sans_sb, serif_i, serif_sb, wrap_text)

INK = (30, 34, 44)
MUT = (108, 112, 122)
X, R = 340, W - 340

SKY = (27, 94, 138)
SKY2 = (74, 150, 200)
SKYT = (233, 244, 251)
SKYL = (203, 228, 246)

PAL = Palette(bg=(255, 255, 255), primary=SKY, accent=SKY2, ink=INK,
              muted=MUT, line=SKYL, tint=SKYT)

META = {"id": "v56", "name": "Sky",
        "tags": ["theme", "sky", "horizon", "ruled"],
        "palette": PAL.as_dict()}


def _mast_left(c, data, deep):
    """Logo left, university + department right of it (original mast_left)."""
    paste_logo(c.img, 570, 250, 450)
    c.refresh()
    y = 250 + 105
    for ln in data.university_lines:
        c.text(920, y, ln, fit_font(c, ln, serif_sb, 76, R - 920), deep)
        y += 112
    y += 26
    # narrow wrap reproduces the original two-line department split
    for ln in wrap_text(c, data.department, sans(51), 760):
        c.text(920, y, ln, sans(51), MUT)
        y += 80


def _title_left(c, data, y, accent, size=122):
    """Eyebrow with accent tick + left title (original title_left)."""
    c.d.rectangle([X, y + 15, X + 56, y + 24], fill=accent)
    c.text(X + 84, y,
           data.eyebrow,
           fit_font(c, data.eyebrow, sans_b, 47, R - X - 84, spacing=12),
           accent, spacing=12)
    y += 145
    dy = int(size * 1.32)
    if len(data.title_lines) > 3:
        size -= 12
        dy -= 16
    for ln in data.title_lines:
        c.text(X, y, ln, fit_font(c, ln, black, size, R - X), INK)
        y += dy
    return y


def _course_pill(c, data, y, accent, tint, deep, centered=False):
    """Tinted course card (original course_pill); grows if the course
    name wraps. Returns bottom y."""
    name_lines = wrap_text(c, data.course_name, sans(48), R - X - 164)
    if len(name_lines) == 1:
        h, y_course, y_code, y_name, dy = 330, 54, 122, 246, 60
    else:
        y_course, y_code, y_name, dy = 40, 104, 224, 60
        h = y_name + dy * (len(name_lines) - 1) + 76
    c.d.rounded_rectangle([X, y, R, y + h], radius=32, fill=tint)
    if centered:
        c.center("COURSE", y + y_course, sans_b(40), accent, spacing=12)
        c.center(data.course_code, y + y_code,
                 fit_font(c, data.course_code, black, 92, R - X - 164), deep)
        yy = y + y_name
        for ln in name_lines:
            c.center(ln, yy, sans(48), MUT)
            yy += dy
    else:
        c.text(X + 82, y + y_course, "COURSE", sans_b(40), accent, spacing=10)
        c.text(X + 82, y + y_code, data.course_code,
               fit_font(c, data.course_code, black, 92, R - X - 164), deep)
        yy = y + y_name
        for ln in name_lines:
            c.text(X + 82, yy, ln, sans(48), MUT)
            yy += dy
    return y + h


def _people(data):
    return [(data.submitted_by_label, data.submitted_by,
             data.submitted_by_details),
            (data.submitted_to_label, data.submitted_to,
             data.submitted_to_details)]


def _ruled_cols(c, data, y, accent, line):
    """Two ruled submitted-by/to columns (original ruled_cols). Names
    wrap, detail lines fit to the column; height grows if needed."""
    cw = (R - X - 80) // 2
    prepared = []
    for head, name, lines in _people(data):
        name_lines = wrap_text(c, name, sans_sb(55), cw)
        prepared.append((head, name_lines, lines))
    tall = any(len(nl) > 1 or len(dl) > 3 for _, nl, dl in prepared)
    name_dy, det_dy, gap = (64, 68, 24) if tall else (72, 82, 38)
    # default: name at +142, details at +252 (= 142 + 72 + 38)
    starts = [142 + name_dy * len(nl) + gap for _, nl, _ in prepared]
    h = max(500 if tall else 560,
            max(s + det_dy * max(0, len(dl) - 1) + 70
                for s, (_, _, dl) in zip(starts, prepared)))
    for i, (head, name_lines, lines) in enumerate(prepared):
        x = X + i * (cw + 80)
        c.d.line([x, y, x + cw, y], fill=accent, width=6)
        c.text(x, y + 52, head,
               fit_font(c, head, sans_b, 38, cw, spacing=6),
               accent, spacing=6)
        yy = y + 142
        for ln in name_lines:
            c.text(x, yy, ln, sans_sb(55), INK)
            yy += name_dy
        yy = y + starts[i]
        for ln in lines:
            c.text(x, yy, ln, fit_font(c, ln, sans, 49, cw), MUT)
            yy += det_dy
    return y + h


def _tall(data):
    return (len(data.title_lines) > 3
            or len(data.submitted_by_details) > 3
            or len(data.submitted_to_details) > 3)


def render(data):
    c = Canvas(PAL.bg)
    _mast_left(c, data, SKY)
    d = c.d
    d.line([X, 930, R, 930], fill=SKYL, width=3)
    d.rectangle([X, 927, X + 190, 934], fill=SKY2)
    tall = _tall(data)
    y = _title_left(c, data, 1120, SKY)
    y += 90 if tall else 120
    y = _course_pill(c, data, y, SKY, SKYT, SKY)
    y += 160 if tall else 230
    y = _ruled_cols(c, data, y, SKY, SKYL)
    # symmetric shallow horizon arc, endpoints level, apex centre
    pts = [(x, 3220 - 34 * math.sin((x - X) / (R - X) * math.pi))
           for x in range(X, R + 1, 16)]
    d.line(pts, fill=(110, 175, 220), width=7, joint="curve")
    # small orange sun semicircle sitting on arc at right third
    sx = X + int((R - X) * 2 / 3)
    sy = 3220 - 34 * math.sin(2 / 3 * math.pi)
    d.pieslice([sx - 52, sy - 52, sx + 52, sy + 52],
               start=180, end=360, fill=(222, 140, 52))
    d.line([sx - 52, sy, sx + 52, sy], fill=(222, 140, 52), width=6)
    fnt = fit_font(c, data.motto, serif_i, 56, R - X - 300)
    c.center(data.motto, 3280, fnt, SKY)
    tw = c.text_width(data.motto, fnt)
    for dx in (-tw / 2 - 72, tw / 2 + 72):
        px, py = W // 2 + dx, 3314
        d.polygon([(px, py - 14), (px + 14, py), (px, py + 14),
                   (px - 14, py)], fill=(196, 122, 31))
    if data.date:
        c.center(data.date, 3372,
                 fit_font(c, data.date, sans, 44, R - X), MUT)
    return c.img
