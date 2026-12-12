"""v53 Brown — open-book lines motif, outlined course box with
session, stacked ledger rows."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, black, fit_font, paste_logo, sans, sans_b, sans_sb, serif_i, serif_sb, wrap_text)

INK = (30, 34, 44)
MUT = (108, 112, 122)
X, R = 340, W - 340

BR = (92, 61, 36)
BR2 = (138, 96, 62)
TAN = (247, 240, 231)
BLINE = (228, 214, 196)

PAL = Palette(bg=(255, 255, 255), primary=BR, accent=BR2, ink=INK,
              muted=MUT, line=BLINE, tint=TAN)

META = {"id": "v53", "name": "Brown",
        "tags": ["theme", "brown", "ledger", "open-book"],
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
    _mast_left(c, data, BR)
    d = c.d
    # open book: two pages meeting at sharp centre cusp, outer page edges
    for off, col in [(0, BR2), (52, (190, 158, 124)), (118, (214, 192, 164))]:
        pts = [(x, 920 + off + 150 * ((x - X) / (W // 2 - X)) ** 2)
               for x in range(X, W // 2 + 1, 16)]
        d.line(pts, fill=col, width=6, joint="curve")
        pts = [(x, 920 + off + 150 * ((R - x) / (R - W // 2)) ** 2)
               for x in range(W // 2, R + 1, 16)]
        d.line(pts, fill=col, width=6, joint="curve")
        d.line([X, 920 + off, X, 920 + off + 86], fill=col, width=5)
        d.line([R, 920 + off, R, 920 + off + 86], fill=col, width=5)
    d.line([W // 2, 1070, W // 2, 1180], fill=BR, width=7)
    tall = _tall(data)
    y = _title_left(c, data, 1300, BR2)
    y += 50 if tall else 100
    sess = _session(data)
    name_w = 1298 if sess else R - X - 164
    name_lines = wrap_text(c, data.course_name, sans(48), name_w)
    if len(name_lines) == 1:
        box_h, y_course, y_code, y_name = 330, 54, 122, 246
    else:
        y_course, y_code, y_name = 40, 104, 224
        box_h = y_name + 60 * (len(name_lines) - 1) + 76
    d.rounded_rectangle([X, y, R, y + box_h], radius=32,
                        fill=(255, 255, 255), outline=BR2, width=4)
    c.text(X + 82, y + y_course, "COURSE", sans_b(40), BR2, spacing=10)
    c.text(X + 82, y + y_code, data.course_code,
           fit_font(c, data.course_code, black, 92, name_w), BR)
    yy = y + y_name
    for ln in name_lines:
        c.text(X + 82, yy, ln, sans(48), MUT)
        yy += 60
    if sess:
        c.text(X + 1420, y + 120, sess[0], sans_b(38), BR2, spacing=6)
        c.text(X + 1420, y + 190, sess[1],
               fit_font(c, sess[1], sans_sb, 52, R - (X + 1420)), INK)
    y += box_h + (80 if tall else 160)
    rows = [(data.submitted_by_label, data.submitted_by,
             "  ·  ".join(data.submitted_by_details)),
            (data.submitted_to_label, data.submitted_to,
             "  ·  ".join(data.submitted_to_details))]
    for head, name, detail in rows:
        # fit on one line when the shrink is mild, else wrap at full size
        fitted = fit_font(c, detail, sans, 47, R - (X + 560))
        if fitted.size >= 40:
            det_lines, det_font = [detail], fitted
        else:
            det_lines = wrap_text(c, detail, sans(47), R - (X + 560))
            det_font = sans(47)
        row_h = max(272, 138 + 58 * (len(det_lines) - 1) + 75)
        d.line([X, y, R, y], fill=BLINE, width=3)
        c.text(X, y + 48, head,
               fit_font(c, head, sans_b, 38, 520, spacing=6),
               BR2, spacing=6)
        c.text(X + 560, y + 36, name,
               fit_font(c, name, serif_sb, 64, R - (X + 560)), INK)
        yy = y + 138
        for ln in det_lines:
            c.text(X + 560, yy, ln, det_font, MUT)
            yy += 58
        y += row_h
    d.line([X, y, R, y], fill=BLINE, width=3)
    _motto(c, data, 3230, BR2, BLINE)
    return c.img
