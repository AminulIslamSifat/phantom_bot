"""v47 arched windows (5, navy outline)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, INK, MUT, LINE, TINT,
                  body, paste_logo, sans, sans_b, serif_sb, fit_font)

PAL = Palette()
PALE = (228, 238, 247)

META = {"id": "v47", "name": "arched windows (5, navy outline)",
        "tags": ["centred", "arches", "windows", "cards"],
        "palette": PAL.as_dict()}


def render(data):
    c = Canvas(PAL.bg)
    # masthead_center(c, 120, 390)
    paste_logo(c.img, W // 2, 120, 390)
    c.refresh()
    d = c.d
    y = 120 + 390 + 80
    uni = data.university_upper
    c.center(uni, y, fit_font(c, uni, serif_sb, 58, W - 680), NAVY)
    y += 102
    c.center(data.department, y,
             fit_font(c, data.department, sans, 50, W - 680), MUT)
    y += 110
    # five arched windows
    top = y + 50
    bot = top + 230
    d.rectangle([340, top - 30, W - 340, bot], fill=(243, 247, 251))
    for i in range(5):
        cx = 560 + i * 340
        wdt = 200
        d.pieslice([cx - wdt // 2, top, cx + wdt // 2, top + wdt],
                   180, 360, fill=PALE, outline=NAVY, width=4)
        d.rectangle([cx - wdt // 2, top + wdt // 2, cx + wdt // 2, bot],
                    fill=PALE)
        d.line([cx - wdt // 2, top + wdt // 2, cx - wdt // 2, bot],
               fill=NAVY, width=4)
        d.line([cx + wdt // 2, top + wdt // 2, cx + wdt // 2, bot],
               fill=NAVY, width=4)
        d.line([cx, top + 14, cx, bot], fill=NAVY, width=3)
        d.line([cx - wdt // 2, top + 150, cx + wdt // 2, top + 150],
               fill=NAVY, width=3)
    d.line([340, bot, W - 340, bot], fill=NAVY, width=5)
    body(c, data, bot + 170, pal=PAL)
    return c.img
