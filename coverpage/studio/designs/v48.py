"""v48 circuit trace margin (CSE motif, soft)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, INK, MUT, LINE, TINT,
                  paste_logo, sans, sans_b, sans_sb, black, serif_sb, serif_i,
                  fit_font, wrap_text)

PAL = Palette()
AMBER = (198, 132, 58)
PALE2 = (205, 224, 239)
RING = (175, 202, 224)

META = {"id": "v48", "name": "circuit trace margin (CSE motif, soft)",
        "tags": ["left", "circuit", "margin", "stacked"],
        "palette": PAL.as_dict()}


def _motto(c, data, y, X, R):
    s = data.motto
    f = fit_font(c, s, serif_i, 54, R - X - 240)
    tw = c.text_width(s, f)
    cy = y + 34
    c.d.line([X, cy, W // 2 - tw / 2 - 56, cy], fill=LINE, width=3)
    c.d.line([W // 2 + tw / 2 + 56, cy, R, cy], fill=LINE, width=3)
    c.center(s, y, f, MUT)
    for dx in (-tw / 2 - 56, tw / 2 + 56):
        px = W // 2 + dx
        c.d.polygon([(px, cy - 13), (px + 13, cy), (px, cy + 13),
                     (px - 13, cy)], fill=AMBER)
    return y + 90


def render(data):
    c = Canvas(PAL.bg)
    d = c.d
    # circuit traces down left margin
    trace_x = [205, 270, 205, 270, 205]
    ys = [240, 760, 1280, 1800, 2320, 2840]
    for i in range(len(ys) - 1):
        x0 = trace_x[i % len(trace_x)]
        x1 = trace_x[(i + 1) % len(trace_x)]
        d.line([x0, ys[i], x0, (ys[i] + ys[i + 1]) // 2], fill=RING, width=5)
        d.line([x0, (ys[i] + ys[i + 1]) // 2, x1, (ys[i] + ys[i + 1]) // 2],
               fill=RING, width=5)
        d.line([x1, (ys[i] + ys[i + 1]) // 2, x1, ys[i + 1]],
               fill=RING, width=5)
        d.ellipse([x0 - 17, ys[i] - 17, x0 + 17, ys[i] + 17],
                  outline=TEAL, width=6, fill=(255, 255, 255))
    d.ellipse([205 - 20, 2840 - 20, 205 + 20, 2840 + 20], fill=AMBER)
    for yy, xx in [(1020, 380), (2060, 380)]:
        d.line([270, yy, xx, yy], fill=PALE2, width=5)
        d.ellipse([xx - 13, yy - 13, xx + 13, yy + 13], fill=TEAL)
    X = 440
    R = W - 300
    paste_logo(c.img, X + 210, 190, 400)
    c.refresh()
    d = c.d
    y = 270
    for line in data.university_lines:
        c.text(X + 500, y, line,
               fit_font(c, line, serif_sb, 68, R - (X + 500)), NAVY)
        y += 102
    dept_lines = wrap_text(c, data.department, sans(46), R - (X + 500))
    yy = y + 16
    for ln in dept_lines:
        c.text(X + 500, yy, ln, sans(46), MUT)
        yy += 64
    # title block (left, amber tick)
    y = 800
    d.rectangle([X, y + 14, X + 54, y + 22], fill=AMBER)
    c.text(X + 82, y, data.eyebrow,
           fit_font(c, data.eyebrow, sans_b, 46, R - (X + 82), spacing=12),
           TEAL, spacing=12)
    y += 132
    size, dy = (98, 127) if len(data.title_lines) > 3 else (110, 143)
    for line in data.title_lines:
        c.text(X, y, line, fit_font(c, line, black, size, R - X), INK)
        y += dy
    y += 70
    # course card
    course_lines = wrap_text(c, data.course_name, sans(48), R - X - 160)
    card_h = 330 + 68 * (len(course_lines) - 1)
    d.rounded_rectangle([X, y, R, y + card_h], radius=32, fill=TINT)
    c.text(X + 80, y + 52, "COURSE", sans_b(40), TEAL, spacing=10)
    c.text(X + 80, y + 122, data.course_code,
           fit_font(c, data.course_code, black, 90, R - X - 160), NAVY)
    yy = y + 246
    for ln in course_lines:
        c.text(X + 80, yy, ln, sans(48), MUT)
        yy += 68
    y += card_h + 150
    # stacked info rows instead of cards
    rows = [(data.submitted_by_label, data.submitted_by,
             data.submitted_by_details_joined),
            (data.submitted_to_label, data.submitted_to,
             data.submitted_to_details_joined)]
    for head, name, detail in rows:
        c.text(X, y, head,
               fit_font(c, head, sans_b, 38, R - X, spacing=6),
               TEAL, spacing=6)
        c.text(X, y + 84, name, fit_font(c, name, sans_sb, 56, R - X), INK)
        c.text(X, y + 178, detail, fit_font(c, detail, sans, 48, R - X), MUT)
        y += 300
        d.line([X, y - 40, R, y - 40], fill=LINE, width=3)
        y += 40
    y = _motto(c, data, 3180, X, R)
    if data.date:
        c.center(data.date, y, sans(44), MUT)
    return c.img
