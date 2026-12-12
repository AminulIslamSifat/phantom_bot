import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, paste_logo, sans, sans_b, sans_sb,
                  black, serif_b, serif_i, fit_font, wrap_text)

BURG = (93, 29, 46); BURG2 = (122, 37, 53); GOLD = (176, 141, 62)
PARCH = (252, 248, 240); INK37 = (52, 34, 38); MUT37 = (128, 108, 104)
LINE37 = (226, 210, 190); TINT37 = (248, 238, 230)
PAL = Palette(bg=PARCH, primary=BURG, accent=GOLD, ink=INK37,
              muted=MUT37, line=LINE37, tint=TINT37)

META = {"id": "v37",
        "name": "Burgundy gold classic — parchment, double border, centred",
        "tags": ["burgundy", "gold", "classic", "parchment", "centred", "border"],
        "palette": PAL.as_dict()}


def _tall(data):
    return (len(data.title_lines) > 3 or len(data.submitted_by_details) > 3
            or len(data.submitted_to_details) > 3)


def _course(c, data, X, y, RIGHT):
    lines = wrap_text(c, data.course_name, sans(47), RIGHT - X - 130)
    h = 310 + (len(lines) - 1) * 58
    c.d.rounded_rectangle([X, y, RIGHT, y + h], radius=28, fill=TINT37)
    c.text(X + 65, y + 42, 'COURSE', sans_b(40), BURG2, spacing=10)
    c.text(X + 65, y + 112, data.course_code,
           fit_font(c, data.course_code, black, 86, RIGHT - X - 130), INK37)
    yy = y + 228
    for ln in lines:
        c.text(X + 65, yy, ln, sans(47), MUT37); yy += 58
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
                            fill=(255, 253, 248), outline=LINE37, width=3)
        d.rectangle([x, y + 28, x + 14, y + h - 28], fill=BURG2)
        c.text(x + 55, y + 48, head,
               fit_font(c, head, sans_b, 38, cw - 110, spacing=6),
               BURG2, spacing=6)
        yy = y + 132
        for ln in name_lines:
            c.text(x + 55, yy, ln, sans_sb(54), INK37); yy += name_dy
        yy = y + starts[i]
        for ln in detail_lines:
            c.text(x + 55, yy, ln, sans(48), MUT37); yy += detail_dy
    return y + h


def render(data):
    c = Canvas(PARCH); d = c.d
    d.rectangle([150, 150, W - 150, H - 150], outline=BURG, width=7)
    d.rectangle([195, 195, W - 195, H - 195], outline=GOLD, width=3)
    for cx, cy in [(150, 150), (W - 150, 150), (150, H - 150), (W - 150, H - 150)]:
        d.polygon([(cx, cy - 42), (cx + 42, cy), (cx, cy + 42), (cx - 42, cy)],
                  fill=GOLD)
    paste_logo(c.img, W // 2, 300, 500); c.refresh(); d = c.d
    y = 900
    c.center(data.university_upper, y,
             fit_font(c, data.university_upper, serif_b, 58, W - 580), BURG)
    y += 105
    c.center(data.department, y,
             fit_font(c, data.department, sans, 50, W - 580), MUT37); y += 95
    d.line([560, y, W // 2 - 70, y], fill=GOLD, width=4)
    d.line([W // 2 + 70, y, W - 560, y], fill=GOLD, width=4)
    d.polygon([(W // 2, y - 26), (W // 2 + 26, y), (W // 2, y + 26),
               (W // 2 - 26, y)], fill=BURG2)
    y += 110
    c.center(data.eyebrow, y,
             fit_font(c, data.eyebrow, sans_b, 48, W - 580, spacing=16),
             GOLD, spacing=16)
    y += 130
    size, dy = (92, 122) if len(data.title_lines) > 3 else (104, 138)
    for ln in data.title_lines:
        c.center(ln, y, fit_font(c, ln, serif_b, size, W - 580), INK37)
        y += dy
    tall = _tall(data)
    y += 35 if tall else 70
    X = 430; RIGHT = W - 430
    y = _course(c, data, X, y, RIGHT); y += 70 if tall else 125
    y = _info(c, data, X, y, RIGHT); y += 70 if tall else 125
    c.center(data.motto, y, fit_font(c, data.motto, serif_i, 54, RIGHT - X), BURG)
    if data.date:
        c.center(data.date, y + 84, sans(46), MUT37)
    return c.img
