import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, INK, MUT, LINE,
                  paste_logo, sans, sans_b, sans_sb, black, serif_sb,
                  serif_i, fit_font, wrap_text)

PAL = Palette(bg=(253, 252, 249))
META = {"id": "v16", "name": "Elegant, logo top centre",
        "tags": ["elegant", "centred", "framed", "serif"],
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
    c = Canvas(PAL.bg)
    d = c.d
    d.rectangle([130, 130, W - 130, H - 130], outline=NAVY, width=3)
    for cx, cy in [(130, 130), (W - 130, 130), (130, H - 130),
                   (W - 130, H - 130)]:
        d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=TEAL)
    paste_logo(c.img, W // 2, 215, 350)
    c.refresh()
    d = c.d
    y = 615
    c.center(data.motto, y, fit_font(c, data.motto, serif_i, 56, W - 480),
             TEAL)
    y += 140
    for ln in data.university_lines:
        up = ln.upper()
        c.center(up, y, fit_font(c, up, serif_sb, 86, W - 480), NAVY)
        y += 120
    y += 15
    c.center(data.department, y,
             fit_font(c, data.department, sans, 50, W - 480), MUT)
    y += 140
    d.line([W // 2 - 380, y, W // 2 - 50, y], fill=TEAL, width=4)
    d.line([W // 2 + 50, y, W // 2 + 380, y], fill=TEAL, width=4)
    d.ellipse([W // 2 - 16, y - 16, W // 2 + 16, y + 16], fill=NAVY)
    y += 175
    c.center(data.eyebrow, y,
             fit_font(c, data.eyebrow, sans_b, 50, W - 480, spacing=16),
             TEAL, spacing=16)
    y += 145
    tall = len(data.title_lines) > 3
    tsize, tdy = (96, 132) if tall else (108, 148)
    for line in data.title_lines:
        c.center(line, y, fit_font(c, line, serif_sb, tsize, W - 480), INK)
        y += tdy
    y += 100
    c.center(data.course_code, y,
             fit_font(c, data.course_code, black, 86, W - 480), NAVY)
    y += 130
    course_lines = wrap_text(c, data.course_name, sans(52), W - 680)
    for ln in course_lines:
        c.center(ln, y, sans(52), MUT)
        y += 66
    y += 240 - 66
    mid = W // 2
    people = [(mid - 490, data.submitted_by_label, data.submitted_by,
               _combined(c, data.submitted_by_details, " · ", sans(48), 920)),
              (mid + 490, data.submitted_to_label, data.submitted_to,
               _combined(c, data.submitted_to_details, ", ", sans(48), 920))]
    max_dl = max(len(dl) for _, _, _, dl in people)
    ddy = 82 if max_dl <= 2 else 70
    d.line([mid, y, mid, y + max(520, 215 + ddy * max_dl + 20)],
           fill=LINE, width=3)
    for cx, head, name, dl in people:
        c.center(head, y, fit_font(c, head, sans_b, 40, 920, spacing=7),
                 TEAL, spacing=7, cx=cx)
        c.center(name, y + 105, fit_font(c, name, sans_sb, 58, 920), INK,
                 cx=cx)
        yy = y + 215
        for ln in dl:
            c.center(ln, yy, sans(48), MUT, cx=cx)
            yy += ddy
    if data.date:
        c.center(data.date, H - 280,
                 fit_font(c, data.date, sans, 46, W - 480), MUT)
    return c.img
