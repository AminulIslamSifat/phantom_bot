import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, INK, MUT, LINE, TINT,
                  paste_logo_xy, sans, sans_b, sans_sb, black, serif_sb,
                  serif_i, fit_font, wrap_text, initials)

PAL = Palette()
META = {"id": "v07", "name": "Thin spine, logo beside university name",
        "tags": ["spine", "navy", "teal", "cards"],
        "palette": PAL.as_dict()}


def render(data):
    c = Canvas()
    d = c.d
    d.rectangle([0, 0, 54, H], fill=NAVY)
    d.rectangle([54, 0, 66, H], fill=TEAL)
    X = 300
    RIGHT = W - 280
    y = 240
    paste_logo_xy(c.img, X, y, 280)
    c.refresh()
    d = c.d
    yy = y + 35
    for ln in data.university_lines:
        up = ln.upper()
        c.text(X + 300, yy, up,
               fit_font(c, up, serif_sb, 66, RIGHT - X - 300), NAVY)
        yy += 90
    y += 350
    c.text(X, y, data.department,
           fit_font(c, data.department, sans, 50, RIGHT - X), MUT)
    y += 105
    d.line([X, y, RIGHT, y], fill=LINE, width=3)
    y += 210
    c.text(X, y, data.eyebrow,
           fit_font(c, data.eyebrow, sans_b, 46, RIGHT - X, spacing=12),
           TEAL, spacing=12)
    y += 125
    tall = len(data.title_lines) > 3
    tsize, tdy = (106, 136) if tall else (118, 152)
    for line in data.title_lines:
        c.text(X, y, line, fit_font(c, line, black, tsize, RIGHT - X), INK)
        y += tdy
    y += 100
    course_lines = wrap_text(c, data.course_name, sans(50), RIGHT - X - 140)
    card_h = 340 + 62 * (len(course_lines) - 1)
    d.rounded_rectangle([X, y, RIGHT, y + card_h], radius=32, fill=TINT)
    d.rectangle([X, y, X + 18, y + card_h], fill=TEAL)
    c.text(X + 70, y + 52, 'COURSE', sans_b(40), TEAL, spacing=10)
    c.text(X + 70, y + 122, data.course_code,
           fit_font(c, data.course_code, black, 90, RIGHT - X - 140), NAVY)
    yy = y + 242
    for ln in course_lines:
        c.text(X + 70, yy, ln, sans(50), MUT)
        yy += 62
    card_w = (RIGHT - X - 60) // 2
    people = [(data.submitted_by_label, data.submitted_by,
               data.submitted_by_details, NAVY),
              (data.submitted_to_label, data.submitted_to,
               data.submitted_to_details, TEAL)]
    prepared = []
    for head, name, lines, col in people:
        nl = wrap_text(c, name, sans_sb(54), card_w - 110)
        dl = []
        for ln in lines:
            dl += wrap_text(c, ln, sans(48), card_w - 110)
        prepared.append((head, name, nl, dl, col))
    people_h = max(620, max(245 + 72 * len(nl) + 23 + 72 * len(dl) + 30
                            for _, _, nl, dl, _ in prepared))
    y += card_h + (120 if tall or people_h > 620 else 200)
    for i, (head, name, nl, dl, col) in enumerate(prepared):
        x = X + i * (card_w + 60)
        d.rounded_rectangle([x, y, x + card_w, y + people_h], radius=30,
                            outline=LINE, width=3)
        d.ellipse([x + 55, y + 55, x + 125, y + 125], fill=col)
        ini = initials(name)
        w = d.textlength(ini, font=sans_b(36))
        c.text(x + 90 - w / 2, y + 68, ini, sans_b(36), (255, 255, 255))
        c.text(x + 55, y + 170, head,
               fit_font(c, head, sans_b, 38, card_w - 110, spacing=6),
               TEAL, spacing=6)
        yy = y + 245
        for ln in nl:
            c.text(x + 55, yy, ln, sans_sb(54), INK)
            yy += 72
        yy += 23
        for ln in dl:
            c.text(x + 55, yy, ln, sans(48), MUT)
            yy += 72
    y += people_h + (90 if tall or people_h > 620 else 180)
    d.line([X, y, RIGHT, y], fill=LINE, width=3)
    y += 75
    c.text(X, y, data.motto,
           fit_font(c, data.motto, serif_i, 50, RIGHT - X - 280), MUT)
    c.right('RUET · CSE', RIGHT, y, sans_b(44), NAVY)
    if data.date:
        c.text(X, y + 78, data.date,
               fit_font(c, data.date, sans, 44, RIGHT - X), MUT)
    return c.img
