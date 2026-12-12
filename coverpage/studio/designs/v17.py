import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, INK, MUT, LINE, TINT,
                  paste_logo, sans, sans_b, sans_sb, black, serif_sb,
                  serif_i, fit_font, wrap_text)

PAL = Palette()
META = {"id": "v17", "name": "Sidebar, logo top of sidebar",
        "tags": ["sidebar", "tint", "minimal"],
        "palette": PAL.as_dict()}


def render(data):
    c = Canvas()
    d = c.d
    d.rectangle([W - 760, 0, W, H], fill=TINT)
    d.rectangle([W - 760, 0, W - 746, H], fill=TEAL)
    X = 320
    LEFT_W = W - 760 - X - 60  # usable width left of the sidebar
    y = 340
    c.text(X, y, 'RUET · CSE', sans_b(44), TEAL, spacing=9)
    y += 120
    for ln in data.university_lines:
        c.text(X, y, ln, fit_font(c, ln, serif_sb, 72, LEFT_W), NAVY)
        y += 105
    y += 125
    for ln in wrap_text(c, data.department, sans(50), 700):
        c.text(X, y, ln, fit_font(c, ln, sans, 50, LEFT_W), MUT)
        y += 78
    # extra gap compensates for the 2-line university (original split it
    # over 3 lines), keeping the eyebrow at its original height
    y += 365
    c.text(X, y, data.eyebrow,
           fit_font(c, data.eyebrow, sans_b, 46, LEFT_W, spacing=12),
           TEAL, spacing=12)
    y += 130
    tall = len(data.title_lines) > 3
    tsize, tdy = (100, 129) if tall else (112, 145)
    for line in data.title_lines:
        c.text(X, y, line, fit_font(c, line, black, tsize, LEFT_W), INK)
        y += tdy
    y += 130
    c.text(X, y, data.motto,
           fit_font(c, data.motto, serif_i, 52, LEFT_W), MUT)
    if data.date:
        c.text(X, y + 85, data.date,
               fit_font(c, data.date, sans, 44, LEFT_W), MUT)
    paste_logo(c.img, W - 380, 150, 400)
    c.refresh()
    d = c.d
    SX = W - 620
    SW = W - 120 - SX  # sidebar text width (original lines ran to ~2340)
    sy = 660

    def side(head, rows):
        nonlocal sy
        c.text(SX, sy, head,
               fit_font(c, head, sans_b, 38, SW, spacing=6), TEAL, spacing=6)
        sy += 90
        for s, fnt, fill in rows:
            c.text(SX, sy, s, fnt, fill)
            sy += 80
        sy += 95
        d.line([SX, sy - 50, W - 160, sy - 50], fill=LINE, width=3)

    course_rows = [(data.course_code,
                    fit_font(c, data.course_code, black, 64, SW), NAVY)]
    course_rows += [(ln, sans(46), MUT)
                    for ln in wrap_text(c, data.course_name, sans(46), SW)]
    side('COURSE', course_rows)

    def person_rows(name, details):
        rows = [(ln, sans_sb(56), INK)
                for ln in wrap_text(c, name, sans_sb(56), SW)]
        for det in details:
            rows += [(ln, sans(48), MUT)
                     for ln in wrap_text(c, det, sans(48), SW)]
        return rows

    side(data.submitted_by_label,
         person_rows(data.submitted_by, data.submitted_by_details))
    side(data.submitted_to_label,
         person_rows(data.submitted_to, data.submitted_to_details))
    return c.img
