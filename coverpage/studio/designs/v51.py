"""v51 Purple — deep plum, gear node on the masthead rule, ruled course row and ruled columns, no pill."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, black, fit_font, paste_logo, sans, sans_b, sans_sb, serif_i, serif_sb, wrap_text)

INK = (30, 34, 44)
MUT = (108, 112, 122)
X, R = 340, W - 340

PLUM = (62, 51, 85)
PLUM2 = (104, 86, 132)
PLINE = (220, 213, 232)

PAL = Palette(bg=(255, 255, 255), primary=PLUM, accent=PLUM2, ink=INK,
              muted=MUT, line=PLINE, tint=(244, 241, 249))

META = {"id": "v51", "name": "Purple",
        "tags": ["theme", "purple", "plum", "ruled", "gear"],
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


def _session(data):
    """('Session', '2024-2025') pulled from the submitted-by details,
    or None when no Session detail is present."""
    for ln in data.submitted_by_details:
        if ln.lower().startswith("session"):
            label, _, value = ln.partition(":")
            if value.strip():
                return label.strip(), value.strip()
    return None


def _tall(data):
    return (len(data.title_lines) > 3
            or len(data.submitted_by_details) > 3
            or len(data.submitted_to_details) > 3)


def render(data):
    c = Canvas(PAL.bg)
    _mast_left(c, data, PLUM)
    d = c.d
    d.line([X, 930, R - 90, 930], fill=PLINE, width=3)
    d.rectangle([X, 927, X + 190, 934], fill=PLUM2)
    # small complete gear node on rule, clear of logo
    gx, gy, gr = R - 46, 930, 34
    for a in range(0, 360, 30):
        d.line([gx + (gr - 8) * math.cos(math.radians(a)),
                gy + (gr - 8) * math.sin(math.radians(a)),
                gx + (gr + 12) * math.cos(math.radians(a)),
                gy + (gr + 12) * math.sin(math.radians(a))],
               fill=PLUM, width=10)
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], outline=PLUM, width=7)
    d.ellipse([gx - 10, gy - 10, gx + 10, gy + 10], fill=PLUM)
    tall = _tall(data)
    y = _title_left(c, data, 1160, PLUM2)
    y += 90 if tall else 140
    # course as ruled row, not pill
    d.line([X, y, R, y], fill=PLINE, width=3)
    c.text(X, y + 52, "COURSE", sans_b(40), PLUM2, spacing=10)
    c.text(X, y + 128,
           data.course_code,
           fit_font(c, data.course_code, black, 96, 580), PLUM)
    sess = _session(data)
    name_w = 740 if sess else R - (X + 620)
    name_lines = wrap_text(c, data.course_name, sans(50), name_w)
    yy = y + 168
    for ln in name_lines:
        c.text(X + 620, yy, ln, sans(50), MUT)
        yy += 70
    if sess:
        c.text(X + 1420, y + 168, sess[0], sans_b(38), PLUM2, spacing=6)
        c.text(X + 1420, y + 232, sess[1],
               fit_font(c, sess[1], sans_sb, 52, R - (X + 1420)), INK)
    y += max(390, 168 + 70 * (len(name_lines) - 1) + 82)
    y += 120 if tall else 210
    y = _ruled_cols(c, data, y, PLUM2, PLINE)
    _motto(c, data, 3230, PLUM2, PLINE)
    return c.img
