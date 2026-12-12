"""v50 RUET entrance gate cover (Sifat's favourite).

Gate as line motif on white: central pillar, sweeping arch to right
booth, left metal truss, blue-glass building behind, side booths,
fences, ground line. Ported faithfully from make_cover_logo_v50_gate.py.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, INK, MUT, LINE, TINT,
                  paste_logo, sans, sans_b, sans_sb, black, serif_sb, serif_i,
                  fit_font, wrap_text)

PAL = Palette()
AMBER = (198, 132, 58)

META = {"id": "v50", "name": "RUET gate (line motif)",
        "tags": ["gate", "ruet", "left", "cards", "favourite"],
        "palette": PAL.as_dict()}


def render(data):
    c = Canvas(PAL.bg)
    # ---- masthead: clear logo + university ----
    paste_logo(c.img, 560, 165, 420)
    c.refresh()
    d = c.d
    y = 285
    for line in data.university_lines:
        c.text(880, y, line,
               fit_font(c, line, serif_sb, 76, W - 340 - 880), NAVY)
        y += 112
    y += 22
    # department split over two lines as in the original
    dept_lines = wrap_text(c, data.department, sans(50), 720)
    if len(dept_lines) <= 2:
        for ln in dept_lines:
            c.text(880, y, ln, sans(50), MUT)
            y += 80
    else:
        for ln in wrap_text(c, data.department, sans(44), 760):
            c.text(880, y, ln, sans(44), MUT)
            y += 60
    d.line([340, 745, W - 340, 745], fill=LINE, width=3)
    d.rectangle([340, 742, 520, 749], fill=TEAL)

    # ---- body (gaps tighten only when content grows, so the motto
    # stays clear of the gate; default data keeps original rhythm) ----
    tall = (len(data.title_lines) > 3
            or len(data.submitted_by_details) > 3
            or len(data.submitted_to_details) > 3)
    X = 340
    RIGHT = W - X
    y = 890
    d.rectangle([X, y + 14, X + 54, y + 22], fill=AMBER)
    c.text(X + 82, y, data.eyebrow,
           fit_font(c, data.eyebrow, sans_b, 46, RIGHT - (X + 82),
                    spacing=12),
           TEAL, spacing=12)
    y += 128
    size, dy = (100, 130) if len(data.title_lines) > 3 else (112, 146)
    for line in data.title_lines:
        c.text(X, y, line, fit_font(c, line, black, size, RIGHT - X), INK)
        y += dy
    y += 30 if tall else 52
    course_lines = wrap_text(c, data.course_name, sans(47), RIGHT - X - 160)
    card_h = 320 + 68 * (len(course_lines) - 1)
    d.rounded_rectangle([X, y, RIGHT, y + card_h], radius=32, fill=TINT)
    c.text(X + 80, y + 48, "COURSE", sans_b(40), TEAL, spacing=10)
    c.text(X + 80, y + 118, data.course_code,
           fit_font(c, data.course_code, black, 88, RIGHT - X - 160), NAVY)
    yy = y + 238
    for ln in course_lines:
        c.text(X + 80, yy, ln, sans(47), MUT)
        yy += 68
    y += card_h + (70 if tall else 128)
    card_w = (RIGHT - X - 60) // 2
    people = [(data.submitted_by_label, data.submitted_by,
               data.submitted_by_details),
              (data.submitted_to_label, data.submitted_to,
               data.submitted_to_details)]
    prepared = []
    for head, name, lines in people:
        name_lines = wrap_text(c, name, sans_sb(52), card_w - 116)
        detail_lines = []
        for ln in lines:
            detail_lines += wrap_text(c, ln, sans(47), card_w - 116)
        prepared.append((head, name_lines, detail_lines))
    name_dy = 64 if tall else 72
    detail_dy = 68 if tall else 76
    card_h = max(242 + name_dy * (len(nl) - 1) + detail_dy * len(dl)
                 + (30 if tall else 40)
                 for _, nl, dl in prepared)
    card_h = max(card_h, 510)
    for i, (head, name_lines, detail_lines) in enumerate(prepared):
        x = X + i * (card_w + 60)
        d.rounded_rectangle([x, y, x + card_w, y + card_h], radius=30,
                            fill=(255, 255, 255), outline=LINE, width=3)
        c.text(x + 58, y + 54, head,
               fit_font(c, head, sans_b, 38, card_w - 116, spacing=6),
               TEAL, spacing=6)
        yy = y + 140
        for ln in name_lines:
            c.text(x + 58, yy, ln, sans_sb(52), INK)
            yy += name_dy
        yy = y + 242 + name_dy * (len(name_lines) - 1)
        for ln in detail_lines:
            c.text(x + 58, yy, ln, sans(47), MUT)
            yy += detail_dy
    y += card_h + (56 if tall else 92)
    # motto
    s = data.motto
    f = fit_font(c, s, serif_i, 54, RIGHT - X - 240)
    tw = c.center(s, y, f, MUT)
    cy = y + 34
    d.line([X, cy, W // 2 - tw / 2 - 56, cy], fill=LINE, width=3)
    d.line([W // 2 + tw / 2 + 56, cy, RIGHT, cy], fill=LINE, width=3)
    for dx in (-tw / 2 - 56, tw / 2 + 56):
        px = W // 2 + dx
        d.polygon([(px, cy - 13), (px + 13, cy), (px, cy + 13),
                   (px - 13, cy)], fill=AMBER)

    # ---- RUET gate as line motif on white, no panel ----
    GY = 3335
    PX0, PX1 = 1135, 1345
    PTOP = 2885
    INKL = (42, 78, 118)
    MID = (110, 155, 195)
    PALEF = (232, 240, 248)

    def bez(p0, p1, p2, n=70):
        return [((1 - i / n) ** 2 * p0[0] + 2 * (1 - i / n) * (i / n) * p1[0]
                 + (i / n) ** 2 * p2[0],
                 (1 - i / n) ** 2 * p0[1] + 2 * (1 - i / n) * (i / n) * p1[1]
                 + (i / n) ** 2 * p2[1]) for i in range(n + 1)]

    # unified low building behind tower, booth to booth, shallow arch glazing
    d.rectangle([760, 3135, 1760, GY], fill=PALEF, outline=MID, width=3)
    for c_ in range(2):
        wx = 805 + c_ * 115
        d.rectangle([wx, 3185, wx + 72, 3255],
                    fill=(195, 220, 240), outline=MID, width=2)
        d.line([wx + 36, 3185, wx + 36, 3255], fill=(240, 248, 253), width=3)
    # shallow segmental arch glazing, top just above roofline
    arcpts = [(1400 + 320 * i / 40, 3195 - 46 * math.sin(math.pi * i / 40))
              for i in range(41)]
    d.polygon(arcpts + [(1720, GY), (1400, GY)], fill=(195, 220, 240))
    d.line(arcpts, fill=MID, width=3, joint='curve')
    d.line([1400, 3195, 1400, GY], fill=MID, width=3)
    d.line([1720, 3195, 1720, GY], fill=MID, width=3)
    for wx in (1506, 1614):
        d.line([wx, 3155, wx, GY], fill=(240, 248, 253), width=4)
    # arch single teal stroke anchored tower top, foot behind right booth
    arch = bez((1325, 2905), (1975, 2915), (2035, 3260))
    d.line(arch, fill=TEAL, width=10, joint='curve')
    # truss connected to tower, cross bracing
    TX0, TX1, TY0, TY1 = 470, 1145, 2955, 3002
    d.line([TX0, TY0, TX1, TY0], fill=INKL, width=5)
    d.line([TX0, TY1, TX1, TY1], fill=INKL, width=5)
    x = TX0
    while x < TX1:
        nx = min(x + 68, TX1)
        d.line([x, TY0, nx, TY1], fill=MID, width=3)
        d.line([x, TY1, nx, TY0], fill=MID, width=3)
        x = nx
    d.line([500, TY1, 500, GY], fill=INKL, width=7)

    # booths
    def booth(x0, x1):
        d.rectangle([x0, 3165, x1, GY], fill=(255, 255, 255),
                    outline=INKL, width=4)
        d.line([x0 - 10, 3165, x1 + 10, 3165], fill=INKL, width=7)
        d.rectangle([x0 + 28, 3200, x0 + 92, 3252],
                    fill=(170, 203, 232), outline=MID, width=2)
        d.line([x1 - 42, 3195, x1 - 42, GY], fill=MID, width=4)  # door slit

    booth(530, 680)
    booth(1885, 2040)
    # fence only in open gaps booth<->building
    for fx0, fx1 in [(680, 760), (1760, 1885)]:
        for fy in (3225, 3275):
            d.line([fx0, fy, fx1, fy], fill=MID, width=4)
        d.line([(fx0 + fx1) // 2, 3205, (fx0 + fx1) // 2, 3295],
               fill=MID, width=3)
    # central pillar plain, thin slit
    d.polygon([(PX0 + 20, PTOP), (PX1 - 4, PTOP), (PX1, GY), (PX0, GY)],
              fill=(214, 230, 244), outline=INKL)
    d.line([PX0 + 8, PTOP, PX1 + 4, PTOP], fill=INKL, width=7)
    # ground line
    d.line([340, GY, 2140, GY], fill=NAVY, width=5)
    if data.date:
        c.center(data.date, GY + 40, sans(44), MUT)
    return c.img
