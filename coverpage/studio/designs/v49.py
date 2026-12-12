"""v49 editorial rules."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, INK, MUT, LINE, TINT,
                  paste_logo, sans, sans_b, sans_sb, black, serif_sb, serif_i,
                  fit_font, wrap_text)

PAL = Palette()
AMBER = (198, 132, 58)

META = {"id": "v49", "name": "editorial rules",
        "tags": ["centred", "editorial", "rules", "columns"],
        "palette": PAL.as_dict()}


def _motto(c, data, y, X=340, R=None):
    R = W - X if R is None else R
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
    paste_logo(c.img, W // 2, 170, 400)
    c.refresh()
    d = c.d
    y = 660
    d.line([340, y, 980, y], fill=NAVY, width=5)
    d.line([1500, y, 2140, y], fill=NAVY, width=5)
    c.center('RUET · CSE', y - 28, sans_b(44), TEAL, spacing=10)
    y += 110
    uni = data.university
    c.center(uni, y, fit_font(c, uni, serif_sb, 62, W - 680), NAVY)
    y += 102
    c.center(data.department, y,
             fit_font(c, data.department, sans, 50, W - 680), MUT)
    y += 130
    d.line([340, y, 2140, y], fill=LINE, width=3)
    d.line([340, y + 16, 2140, y + 16], fill=LINE, width=2)
    y += 170
    # centred title block
    c.center(data.eyebrow, y,
             fit_font(c, data.eyebrow, sans_b, 46, W - 680, spacing=14),
             TEAL, spacing=14)
    y += 130
    size, dy = (106, 137) if len(data.title_lines) > 3 else (118, 153)
    for line in data.title_lines:
        c.center(line, y, fit_font(c, line, black, size, W - 680), INK)
        y += dy
    y += 70
    c.center(data.course_code, y,
             fit_font(c, data.course_code, black, 96, W - 680), NAVY)
    y += 150
    course_lines = wrap_text(c, data.course_name, sans(50), W - 680)
    for ln in course_lines:
        c.center(ln, y, sans(50), MUT)
        y += 68
    y += 220 - 68
    # three editorial columns; SESSION column is pulled from the
    # submitted-by details (Session:/Section:) as in the original
    details = list(data.submitted_by_details)
    session = next((ln.split(":", 1)[1].strip() for ln in details
                    if ln.lower().startswith("session")), "")
    section = next((ln for ln in details
                    if ln.lower().startswith("section")), "")
    by_rest = [ln for ln in details
               if not ln.lower().startswith("session")]
    columns = [
        ("SESSION", session or (details[-1] if details else ""),
         section),
        (data.submitted_by_label, data.submitted_by,
         "  ·  ".join(by_rest)),
        (data.submitted_to_label, data.submitted_to,
         data.submitted_to_details_joined),
    ]
    for i, (head, value, detail) in enumerate(columns):
        cx = 640 + i * 600
        c.center(head, y, fit_font(c, head, sans_b, 36, 560, spacing=5),
                 TEAL, spacing=5, cx=cx)
        value_lines = wrap_text(c, value, sans_sb(44), 560) if value else []
        yy = y + 86
        for ln in value_lines:
            c.center(ln, yy, sans_sb(44), INK, cx=cx)
            yy += 60
        if detail:
            yy = y + 86 + 60 * len(value_lines) + 12
            for ln in wrap_text(c, detail, sans(42), 560):
                c.center(ln, yy, sans(42), MUT, cx=cx)
                yy += 60
    y = _motto(c, data, 3180)
    if data.date:
        c.center(data.date, y, sans(44), MUT)
    return c.img
