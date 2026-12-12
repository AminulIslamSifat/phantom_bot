import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import (Canvas, Palette, W, sans, sans_b, serif, serif_b, serif_i,
                  fit_font, wrap_text)
from _htmlport import draw_body, logo_chip

RED = (214, 56, 43); CREAM = (244, 239, 230); INK = (21, 21, 21)
GREY = (85, 85, 85); PINK = (255, 217, 212)
PAL = Palette(bg=CREAM, primary=RED, accent=RED, ink=INK, muted=GREY,
              line=(210, 200, 185), tint=(238, 232, 220))
META = {"id": "v58", "name": "Magazine (HTML port)",
        "tags": ["html-port", "magazine", "editorial", "red", "big-number"],
        "palette": PAL.as_dict()}


def render(data):
    c = Canvas(CREAM)
    d = c.d
    d.rectangle([0, 0, W, 1406], fill=RED)
    x = 140
    # masthead inside the red band
    c.text(x, 92, data.motto, fit_font(c, data.motto, serif_i, 50, 1500),
           (255, 255, 255))
    uni = data.university
    c.text(x, 196, uni, fit_font(c, uni, sans_b, 64, 1620), (255, 255, 255))
    c.text(x, 292, data.department,
           fit_font(c, data.department, sans, 50, 1620), PINK)
    logo_chip(c, W - 330, 150, 360)
    d = c.d
    # huge eyebrow words, italic serif, e.g. "Lab / Report"
    words = re.sub(r"[^A-Za-z ]", " ", data.eyebrow).split()
    words = [w for w in words if w.lower() not in ("no", "number")]
    words = words[:2]
    lines = [" ".join(words[:1]), " ".join(words[1:])] if len(words) > 1 \
        else words or ["Report"]
    lines = [ln.title() for ln in lines if ln]
    y = 520
    for ln in lines[:2]:
        c.text(x, y, ln, fit_font(c, ln, serif_i, 300, 1180), (255, 255, 255))
        y += 330
    # huge experiment number derived from the eyebrow
    m = re.search(r"(\d+)", data.eyebrow)
    if m:
        num = m.group(1).zfill(2)
        f = fit_font(c, num, sans_b, 760, 980)
        c.right(num, W - 110, 560, f, CREAM)
    draw_body(c, data, x, W - 140, 1540, ink=INK, accent=RED, muted=GREY,
              title_font=serif_b, title_size=124, eyebrow=False,
              course_ruled=True, rule_color=INK, course_code_color=INK,
              card_left_bar=RED, name_font=serif_b)
    return c.img
