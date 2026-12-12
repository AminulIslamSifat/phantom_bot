import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, MUT, TINT, body,
                  paste_logo, sans, serif_sb, fit_font)

PAL = Palette()

META = {"id": "v24", "name": "Diagonal, logo in diagonal header",
        "tags": ["diagonal", "header", "logo"], "palette": PAL.as_dict()}


def render(data):
    c = Canvas(PAL.bg)
    d = c.d
    d.polygon([(0, 0), (W, 0), (W, 570), (0, 910)], fill=TINT)
    d.polygon([(0, 910), (W, 570), (W, 620), (0, 960)], fill=(214, 230, 242))
    d.line([(0, 960), (W, 620)], fill=TEAL, width=5)
    paste_logo(c.img, W // 2, 65, 340)
    c.refresh()
    uni = data.university_upper
    c.center(uni, 455, fit_font(c, uni, serif_sb, 62, W - 360), NAVY)
    c.center(data.department, 565,
             fit_font(c, data.department, sans, 50, W - 360), MUT)
    body(c, data, 1080)
    return c.img
