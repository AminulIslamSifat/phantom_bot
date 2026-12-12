"""v52 Gold — centred, bridge-cable divider, serif title, outlined
course pill, ruled columns."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, black, fit_font, paste_logo, sans, sans_b, sans_sb, serif_i, serif_sb, wrap_text)

INK = (30, 34, 44)
MUT = (108, 112, 122)
X, R = 340, W - 340

GOLD = (138, 109, 47)
GOLD2 = (186, 148, 78)
GLINE = (230, 218, 190)
CHAR = (52, 46, 36)

PAL = Palette(bg=(255, 255, 255), primary=CHAR, accent=GOLD, ink=INK,
              muted=MUT, line=GLINE, tint=(246, 238, 218))

META = {"id": "v52", "name": "Gold",
        "tags": ["theme", "gold", "centred", "serif", "bridge"],
        "palette": PAL.as_dict()}


def _mast_center(c, data, deep):
    """Centred logo, university caps, department (original mast_center)."""
    paste_logo(c.img, W // 2, 210, 460)
    c.refresh()
    y = 210 + 460 + 80
    uni = data.university_upper
    c.center(uni, y, fit_font(c, uni, serif_sb, 59, R - X), deep)
    y += 106
    c.center(data.department,
             y, fit_font(c, data.department, sans, 51, R - X), MUT)
    return y + 92


def _title_center(c, data, y, accent):
    """Centred eyebrow + serif title (original title_center, serif)."""
    c.center(data.eyebrow, y,
             fit_font(c, data.eyebrow, sans_b, 47, R - X, spacing=16),
             accent, spacing=16)
    y += 150
    size, dy = 118, 158
    if len(data.title_lines) > 3:
        size -= 12
        dy -= 16
    for ln in data.title_lines:
        c.center(ln, y, fit_font(c, ln, serif_sb, size, R - X), INK)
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
    y = _mast_center(c, data, CHAR)
    d = c.d
    # suspension bridge divider (towers, cable clearing deck, hangers)
    deck, tx0, tx1, ttop = y + 190, X + 320, R - 320, y + 10

    def cy52(x):
        t = (x - tx0) / (tx1 - tx0)
        return ttop + 104 * (1 - (2 * t - 1) ** 2)

    d.line([X, deck, tx0, ttop], fill=(190, 168, 120), width=4)
    d.line([tx1, ttop, R, deck], fill=(190, 168, 120), width=4)
    d.line([(x, cy52(x)) for x in range(tx0, tx1 + 1, 14)],
           fill=GOLD, width=6, joint="curve")
    for hx in range(tx0 + 150, tx1, 150):
        d.line([hx, cy52(hx), hx, deck], fill=(205, 190, 155), width=4)
    for tx in (tx0, tx1):
        d.line([tx, ttop, tx, deck], fill=CHAR, width=10)
    d.line([X, deck, R, deck], fill=GOLD, width=5)
    y += 280
    tall = _tall(data)
    y = _title_center(c, data, y, GOLD)
    y += 70 if tall else 120
    pill_top = y
    y = _course_pill(c, data, y, GOLD, (246, 238, 218), CHAR, centered=True)
    # gold outline around the pill (original drew it over the tint)
    d.rounded_rectangle([X, pill_top, R, y],
                        radius=32, outline=GOLD2, width=3)
    y += 100 if tall else 190
    y = _ruled_cols(c, data, y, GOLD, GLINE)
    _motto(c, data, 3230, GOLD, GLINE)
    return c.img
