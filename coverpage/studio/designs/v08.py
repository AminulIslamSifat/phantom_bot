import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, INK, MUT, LINE, TINT,
                  paste_logo, sans, sans_b, sans_sb, black, serif_sb,
                  serif_i, fit_font, wrap_text)

PAL = Palette()
META = {"id": "v08", "name": "Formal centred, logo top centre",
        "tags": ["formal", "centred", "framed", "serif"],
        "palette": PAL.as_dict()}


def _combined(c, details, sep, fnt, max_w):
    if not details:
        return []
    rows = [details[0]] + ([sep.join(details[1:])] if len(details) > 1
                            else [])
    out = []
    for row in rows:
        out += wrap_text(c, row, fnt, max_w)
    return out


def render(data):
    c = Canvas()
    d = c.d
    d.rectangle([120, 120, W - 120, H - 120], outline=NAVY, width=4)
    d.rectangle([150, 150, W - 150, H - 150], outline=LINE, width=2)
    paste_logo(c.img, W // 2, 220, 360)
    c.refresh()
    d = c.d
    y = 630
    c.center(data.motto, y, fit_font(c, data.motto, serif_i, 56, W - 480),
             TEAL)
    y += 135
    for ln in data.university_lines:
        up = ln.upper()
        c.center(up, y, fit_font(c, up, serif_sb, 84, W - 480), NAVY)
        y += 118
    y += 12
    c.center(data.department, y,
             fit_font(c, data.department, sans, 50, W - 480), MUT)
    y += 140
    d.line([W // 2 - 360, y, W // 2 + 360, y], fill=TEAL, width=4)
    y += 155
    c.center(data.eyebrow, y,
             fit_font(c, data.eyebrow, sans_b, 52, W - 480, spacing=16),
             TEAL, spacing=16)
    y += 145
    tall = len(data.title_lines) > 3
    tsize, tdy = (92, 124) if tall else (104, 140)
    for line in data.title_lines:
        c.center(line, y, fit_font(c, line, black, tsize, W - 480), INK)
        y += tdy
    y += 100
    course_lines = wrap_text(c, data.course_name, sans(50), 1300)
    card_h = 300 + 62 * (len(course_lines) - 1)
    d.rounded_rectangle([W // 2 - 720, y, W // 2 + 720, y + card_h],
                        radius=36, fill=TINT)
    c.center(data.course_code, y + 48,
             fit_font(c, data.course_code, black, 84, 1300), NAVY)
    yy = y + 175
    for ln in course_lines:
        c.center(ln, yy, sans(50), MUT)
        yy += 62
    y += card_h + (150 if tall else 220)
    mid = W // 2
    people = [(mid - 480, data.submitted_by_label, data.submitted_by,
               _combined(c, data.submitted_by_details, " · ", sans(48), 900)),
              (mid + 480, data.submitted_to_label, data.submitted_to,
               _combined(c, data.submitted_to_details, ", ", sans(48), 900))]
    max_dl = max(len(dl) for _, _, _, dl in people)
    ddy = 80 if max_dl <= 2 else 68
    d.line([mid, y, mid, y + max(500, 205 + ddy * max_dl + 20)],
           fill=LINE, width=3)
    for cx, head, name, dl in people:
        c.center(head, y, fit_font(c, head, sans_b, 40, 900, spacing=7),
                 TEAL, spacing=7, cx=cx)
        c.center(name, y + 100, fit_font(c, name, sans_sb, 58, 900), INK,
                 cx=cx)
        yy = y + 205
        for ln in dl:
            c.center(ln, yy, sans(48), MUT, cx=cx)
            yy += ddy
    if data.date:
        c.center(data.date, H - 280,
                 fit_font(c, data.date, sans, 46, W - 480), MUT)
    return c.img
