import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, paste_logo, sans, sans_b, sans_sb,
                  black, serif_sb, serif_i, fit_font, wrap_text)

EMER = (27, 77, 62)
EMER2 = (46, 107, 87)
SAGE = (168, 197, 181)
BG36 = (245, 247, 244)
INK36 = (30, 44, 38)
MUT36 = (96, 116, 106)
LINE36 = (205, 220, 211)
TINT36 = (232, 241, 236)
PAL = Palette(BG36, EMER, EMER2, INK36, MUT36, LINE36, TINT36)

META = {"id": "v36",
        "name": "Emerald sage: deep green academic, geometric leaf arcs",
        "tags": ["emerald", "sage", "green", "band", "logo"],
        "palette": PAL.as_dict()}


def _tall(data):
    return (len(data.title_lines) > 3 or len(data.submitted_by_details) > 3
            or len(data.submitted_to_details) > 3)


def _info(c, data, X, y, RIGHT, h_min=500):
    d = c.d
    cw = (RIGHT - X - 60) // 2
    prepared = []
    for head, name, lines in [
            (data.submitted_by_label, data.submitted_by,
             data.submitted_by_details),
            (data.submitted_to_label, data.submitted_to,
             data.submitted_to_details)]:
        name_lines = wrap_text(c, name, sans_sb(54), cw - 110)
        detail_lines = []
        for ln in lines:
            detail_lines += wrap_text(c, ln, sans(48), cw - 110)
        prepared.append((head, name_lines, detail_lines))
    h = max([h_min] + [132 + 72 * len(nl) + 24 + 74 * len(dl) + 36
                       for _, nl, dl in prepared])
    for i, (head, name_lines, detail_lines) in enumerate(prepared):
        x = X + i * (cw + 60)
        d.rounded_rectangle([x, y, x + cw, y + h], radius=28,
                            fill=(255, 255, 255), outline=LINE36, width=3)
        d.rectangle([x, y + 28, x + 14, y + h - 28], fill=EMER2)
        c.text(x + 55, y + 48, head,
               fit_font(c, head, sans_b, 38, cw - 110, spacing=6),
               EMER2, spacing=6)
        yy = y + 132
        for ln in name_lines:
            c.text(x + 55, yy, ln, sans_sb(54), INK36)
            yy += 72
        yy += 24
        for ln in detail_lines:
            c.text(x + 55, yy, ln, sans(48), MUT36)
            yy += 74
    return y + h


def _course(c, data, X, y, RIGHT):
    d = c.d
    lines = wrap_text(c, data.course_name, sans(47), RIGHT - X - 130)
    h = max(310, 240 + 66 * len(lines))
    d.rounded_rectangle([X, y, RIGHT, y + h], radius=28, fill=TINT36)
    c.text(X + 65, y + 42, 'COURSE', sans_b(40), EMER, spacing=10)
    c.text(X + 65, y + 112, data.course_code,
           fit_font(c, data.course_code, black, 86, RIGHT - X - 130), INK36)
    yy = y + 228
    for ln in lines:
        c.text(X + 65, yy, ln, sans(47), MUT36)
        yy += 66
    return y + h


def render(data):
    tall = _tall(data)
    c = Canvas(BG36)
    d = c.d
    # deep green top band (not full page) with sage arcs
    d.rectangle([0, 0, W, 900], fill=EMER)
    for r in range(300, 1150, 170):
        # arcs kept to far right / bottom-left so they don't cross header text
        d.arc([W + 250 - r, -r // 2, W + 250 + r, r], start=90, end=270,
              fill=(255, 255, 255, 60), width=5)
        d.arc([-r - 250, 900 - r, r - 250, 900 + r], start=270, end=90,
              fill=(168, 197, 181, 80), width=5)
    # logo on white disc in band, left
    d.ellipse([300, 150, 900, 750], fill=(255, 255, 255))
    paste_logo(c.img, 600, 205, 460)
    c.refresh()
    d = c.d
    y = 255
    for ln in wrap_text(c, data.university_upper, serif_sb(62), 760):
        c.text(1020, y, ln, serif_sb(62), (255, 255, 255))
        y += 87
    y = max(560, y + 44)
    for ln in wrap_text(c, data.department, sans(50), 760):
        c.text(1020, y, ln, sans(50), SAGE)
        y += 70
    X = 340
    RIGHT = W - 340
    y = max(1040 if tall else 1080, y + 300)
    # title block (original title() helper, size 112)
    c.text(X, y, data.eyebrow,
           fit_font(c, data.eyebrow, sans_b, 46, RIGHT - X, spacing=12),
           EMER2, spacing=12)
    y += 122
    size = 100 if len(data.title_lines) > 3 else 112
    dy = int(112 * 1.27) - (16 if len(data.title_lines) > 3 else 0)
    for ln in data.title_lines:
        c.text(X, y, ln, fit_font(c, ln, black, size, RIGHT - X), INK36)
        y += dy
    y += 40 if tall else 65
    y = _course(c, data, X, y, RIGHT)
    y += 80 if tall else 130
    y = _info(c, data, X, y, RIGHT)
    y += 75 if tall else 130
    # sage rule + motto
    d.line([X, y + 25, W // 2 - 430, y + 25], fill=SAGE, width=5)
    d.line([W // 2 + 430, y + 25, RIGHT, y + 25], fill=SAGE, width=5)
    c.center(data.motto, y, fit_font(c, data.motto, serif_i, 52, 840), EMER)
    if data.date:
        c.center(data.date, y + 85, sans(46), MUT36)
    return c.img
