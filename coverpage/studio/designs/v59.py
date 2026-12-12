import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import (Canvas, Palette, W, H, sans, sans_b, serif_i, fit_font,
                  paste_logo)
from _htmlport import draw_body

BLUE = (20, 73, 138); WHITE = (255, 255, 255); PALE = (207, 230, 255)
SKY = (143, 208, 255)
PAL = Palette(bg=BLUE, primary=WHITE, accent=SKY, ink=WHITE, muted=PALE,
              line=WHITE, tint=BLUE)
META = {"id": "v59", "name": "Blueprint (HTML port)",
        "tags": ["html-port", "blueprint", "grid", "dark", "technical"],
        "palette": PAL.as_dict()}


def render(data):
    c = Canvas(BLUE)
    d = c.d
    step = 100
    for gx in range(step, W, step):
        d.line([gx, 0, gx, H], fill=(255, 255, 255, 26), width=3)
    for gy in range(step, H, step):
        d.line([0, gy, W, gy], fill=(255, 255, 255, 26), width=3)
    d.rectangle([100, 100, W - 100, H - 100], outline=WHITE, width=6)
    c.center(data.motto, 205, fit_font(c, data.motto, serif_i, 52, W - 500),
             PALE)
    c.center(data.university, 330,
             fit_font(c, data.university, sans_b, 66, W - 500), WHITE)
    c.center(data.department, 440,
             fit_font(c, data.department, sans, 50, W - 500), PALE)
    paste_logo(c.img, W // 2, 560, 380)
    c.refresh()
    # dashed dimension rule above the body
    x = 230
    while x < W - 230:
        c.d.line([x, 1080, min(x + 34, W - 230), 1080], fill=WHITE, width=4)
        x += 58
    draw_body(c, data, 230, W - 230, 1160, ink=WHITE, accent=SKY,
              muted=PALE, title_font=sans_b, title_size=108,
              title_upper=True, course_outline=WHITE, course_dashed=True,
              course_radius=0, course_code_color=WHITE,
              course_name_color=PALE, card_fill=BLUE, card_outline=WHITE,
              card_radius=0, motto_color=PALE)
    return c.img
