import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, MUT, TINT, body,
                  paste_logo, sans, sans_b, serif_sb, fit_font)

PAL = Palette()

META = {"id": "v23", "name": "Circles, logo in circles top-right",
        "tags": ["circles", "top-right", "logo"], "palette": PAL.as_dict()}


def render(data):
    c = Canvas(PAL.bg)
    d = c.d
    for cx, cy, r, col in [(W - 200, 120, 520, (225, 236, 246)),
                           (W - 520, 60, 360, TINT),
                           (W - 120, 420, 300, (214, 230, 242))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    d.ellipse([W - 760, -260, W - 80, 420], outline=TEAL, width=4)
    X = 340
    y = 340
    c.text(X, y, 'RUET · CSE', sans_b(44), TEAL, spacing=9)
    y += 125
    for line in data.university_lines:
        c.text(X, y, line, fit_font(c, line, serif_sb, 76, 1420), NAVY)
        y += 110
    y += 20
    c.text(X, y, data.department,
           fit_font(c, data.department, sans, 50, W - 680), MUT)
    paste_logo(c.img, W - 420, 150, 430)
    c.refresh()
    body(c, data, 1120)
    return c.img
