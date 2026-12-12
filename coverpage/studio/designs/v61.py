import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import (Canvas, Palette, W, sans, sans_b, serif, serif_b, serif_i,
                  fit_font, paste_logo)
from _htmlport import draw_body

PAPER = (243, 238, 225); INK = (17, 17, 17); GREY = (51, 51, 51)
PAL = Palette(bg=PAPER, primary=INK, accent=INK, ink=INK, muted=GREY,
              line=INK, tint=PAPER)
META = {"id": "v61", "name": "News (HTML port)",
        "tags": ["html-port", "newspaper", "serif", "editorial", "centred"],
        "palette": PAL.as_dict()}


def render(data):
    c = Canvas(PAPER)
    d = c.d
    x, r = 150, W - 150
    c.center(data.motto, 120, fit_font(c, data.motto, serif_i, 50, W - 500),
             GREY)
    c.center(data.university, 235,
             fit_font(c, data.university, serif_b, 92, r - x), INK)
    # double rule under the masthead
    d.line([x, 400, r, 400], fill=INK, width=5)
    d.line([x, 416, r, 416], fill=INK, width=12)
    c.center(data.department, 470,
             fit_font(c, data.department, serif, 52, r - x), GREY)
    # edition strip
    d.line([x, 600, r, 600], fill=INK, width=4)
    edition = f"{data.eyebrow}  •  SPECIAL EDITION"
    c.center(edition, 632,
             fit_font(c, edition, sans_b, 44, r - x - 80, spacing=14),
             INK, spacing=14)
    d.line([x, 728, r, 728], fill=INK, width=10)
    paste_logo(c.img, W // 2, 800, 370)
    c.refresh()
    draw_body(c, data, x, r, 1330, ink=INK, accent=INK, muted=GREY,
              align="center", title_font=serif_b, title_size=128,
              eyebrow=False, course_ruled=True, rule_color=INK,
              course_code_color=INK, course_center=True,
              card_divider=INK, name_font=serif_b, gap_scale=0.92)
    return c.img
