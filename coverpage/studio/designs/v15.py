import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, body, paste_logo,
                  sans, serif_sb, fit_font)

PAL = Palette()
META = {"id": "v15", "name": "Navy band, logo badge left in band",
        "tags": ["band", "navy", "badge", "cards"],
        "palette": PAL.as_dict()}


def render(data):
    c = Canvas()
    d = c.d
    d.rectangle([0, 0, W, 640], fill=NAVY)
    d.rectangle([0, 640, W, 656], fill=TEAL)
    d.rounded_rectangle([170, 80, 620, 560], radius=36, fill=(255, 255, 255))
    paste_logo(c.img, 395, 105, 430)
    c.refresh()
    d = c.d
    y = 170
    for ln in data.university_lines:
        up = ln.upper()
        c.text(700, y, up, fit_font(c, up, serif_sb, 68, W - 780),
               (255, 255, 255))
        y += 95
    c.text(700, 395, data.department,
           fit_font(c, data.department, sans, 48, W - 780),
           (190, 212, 235))
    body(c, data, 880)
    return c.img
