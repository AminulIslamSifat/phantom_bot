import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, MUT, TINT, body,
                  paste_logo, sans, sans_b, serif_sb, fit_font)

PAL = Palette()

META = {"id": "v26", "name": "Ribbons, logo top-right",
        "tags": ["ribbons", "top-right", "logo"], "palette": PAL.as_dict()}


def render(data):
    c = Canvas(PAL.bg)
    d = c.d
    for i, col in enumerate([(225, 236, 246), TINT, (214, 230, 242)]):
        off = i * 90
        d.polygon([(0, off), (900 - off, 0), (1150 - off, 0), (0, 520 - off)],
                  fill=col)
        d.polygon([(W, H - off), (W - 900 + off, H), (W - 1150 + off, H),
                   (W, H - 520 + off)], fill=col)
    X = 340
    y = 420
    c.text(X, y, 'RUET · CSE', sans_b(44), TEAL, spacing=9)
    y += 125
    for line in data.university_lines:
        c.text(X, y, line, fit_font(c, line, serif_sb, 76, 1420), NAVY)
        y += 110
    y += 20
    c.text(X, y, data.department,
           fit_font(c, data.department, sans, 50, W - 680), MUT)
    paste_logo(c.img, W - 440, 170, 420)
    c.refresh()
    body(c, data, 1180, compact=True)
    return c.img
