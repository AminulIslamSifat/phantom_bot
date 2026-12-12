import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import (Canvas, Palette, W, H, sans, serif, serif_b, serif_i,
                  fit_font, paste_logo)
from _htmlport import draw_body

BG = (233, 222, 208); IVORY = (255, 250, 243); TERRA = (181, 113, 79)
DEEP = (156, 83, 53); INK = (61, 42, 31); MUT = (139, 116, 101)
PAL = Palette(bg=BG, primary=DEEP, accent=TERRA, ink=INK, muted=MUT,
              line=(220, 195, 174), tint=(246, 233, 219))
META = {"id": "v63", "name": "Arch (HTML port)",
        "tags": ["html-port", "arch", "ivory", "terracotta", "centred"],
        "palette": PAL.as_dict()}


def _arch(d, x, y, r, bottom, **kw):
    rad = (r - x) // 2
    d.pieslice([x, y, r, y + 2 * rad], start=180, end=360, **kw)
    d.rectangle([x, y + rad, r, bottom], **kw)


def render(data):
    c = Canvas(BG)
    d = c.d
    _arch(d, 210, 160, W - 210, H - 160, fill=IVORY)
    # inner outline arch
    x, y, r, bottom = 262, 212, W - 262, H - 212
    rad = (r - x) // 2
    d.arc([x, y, r, y + 2 * rad], start=180, end=360, fill=TERRA, width=5)
    d.line([x, y + rad, x, bottom], fill=TERRA, width=5)
    d.line([r, y + rad, r, bottom], fill=TERRA, width=5)
    d.line([x, bottom, r, bottom], fill=TERRA, width=5)
    paste_logo(c.img, W // 2, 330, 400)
    c.refresh()
    c.center(data.motto, 800, fit_font(c, data.motto, serif_i, 52, W - 800),
             TERRA)
    c.center(data.university, 920,
             fit_font(c, data.university, serif_b, 76, W - 700), INK)
    c.center(data.department, 1045,
             fit_font(c, data.department, serif, 52, W - 700), MUT)
    draw_body(c, data, 400, W - 400, 1240, ink=INK, accent=TERRA,
              muted=MUT, align="center", title_font=serif_b, title_size=112,
              course_fill=(246, 233, 219), course_radius=300,
              course_center=True, course_code_color=DEEP,
              card_outline=(220, 195, 174), card_radius=36, gap_scale=0.9)
    return c.img
