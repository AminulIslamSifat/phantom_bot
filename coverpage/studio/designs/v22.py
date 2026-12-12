import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, MUT, TINT, body,
                  paste_logo, sans, serif_sb, fit_font)

PAL = Palette()

META = {"id": "v22", "name": "Arch window, logo in arch",
        "tags": ["arch", "window", "logo"], "palette": PAL.as_dict()}


def render(data):
    c = Canvas(PAL.bg)
    d = c.d
    d.rounded_rectangle([340, 180, W - 340, 1020], radius=380, fill=TINT)
    d.rounded_rectangle([390, 230, W - 390, 1020], radius=330,
                        outline=TEAL, width=4)
    paste_logo(c.img, W // 2, 260, 350)
    c.refresh()
    uni = data.university
    c.center(uni, 665, fit_font(c, uni, serif_sb, 58, W - 560), NAVY)
    c.center(data.department, 770,
             fit_font(c, data.department, sans, 48, W - 560), MUT)
    body(c, data, 1140, compact=True)
    return c.img
