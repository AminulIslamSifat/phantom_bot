"""v46 open book (crest motif), centred, no cards."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, INK, MUT, LINE, TINT,
                  paste_logo, sans, sans_b, sans_sb, black, serif_sb, serif_i,
                  fit_font, wrap_text)

PAL = Palette()
AMBER = (198, 132, 58)
PALE = (228, 238, 247)
PALE2 = (205, 224, 239)

META = {"id": "v46", "name": "open book (crest motif), centred, no cards",
        "tags": ["centred", "open-book", "no-cards", "amber"],
        "palette": PAL.as_dict()}


def _masthead_center(c, logo_y, logo_h, data):
    paste_logo(c.img, W // 2, logo_y, logo_h)
    c.refresh()
    y = logo_y + logo_h + 80
    uni = data.university_upper
    c.center(uni, y, fit_font(c, uni, serif_sb, 58, W - 680), NAVY)
    y += 102
    c.center(data.department, y,
             fit_font(c, data.department, sans, 50, W - 680), MUT)
    return y + 110


def render(data):
    c = Canvas(PAL.bg)
    d = c.d
    y = _masthead_center(c, 190, 430, data)
    d = c.d
    d.line([700, y, W - 700, y], fill=LINE, width=3)
    d.polygon([(W // 2, y - 13), (W // 2 + 13, y), (W // 2, y + 13),
               (W // 2 - 13, y)], fill=AMBER)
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
    y += 90
    c.center(data.course_code, y,
             fit_font(c, data.course_code, black, 96, W - 680), NAVY)
    y += 150
    course_lines = wrap_text(c, data.course_name, sans(50), W - 680)
    for ln in course_lines:
        c.center(ln, y, sans(50), MUT)
        y += 68
    y += 260 - 68
    # two text columns, hairline between
    people = [(data.submitted_by_label, data.submitted_by,
               data.submitted_by_details),
              (data.submitted_to_label, data.submitted_to,
               data.submitted_to_details)]
    prepared = []
    for head, name, lines in people:
        name_lines = wrap_text(c, name, sans_sb(54), 920)
        detail_lines = []
        for ln in lines:
            detail_lines += wrap_text(c, ln, sans(48), 920)
        prepared.append((head, name_lines, detail_lines))
    for i, (head, name_lines, detail_lines) in enumerate(prepared):
        cx = 740 if i == 0 else W - 740
        c.center(head, y, fit_font(c, head, sans_b, 38, 920, spacing=6),
                 TEAL, spacing=6, cx=cx)
        yy = y + 88
        for ln in name_lines:
            c.center(ln, yy, sans_sb(54), INK, cx=cx)
            yy += 72
        yy = y + 190 + 72 * (len(name_lines) - 1)
        for ln in detail_lines:
            c.center(ln, yy, sans(48), MUT, cx=cx)
            yy += 78
    col_bottom = y + 190 + max(
        72 * (len(nl) - 1) + 78 * len(dl) for _, nl, dl in prepared)
    d.line([W // 2, y + 10, W // 2, max(y + 430, col_bottom - 6)],
           fill=LINE, width=3)
    # open-book page curves footer
    for off, col in [(0, PALE2), (46, PALE), (92, (238, 244, 249))]:
        pts = []
        for x in range(0, W + 1, 20):
            t = x / W
            yy = 3080 + off - 150 * math.sin(math.pi * t) + 55 * abs(t - 0.5) * 2
            pts.append((x, yy))
        d.polygon(pts + [(W, H), (0, H)], fill=col)
    for off in (30, 80, 130):
        pts = [(x, 3120 + off - 130 * math.sin(math.pi * x / W))
               for x in range(420, W - 419, 20)]
        d.line(pts, fill=(170, 198, 220), width=4, joint='curve')
    d.line([W // 2, 3030, W // 2, 3155], fill=(170, 198, 220), width=4)
    d.line([W // 2, 3360 if data.date else 3275, W // 2, H],
           fill=(170, 198, 220), width=4)
    c.center(data.motto, 3185,
             fit_font(c, data.motto, serif_i, 56, W - 680), NAVY)
    if data.date:
        c.center(data.date, 3280, sans(44), MUT)
    return c.img
