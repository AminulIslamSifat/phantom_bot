import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import (Canvas, Palette, W, H, serif, serif_b, serif_i, fit_font,
                  paste_logo)
from _htmlport import draw_body

BG = (255, 250, 245); DEEP = (140, 74, 90); ROSE = (192, 108, 124)
INK = (63, 48, 54); MUT = (141, 122, 127)
PAL = Palette(bg=BG, primary=DEEP, accent=ROSE, ink=INK, muted=MUT,
              line=(232, 196, 192), tint=(251, 238, 233))
META = {"id": "v65", "name": "Floral (HTML port)",
        "tags": ["html-port", "floral", "rose", "soft", "centred"],
        "palette": PAL.as_dict()}


def _flower(d, cx, cy, r, petal, centre, angle=0):
    for i in range(5):
        a = angle + i * 2 * math.pi / 5
        px, py = cx + r * .62 * math.cos(a), cy + r * .62 * math.sin(a)
        d.ellipse([px - r * .55, py - r * .55, px + r * .55, py + r * .55],
                  fill=petal + (215,))
    d.ellipse([cx - r * .3, cy - r * .3, cx + r * .3, cy + r * .3],
              fill=centre + (255,))


def _leaves(d, cx, cy, flip=1):
    for dx, dy, ln in [(150, 90, 260), (60, 190, 220), (230, 10, 200)]:
        x, y = cx + flip * dx, cy + dy
        d.polygon([(x, y), (x + flip * ln, y - 60), (x + flip * ln * .4,
                   y + 90)], fill=(122, 160, 120, 200))


def _corner(c, ox, oy, flip):
    d = c.d
    _leaves(d, ox, oy, flip)
    _flower(d, ox + flip * 60, oy + 40, 190, (232, 150, 160), (250, 220, 150))
    _flower(d, ox + flip * 330, oy + 150, 130, (240, 180, 190),
            (250, 225, 170), angle=.6)
    _flower(d, ox + flip * 130, oy + 330, 105, (222, 120, 140),
            (252, 228, 180), angle=1.1)


def render(data):
    c = Canvas(BG)
    _corner(c, 60, 60, 1)
    _corner(c, W - 60, H - 560, -1)
    c.center(data.motto, 330, fit_font(c, data.motto, serif_i, 52, W - 900),
             ROSE)
    c.center(data.university, 460,
             fit_font(c, data.university, serif_b, 78, W - 760), INK)
    c.center(data.department, 585,
             fit_font(c, data.department, serif, 52, W - 760), MUT)
    paste_logo(c.img, W // 2, 700, 390)
    c.refresh()
    draw_body(c, data, 360, W - 360, 1250, ink=INK, accent=ROSE, muted=MUT,
              align="center", title_font=serif_b, title_size=112,
              course_fill=(251, 238, 233), course_radius=300,
              course_center=True, course_code_color=DEEP,
              card_fill=(255, 255, 255), card_outline=(232, 196, 192),
              card_top_arch=True, card_radius=280, name_font=serif_b, gap_scale=0.9)
    return c.img
