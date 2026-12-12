import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, paste_logo, sans, sans_b, sans_sb,
                  black, serif_sb, serif_i, fit_font, wrap_text)

TERRA = (190, 105, 66)
BROWN = (74, 52, 40)
PAL = Palette(bg=(250, 243, 232), primary=BROWN, accent=TERRA,
              ink=(58, 42, 34), muted=(120, 92, 72), line=(220, 195, 165),
              tint=(233, 220, 198))
META = {"id": "v05", "name": "Arch, logo in arch",
        "tags": ["arch", "centred", "warm", "serif"],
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
    d.rounded_rectangle([340, 220, W - 340, 1080], radius=620,
                        fill=(233, 220, 198))
    d.rounded_rectangle([400, 280, W - 400, 1080], radius=560,
                        outline=TERRA, width=4)
    paste_logo(c.img, W // 2, 300, 320)
    c.refresh()
    d = c.d
    y = 660
    for ln in data.university_lines:
        up = ln.upper()
        c.center(up, y, fit_font(c, up, serif_sb, 72, W - 680), BROWN)
        y += 105
    y += 10
    dept = data.department
    if dept.startswith("Department of "):
        dept = dept[len("Department of "):]
    c.center(dept, y, fit_font(c, dept, sans, 50, W - 680), (140, 105, 82))
    y += 300
    c.center(data.eyebrow,
             y, fit_font(c, data.eyebrow, sans_b, 46, W - 680, spacing=14),
             TERRA, spacing=14)
    y += 130
    tall = len(data.title_lines) > 3
    tsize, tdy = (84, 116) if tall else (96, 132)
    for line in data.title_lines:
        c.center(line, y, fit_font(c, line, serif_sb, tsize, W - 560),
                 (58, 42, 34))
        y += tdy
    y += 80
    d.line([W // 2 - 360, y, W // 2 + 360, y], fill=TERRA, width=4)
    y += 100
    c.center(data.course_code,
             y, fit_font(c, data.course_code, black, 84, W - 680), TERRA)
    y += 125
    course_lines = wrap_text(c, data.course_name, sans(50), W - 680)
    for ln in course_lines:
        c.center(ln, y, sans(50), (120, 92, 72))
        y += 62
    y += 220 - 62
    mid = W // 2
    people = [(mid - 470, data.submitted_by_label, data.submitted_by,
               _combined(c, data.submitted_by_details, " · ", sans(47), 880)),
              (mid + 470, data.submitted_to_label, data.submitted_to,
               _combined(c, data.submitted_to_details, ", ", sans(47), 880))]
    max_dl = max(len(dl) for _, _, _, dl in people)
    ddy = 76 if max_dl <= 2 else 64
    d.line([mid, y, mid, y + max(470, 190 + ddy * max_dl + 20)],
           fill=(220, 195, 165), width=3)
    for cx, head, name, dl in people:
        c.center(head, y, fit_font(c, head, sans_b, 40, 880, spacing=7),
                 TERRA, spacing=7, cx=cx)
        c.center(name, y + 95, fit_font(c, name, sans_sb, 56, 880),
                 (58, 42, 34), cx=cx)
        yy = y + 190
        for ln in dl:
            c.center(ln, yy, sans(47), (120, 92, 72), cx=cx)
            yy += ddy
    c.center(data.motto, H - 340,
             fit_font(c, data.motto, serif_i, 52, W - 680), (160, 120, 88))
    if data.date:
        c.center(data.date, H - 240,
                 fit_font(c, data.date, sans, 44, W - 680), (160, 120, 88))
    return c.img
