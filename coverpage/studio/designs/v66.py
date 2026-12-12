import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import (Canvas, Palette, W, H, sans, sans_b, sans_sb, black,
                  serif_i, fit_font, wrap_text, paste_logo_xy)
from _htmlport import _people

DEEP = (184, 59, 102); ROSE = (216, 88, 127); INK = (59, 37, 48)
MUT = (145, 117, 130); LINE = (234, 174, 193)
PAL = Palette(bg=(255, 241, 245), primary=DEEP, accent=ROSE, ink=INK,
              muted=MUT, line=LINE, tint=(255, 255, 255))
META = {"id": "v66", "name": "Sakura (HTML port)",
        "tags": ["html-port", "sakura", "pink", "soft", "branch"],
        "palette": PAL.as_dict()}


def _blossom(d, cx, cy, r, tone):
    for i in range(5):
        a = i * 2 * math.pi / 5 - math.pi / 2
        px, py = cx + r * .6 * math.cos(a), cy + r * .6 * math.sin(a)
        d.ellipse([px - r * .58, py - r * .58, px + r * .58, py + r * .58],
                  fill=tone + (235,))
    d.ellipse([cx - r * .22, cy - r * .22, cx + r * .22, cy + r * .22],
              fill=(255, 240, 200, 255))


def _branch(c, ox, oy, flip, scale=1.0, alpha=255):
    rng = random.Random(66)
    d = c.d
    pts = [(ox, oy), (ox + flip * 420 * scale, oy + 190 * scale),
           (ox + flip * 760 * scale, oy + 300 * scale),
           (ox + flip * 1040 * scale, oy + 560 * scale)]
    d.line(pts, fill=(110, 70, 60, alpha), width=int(16 * scale))
    for bx, by, dx, dy in [(420, 190, 260, -160), (760, 300, 240, 60),
                           (600, 250, 120, 260)]:
        d.line([ox + flip * bx * scale, oy + by * scale,
                ox + flip * (bx + dx) * scale, oy + (by + dy) * scale],
               fill=(110, 70, 60, alpha), width=int(9 * scale))
    tones = [(248, 170, 195), (242, 140, 175), (252, 200, 218)]
    for t in [i / 22 for i in range(23)]:
        seg = min(int(t * 3), 2)
        lt = t * 3 - seg
        bx = pts[seg][0] + (pts[seg + 1][0] - pts[seg][0]) * lt
        by = pts[seg][1] + (pts[seg + 1][1] - pts[seg][1]) * lt
        for _ in range(2):
            _blossom(d, bx + rng.uniform(-130, 130) * scale,
                     by + rng.uniform(-110, 110) * scale,
                     rng.uniform(42, 78) * scale, rng.choice(tones))


def render(data):
    c = Canvas((255, 255, 255))
    d = c.d
    for i in range(64):  # white -> #fff1f5 gradient
        t = i / 63
        col = (255, int(255 - 14 * t), int(255 - 10 * t))
        d.rectangle([0, H * i // 64, W, H * (i + 1) // 64 + 1], fill=col)
    _branch(c, W + 40, -30, -1)
    _branch(c, -40, H - 470, 1, scale=0.68)
    x, r = 200, W - 200
    paste_logo_xy(c.img, x, 230, 400)
    c.refresh()
    c.text(x, 730, data.motto, fit_font(c, data.motto, serif_i, 52, 1500),
           ROSE)
    c.text(x, 845, data.university,
           fit_font(c, data.university, black, 72, r - x), INK)
    c.text(x, 960, data.department,
           fit_font(c, data.department, sans, 52, r - x), MUT)
    y = 1160
    c.text(x, y, data.eyebrow,
           fit_font(c, data.eyebrow, sans_b, 46, r - x, spacing=12),
           ROSE, spacing=12)
    y += 130
    tall = len(data.title_lines) > 3
    tsize = 102 if tall else 116
    for line in data.title_lines:
        c.text(x, y, line, fit_font(c, line, black, tsize, r - x), INK)
        y += int(tsize * 1.22)
    y += 60
    # course card
    name_lines = wrap_text(c, data.course_name, sans(48), r - x - 180)
    ch = 250 + 66 * len(name_lines)
    c.d.rounded_rectangle([x, y, r, y + ch], radius=56, fill=(255, 255, 255),
                          outline=(243, 195, 210), width=4)
    c.text(x + 76, y + 44, "COURSE", sans_b(38), ROSE, spacing=10)
    c.text(x + 76, y + 112, data.course_code,
           fit_font(c, data.course_code, black, 84, r - x - 180), DEEP)
    yy = y + 222
    for ln in name_lines:
        c.text(x + 76, yy, ln, sans(48), MUT)
        yy += 66
    y += ch + 110
    # stacked, right-aligned people blocks (HTML: column, text-align right)
    bw = 1240
    bx = r - bw
    for head, name, lines in _people(data):
        c.d.line([bx, y, r, y], fill=LINE, width=4)
        y += 44
        c.right(head, r, y, fit_font(c, head, sans_b, 37, bw, spacing=6),
                ROSE, spacing=6)
        y += 84
        for ln in wrap_text(c, name, sans_sb(56), bw):
            c.right(ln, r, y, sans_sb(56), INK)
            y += 74
        joined = "   ".join(lines)
        for ln in wrap_text(c, joined, sans(47), bw):
            c.right(ln, r, y, sans(47), MUT)
            y += 68
        y += 66
    c.text(x, y + 10, data.motto, fit_font(c, data.motto, serif_i, 52, 1200),
           MUT)
    if data.date:
        c.right(data.date, r, y + 10, sans(46), MUT)
    return c.img
