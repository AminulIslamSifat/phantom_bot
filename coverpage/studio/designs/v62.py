import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import (Canvas, Palette, W, H, sans, sans_b, serif, serif_sb,
                  fit_font, paste_logo)
from _htmlport import draw_body

BG = (14, 14, 18); GOLD = (212, 175, 55); CREAM = (250, 246, 233)
PALE = (240, 230, 200); MUT = (191, 180, 137); DEPT = (184, 169, 122)
PAL = Palette(bg=BG, primary=GOLD, accent=GOLD, ink=CREAM, muted=MUT,
              line=(120, 100, 45), tint=(34, 30, 20))
META = {"id": "v62", "name": "Noir (HTML port)",
        "tags": ["html-port", "noir", "black", "gold", "dark"],
        "palette": PAL.as_dict()}


def _glow(c, cx, cy, radius, alpha):
    from PIL import Image, ImageDraw, ImageFilter
    layer = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
               fill=(212, 175, 55, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(260))
    c.img.paste(Image.alpha_composite(c.img.convert("RGBA"), layer)
                .convert("RGB"), (0, 0))
    c.refresh()


def render(data):
    c = Canvas(BG)
    _glow(c, W // 2, -260, 1500, 42)
    _glow(c, W - 120, H - 80, 900, 26)
    c.center(data.motto.upper(), 190,
             fit_font(c, data.motto.upper(), sans_b, 52, W - 600, spacing=18),
             GOLD, spacing=18)
    c.center(data.university, 320,
             fit_font(c, data.university, serif_sb, 78, W - 480), PALE)
    c.center(data.department, 445,
             fit_font(c, data.department, serif, 52, W - 480), DEPT)
    paste_logo(c.img, W // 2, 580, 390)
    c.refresh()
    draw_body(c, data, 260, W - 260, 1160, ink=CREAM, accent=GOLD,
              muted=MUT, title_font=serif_sb, title_size=118,
              course_fill=(38, 33, 20), course_outline=(140, 116, 52),
              course_code_color=(247, 236, 201), course_name_color=MUT,
              card_fill=(26, 26, 32), card_outline=(128, 106, 50),
              motto_color=DEPT)
    return c.img
