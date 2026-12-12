import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, paste_logo, sans, sans_b, sans_sb,
                  black, serif_sb, serif_i, fit_font, wrap_text)

SLATE = (51, 65, 85); SLATE2 = (100, 116, 139); AMBER = (217, 151, 32)
INK38 = (30, 41, 59); MUT38 = (100, 116, 139); LINE38 = (226, 232, 240)
TINT38 = (241, 245, 249)
PAL = Palette(bg=(255, 255, 255), primary=SLATE, accent=AMBER, ink=INK38,
              muted=MUT38, line=LINE38, tint=TINT38)

META = {"id": "v38",
        "name": "Slate amber grid — monochrome grid, single amber accent",
        "tags": ["slate", "amber", "grid", "monochrome"],
        "palette": PAL.as_dict()}


def _tall(data):
    return (len(data.title_lines) > 3 or len(data.submitted_by_details) > 3
            or len(data.submitted_to_details) > 3)


def _course(c, data, X, y, RIGHT):
    lines = wrap_text(c, data.course_name, sans(47), RIGHT - X - 130)
    h = 310 + (len(lines) - 1) * 58
    c.d.rounded_rectangle([X, y, RIGHT, y + h], radius=28, fill=TINT38)
    c.text(X + 65, y + 42, 'COURSE', sans_b(40), SLATE, spacing=10)
    c.text(X + 65, y + 112, data.course_code,
           fit_font(c, data.course_code, black, 86, RIGHT - X - 130), INK38)
    yy = y + 228
    for ln in lines:
        c.text(X + 65, yy, ln, sans(47), MUT38); yy += 58
    return y + h


def _info(c, data, X, y, RIGHT):
    d = c.d; cw = (RIGHT - X - 60) // 2; tall = _tall(data)
    name_dy = 66 if tall else 72
    detail_dy = 66 if tall else 74
    people = []
    for head, name, lines in [
            (data.submitted_by_label, data.submitted_by,
             data.submitted_by_details),
            (data.submitted_to_label, data.submitted_to,
             data.submitted_to_details)]:
        name_lines = wrap_text(c, name, sans_sb(54), cw - 110)
        detail_lines = []
        for ln in lines:
            detail_lines += wrap_text(c, ln, sans(48), cw - 110)
        people.append((head, name_lines, detail_lines))
    starts = [132 + len(nl) * name_dy + 24 for _, nl, _ in people]
    h = max([500] + [s + len(dl) * detail_dy + 30
                     for s, (_, _, dl) in zip(starts, people)])
    for i, (head, name_lines, detail_lines) in enumerate(people):
        x = X + i * (cw + 60)
        d.rounded_rectangle([x, y, x + cw, y + h], radius=28,
                            fill=(255, 255, 255), outline=LINE38, width=3)
        d.rectangle([x, y + 28, x + 14, y + h - 28], fill=SLATE)
        c.text(x + 55, y + 48, head,
               fit_font(c, head, sans_b, 38, cw - 110, spacing=6),
               SLATE, spacing=6)
        yy = y + 132
        for ln in name_lines:
            c.text(x + 55, yy, ln, sans_sb(54), INK38); yy += name_dy
        yy = y + starts[i]
        for ln in detail_lines:
            c.text(x + 55, yy, ln, sans(48), MUT38); yy += detail_dy
    return y + h


def render(data):
    c = Canvas((255, 255, 255)); d = c.d
    for gx in range(0, W + 1, 155):
        d.line([gx, 0, gx, 980], fill=(238, 242, 247), width=3)
    for gy in range(0, 981, 155):
        d.line([0, gy, W, gy], fill=(238, 242, 247), width=3)
    d.rectangle([0, 980, W, 992], fill=AMBER)
    d.rounded_rectangle([310, 170, 870, 770], radius=24,
                        fill=(255, 255, 255), outline=LINE38, width=3)
    paste_logo(c.img, 590, 220, 460); c.refresh(); d = c.d
    c.text(980, 270, 'RUET · CSE', sans_b(46), AMBER, spacing=10)
    # original 3-line title-case university / 2-line department split
    uni_lines = wrap_text(c, data.university, serif_sb(70), 760)
    y = 375
    uni_dy = 90 if len(uni_lines) <= 3 else 72
    for ln in uni_lines:
        c.text(980, y, ln, fit_font(c, ln, serif_sb, 70, W - 340 - 980), SLATE)
        y += uni_dy
    dept_lines = wrap_text(c, data.department, sans(50), 700)
    y = max(685, y + 40)
    for ln in dept_lines:
        c.text(980, y, ln, fit_font(c, ln, sans, 50, W - 340 - 980), MUT38)
        y += 70
    X = 340; RIGHT = W - 340; y = 1150
    d.rectangle([X, y + 8, X + 54, y + 62], fill=AMBER)
    c.text(X + 90, y, data.eyebrow,
           fit_font(c, data.eyebrow, sans_b, 46, RIGHT - X - 90, spacing=12),
           SLATE2, spacing=12)
    y += 125
    size, dy = (100, 127) if len(data.title_lines) > 3 else (112, 143)
    for ln in data.title_lines:
        c.text(X, y, ln, fit_font(c, ln, black, size, RIGHT - X), INK38)
        y += dy
    tall = _tall(data)
    y += 35 if tall else 60
    y = _course(c, data, X, y, RIGHT); y += 75 if tall else 130
    y = _info(c, data, X, y, RIGHT); y += 75 if tall else 135
    c.text(X, y, data.motto,
           fit_font(c, data.motto, serif_i, 52, RIGHT - X - 220), MUT38)
    d.rectangle([RIGHT - 180, y + 10, RIGHT, y + 28], fill=AMBER)
    if data.date:
        c.text(X, y + 84, data.date, sans(46), MUT38)
    return c.img
