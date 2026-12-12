import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import (Canvas, Palette, W, H, sans, sans_b, black, serif_i,
                  fit_font, paste_logo_xy)
from _htmlport import draw_body

CREAM = (242, 234, 216); RED = (217, 69, 48); BLUE = (30, 79, 163)
YELLOW = (242, 183, 5); INK = (20, 20, 20); GREY = (74, 74, 74)
PAL = Palette(bg=CREAM, primary=BLUE, accent=RED, ink=INK, muted=GREY,
              line=INK, tint=INK)
META = {"id": "v60", "name": "Bauhaus (HTML port)",
        "tags": ["html-port", "bauhaus", "geometric", "cream", "primary"],
        "palette": PAL.as_dict()}


def render(data):
    c = Canvas(CREAM)
    d = c.d
    d.pieslice([-780, -780, 780, 780], start=0, end=90, fill=RED)
    d.rectangle([W - 530, 0, W, 1060], fill=BLUE)
    d.ellipse([W - 840, 780, W - 280, 1340], fill=YELLOW)
    d.rectangle([0, H - 112, int(W * .4), H], fill=BLUE)
    d.rectangle([int(W * .4), H - 112, int(W * .7), H], fill=RED)
    d.rectangle([int(W * .7), H - 112, W, H], fill=YELLOW)
    x = 170
    c.text(x, 760, data.motto, fit_font(c, data.motto, serif_i, 50, 1400), INK)
    c.text(x, 856, data.university,
           fit_font(c, data.university, black, 66, 1560), INK)
    c.text(x, 958, data.department,
           fit_font(c, data.department, sans, 50, 1560), GREY)
    paste_logo_xy(c.img, x, 1080, 300)
    c.refresh()
    draw_body(c, data, x, W - 170, 1500, ink=INK, accent=RED, muted=GREY,
              title_font=black, title_size=112, course_fill=INK,
              course_radius=0, course_code_color=YELLOW,
              course_name_color=(255, 255, 255), card_outline=INK,
              card_radius=0, gap_scale=0.8)
    return c.img
