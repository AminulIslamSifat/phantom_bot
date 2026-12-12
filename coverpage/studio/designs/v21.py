import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, MUT, TINT, body,
                  paste_logo, sans, serif_sb, fit_font)

import math

PAL = Palette()

META = {"id": "v21", "name": "Double wave",
        "tags": ["wave", "double-wave", "header", "logo"],
        "palette": PAL.as_dict()}


def render(data):
    c = Canvas(PAL.bg)
    d = c.d
    for amp, base, col in [(130, 830, (225, 236, 246)), (110, 790, TINT)]:
        pts = [(0, 0), (W, 0)] + [(x, base + amp * math.sin(x / W * math.pi * 1.4))
                                  for x in range(W, -1, -40)]
        d.polygon(pts, fill=col)
    d.line([(x, 790 + 110 * math.sin(x / W * math.pi * 1.4))
            for x in range(0, W + 1, 40)], fill=TEAL, width=5)
    paste_logo(c.img, W // 2, 70, 360)
    c.refresh()
    uni = data.university_upper
    c.center(uni, 485, fit_font(c, uni, serif_sb, 62, W - 360), NAVY)
    c.center(data.department, 595,
             fit_font(c, data.department, sans, 50, W - 360), MUT)
    body(c, data, 1040)
    return c.img
