"""v54 Dark Green — arched windows divider, course pill, cards."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, black, fit_font, paste_logo, sans, sans_b, sans_sb, serif_i, serif_sb, wrap_text)

INK = (30, 34, 44)
MUT = (108, 112, 122)
X, R = 340, W - 340

GRN = (20, 71, 58)
GRN2 = (46, 110, 84)
SAGE = (234, 242, 237)
GLN = (205, 224, 212)

PAL = Palette(bg=(255, 255, 255), primary=GRN, accent=GRN2, ink=INK,
              muted=MUT, line=GLN, tint=SAGE)

META = {"id": "v54", "name": "Dark Green",
        "tags": ["theme", "green", "arches", "cards"],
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


def _cards(c, data, y, accent, line):
    """Two outlined submitted-by/to cards (original cards). Names wrap,
    detail lines fit to the card; height grows for long content."""
    cw = (R - X - 60) // 2
    prepared = []
    for head, name, lines in _people(data):
        name_lines = wrap_text(c, name, sans_sb(54), cw - 120)
        prepared.append((head, name_lines, lines))
    tall = any(len(nl) > 1 or len(dl) > 3 for _, nl, dl in prepared)
    name_dy, det_dy, gap = (64, 68, 24) if tall else (72, 82, 38)
    starts = [152 + name_dy * len(nl) + gap for _, nl, _ in prepared]
    h = max(500 if tall else 560,
            max(s + det_dy * max(0, len(dl) - 1) + 70
                for s, (_, _, dl) in zip(starts, prepared)))
    for i, (head, name_lines, lines) in enumerate(prepared):
        x = X + i * (cw + 60)
        c.d.rounded_rectangle([x, y, x + cw, y + h], radius=30,
                              fill=(255, 255, 255), outline=line, width=3)
        c.text(x + 60, y + 60, head,
               fit_font(c, head, sans_b, 38, cw - 120, spacing=6),
               accent, spacing=6)
        yy = y + 152
        for ln in name_lines:
            c.text(x + 60, yy, ln, sans_sb(54), INK)
            yy += name_dy
        yy = y + starts[i]
        for ln in lines:
            c.text(x + 60, yy, ln,
                   fit_font(c, ln, sans, 49, cw - 120), MUT)
            yy += det_dy
    return y + h


def _motto(c, data, y, accent, line):
    """Motto flanked by rules and diamonds (original motto); the date,
    when given, sits small beneath it."""
    fnt = fit_font(c, data.motto, serif_i, 55, R - X - 260)
    tw = c.text_width(data.motto, fnt)
    cy = y + 35
    c.d.line([X, cy, W // 2 - tw / 2 - 58, cy], fill=line, width=3)
    c.d.line([W // 2 + tw / 2 + 58, cy, R, cy], fill=line, width=3)
    c.center(data.motto, y, fnt, MUT)
    for dx in (-tw / 2 - 58, tw / 2 + 58):
        px = W // 2 + dx
        c.d.polygon([(px, cy - 13), (px + 13, cy), (px, cy + 13),
                     (px - 13, cy)], fill=accent)
    if data.date:
        c.center(data.date, y + 92,
                 fit_font(c, data.date, sans, 44, R - X), MUT)


def _tall(data):
    return (len(data.title_lines) > 3
            or len(data.submitted_by_details) > 3
            or len(data.submitted_to_details) > 3)


def render(data):
    c = Canvas(PAL.bg)
    _mast_left(c, data, GRN)
    d = c.d
    # five arch windows
    aw, gap = 272, 62
    total = 5 * aw + 4 * gap
    sx, top = (W - total) // 2, 900
    for i in range(5):
        x = sx + i * (aw + gap)
        d.rounded_rectangle([x, top, x + aw, top + 320], radius=136,
                            fill=(242, 248, 244), outline=GRN2, width=5)
        d.rectangle([x, top + 136, x + aw, top + 320], fill=(242, 248, 244))
        d.line([x, top + 136, x, top + 320], fill=GRN2, width=5)
        d.line([x + aw, top + 136, x + aw, top + 320], fill=GRN2, width=5)
        # inner offset arch = actual opening
        ix, iw = x + 34, aw - 68
        d.rounded_rectangle([ix, top + 44, ix + iw, top + 320],
                            radius=iw // 2, fill=(255, 255, 255),
                            outline=(140, 180, 158), width=4)
        d.rectangle([ix, top + 44 + iw // 2, ix + iw, top + 320],
                    fill=(255, 255, 255))
        d.line([ix, top + 44 + iw // 2, ix, top + 320],
               fill=(140, 180, 158), width=4)
        d.line([ix + iw, top + 44 + iw // 2, ix + iw, top + 320],
               fill=(140, 180, 158), width=4)
        if i < 4:
            d.rectangle([x + aw + 17, top + 136, x + aw + 45, top + 320],
                        fill=GRN2)
    d.rectangle([X, top + 320, R, top + 342], fill=GRN)
    tall = _tall(data)
    y = _title_left(c, data, 1420, GRN2)
    y += 36 if tall else 72
    y = _course_pill(c, data, y, GRN2, SAGE, GRN)
    y += 55 if tall else 110
    y = _cards(c, data, y, GRN2, GLN)
    _motto(c, data, 3230, GRN2, GLN)
    return c.img

