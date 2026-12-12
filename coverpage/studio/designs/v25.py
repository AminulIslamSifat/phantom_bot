import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, MUT, TINT, body,
                  paste_logo, sans, serif_sb, fit_font)

PAL = Palette()

META = {"id": "v25", "name": "Arcs, logo in arcs",
        "tags": ["arcs", "header", "logo"], "palette": PAL.as_dict()}


def render(data):
    c = Canvas(PAL.bg)
    d = c.d
    for r, col in [(980, (225, 236, 246)), (820, TINT), (660, (214, 230, 242))]:
        d.ellipse([W // 2 - r, -r + 520, W // 2 + r, r + 520], fill=col)
    d.arc([W // 2 - 900, -380, W // 2 + 900, 1420], 0, 180, fill=TEAL, width=5)
    paste_logo(c.img, W // 2, 150, 400)
    c.refresh()
    uni = data.university
    c.center(uni, 605, fit_font(c, uni, serif_sb, 58, W - 560), NAVY)
    c.center(data.department, 705,
             fit_font(c, data.department, sans, 48, W - 560), MUT)
    # tall content (4-line title / extra details / date) makes body()
    # overflow from the original 1370 start, so begin just below the arcs
    tall = (len(data.title_lines) > 3 or len(data.submitted_by_details) > 3
            or len(data.submitted_to_details) > 3 or bool(data.date))
    body(c, data, 1240 if tall else 1370, compact=True)
    return c.img
