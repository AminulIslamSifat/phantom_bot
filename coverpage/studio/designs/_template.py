"""Starter template for a new cover design.

Copy to designs/v58.py (any name not starting with '_'), set META, draw.
It is auto-discovered — no registration step. Run `./cover check` after.
All words must come from `data` (CoverData); never hardcode names/titles.
Use fit_font()/wrap_text() wherever text sits in a fixed-width box so
long titles/names shrink or wrap instead of overflowing.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, body, paste_logo,
                  sans, sans_b, serif_sb, fit_font, wrap_text)

PAL = Palette()  # tweak colours here; META palette mirrors it for the gallery

META = {
    "id": "v58",
    "name": "Template — centred masthead",
    "tags": ["centred", "minimal"],
    "palette": PAL.as_dict(),
}


def render(data):
    c = Canvas(PAL.bg)
    d = c.d
    paste_logo(c.img, W // 2, 220, 380)
    c.refresh()
    y = 660
    for line in data.university_lines:
        c.center(line.upper(), y,
                 fit_font(c, line.upper(), serif_sb, 76, W - 480), PAL.primary)
        y += 110
    c.center(data.department, y + 10,
             fit_font(c, data.department, sans, 50, W - 480), PAL.muted)
    y += 220
    d.line([W // 2 - 360, y, W // 2 + 360, y], fill=PAL.accent, width=4)
    body(c, data, y + 140)  # eyebrow/title/course/cards/motto/date
    return c.img
