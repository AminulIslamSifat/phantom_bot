import dataclasses
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import Canvas, Palette, W, H, fit_font
from _htmlport import draw_body, logo_chip, mono, mono_b

BG = (11, 15, 16); PANEL = (15, 22, 20); EDGE = (44, 59, 53)
GREEN = (93, 252, 155); PALE = (215, 255, 232); MUT = (127, 168, 149)
AMBER = (255, 204, 102); DIM = (111, 143, 128)
PAL = Palette(bg=BG, primary=GREEN, accent=AMBER, ink=PALE, muted=MUT,
              line=EDGE, tint=BG)
META = {"id": "v64", "name": "Terminal (HTML port)",
        "tags": ["html-port", "terminal", "dark", "green", "monospace"],
        "palette": PAL.as_dict()}


def render(data):
    c = Canvas(BG)
    d = c.d
    d.rounded_rectangle([106, 106, W - 106, H - 106], radius=44, fill=PANEL,
                        outline=EDGE, width=5)
    x = 220
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([x + i * 86, 178, x + i * 86 + 44, 222], fill=col)
    c.text(x + 300, 172, "~/ruet/lab-report", mono(50), DIM)
    c.text(x, 330, data.motto, fit_font(c, data.motto, mono_b, 54, 1500),
           GREEN)
    c.text(x, 452, data.university,
           fit_font(c, data.university, mono, 58, 1640), PALE)
    c.text(x, 548, data.department,
           fit_font(c, data.department, mono, 50, 1640), MUT)
    logo_chip(c, W - 400, 700, 320)
    d = c.d
    titles = ["> " + data.title_lines[0]] + \
             ["  " + ln for ln in data.title_lines[1:]] \
        if data.title_lines else []
    data = dataclasses.replace(
        data, eyebrow="$ cat " + data.eyebrow.lower(),
        title_lines=titles, course_code=data.course_code + "_",
        course_name="// " + data.course_name)
    draw_body(c, data, x, W - 220, 760, ink=GREEN, accent=AMBER, muted=MUT,
              title_font=mono_b, title_size=104, eyebrow_color=AMBER,
              label_font=mono_b, name_font=mono_b, detail_font=mono,
              course_fill=BG, course_outline=GREEN, course_dashed=True,
              course_radius=12, course_code_color=GREEN,
              course_name_color=MUT, card_fill=BG, card_outline=EDGE,
              card_radius=12, motto_color=MUT, gap_scale=0.95)
    return c.img
