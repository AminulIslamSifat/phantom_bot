import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, TEAL, INK, MUT, LINE, TINT,
                  paste_logo, sans, sans_b, sans_sb, black, serif_sb, serif_i,
                  fit_font, wrap_text)

PALE = (228, 238, 247); PALE2 = (205, 224, 239); RING = (175, 202, 224)
AMBER = (198, 132, 58); GREEN = (94, 143, 120); LGREEN = (205, 226, 211)
PAL = Palette(bg=(255, 255, 255), primary=NAVY, accent=TEAL, ink=INK,
              muted=MUT, line=LINE, tint=TINT)

META = {"id": "v45",
        "name": "Spine — navy spine with crest badge and vertical eyebrow",
        "tags": ["spine", "sidebar", "navy", "teal", "vertical-text"],
        "palette": PAL.as_dict()}


def _tall(data):
    return (len(data.title_lines) > 3 or len(data.submitted_by_details) > 3
            or len(data.submitted_to_details) > 3)


def _course_card(c, data, X, y, R):
    lines = wrap_text(c, data.course_name, sans(48), R - X - 160)
    h = 330 + (len(lines) - 1) * 60
    c.d.rounded_rectangle([X, y, R, y + h], radius=32, fill=TINT)
    c.text(X + 80, y + 52, 'COURSE', sans_b(40), TEAL, spacing=10)
    c.text(X + 80, y + 122, data.course_code,
           fit_font(c, data.course_code, black, 90, R - X - 160), NAVY)
    yy = y + 246
    for ln in lines:
        c.text(X + 80, yy, ln, sans(48), MUT); yy += 60
    return y + h


def _info_cards(c, data, X, y, R):
    d = c.d; cw = (R - X - 60) // 2; tall = _tall(data)
    name_dy = 64 if tall else 70
    detail_dy = 68 if tall else 78
    people = []
    for head, name, lines in [
            (data.submitted_by_label, data.submitted_by,
             data.submitted_by_details),
            (data.submitted_to_label, data.submitted_to,
             data.submitted_to_details)]:
        name_lines = wrap_text(c, name, sans_sb(53), cw - 116)
        detail_lines = []
        for ln in lines:
            detail_lines += wrap_text(c, ln, sans(48), cw - 116)
        people.append((head, name_lines, detail_lines))
    starts = [146 + len(nl) * name_dy + (24 if tall else 36)
              for _, nl, _ in people]
    h = max([540] + [s + len(dl) * detail_dy + 36
                     for s, (_, _, dl) in zip(starts, people)])
    for i, (head, name_lines, detail_lines) in enumerate(people):
        x = X + i * (cw + 60)
        d.rounded_rectangle([x, y, x + cw, y + h], radius=30,
                            fill=(255, 255, 255), outline=LINE, width=3)
        c.text(x + 58, y + 58, head,
               fit_font(c, head, sans_b, 38, cw - 116, spacing=6),
               TEAL, spacing=6)
        yy = y + 146
        for ln in name_lines:
            c.text(x + 58, yy, ln, sans_sb(53), INK); yy += name_dy
        yy = y + starts[i]
        for ln in detail_lines:
            c.text(x + 58, yy, ln, sans(48), MUT); yy += detail_dy
    return y + h


def _motto(c, data, y, X=340, R=None, color=MUT):
    R = W - X if R is None else R
    s = data.motto
    fnt = fit_font(c, s, serif_i, 54, R - X - 260)
    tw = c.text_width(s, fnt); cy = y + 34
    c.d.line([X, cy, W // 2 - tw / 2 - 56, cy], fill=LINE, width=3)
    c.d.line([W // 2 + tw / 2 + 56, cy, R, cy], fill=LINE, width=3)
    c.center(s, y, fnt, color)
    for dx in (-tw / 2 - 56, tw / 2 + 56):
        px = W // 2 + dx
        c.d.polygon([(px, cy - 13), (px + 13, cy), (px, cy + 13),
                     (px - 13, cy)], fill=AMBER)
    if data.date:
        c.center(data.date, y + 92, sans(46), MUT)
    return y + 90


def render(data):
    c = Canvas(); d = c.d
    d.rectangle([0, 0, 300, H], fill=NAVY)
    d.rectangle([300, 0, 322, H], fill=TEAL)
    d.rounded_rectangle([30, 180, 270, 520], radius=24, fill=(255, 255, 255))
    paste_logo(c.img, 150, 225, 250); c.refresh(); d = c.d
    # vertical eyebrow in spine (layer length adapts to the eyebrow text,
    # centred on the original span; font shrinks only if very long)
    f = fit_font(c, data.eyebrow, sans_b, 54, 2200, spacing=16)
    tw = c.text_width(data.eyebrow, f, spacing=16)
    layer_w = max(760, int(tw) + 60)
    layer = Image.new('RGBA', (layer_w, 90), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    x = (layer_w - tw) / 2
    for ch in data.eyebrow:
        ld.text((x, 14), ch, font=f, fill=(255, 255, 255))
        x += ld.textlength(ch, font=f) + 16
    layer = layer.rotate(90, expand=True)
    c.img.paste(layer, (105, int(2430 - layer_w / 2)), layer)
    c.refresh(); d = c.d
    X = 520; R = W - 300; y = 300
    for line in data.university_lines:
        up = line.upper()
        c.text(X, y, up, fit_font(c, up, serif_sb, 62, R - X), NAVY)
        y += 96
    y += 14
    c.text(X, y, data.department,
           fit_font(c, data.department, sans, 48, R - X), MUT)
    y += 150
    d.line([X, y, R, y], fill=LINE, width=3)
    d.rectangle([X, y - 3, X + 180, y + 4], fill=AMBER)
    y += 170
    # title without eyebrow (spine carries it)
    size, dy = (100, 130) if len(data.title_lines) > 3 else (112, 146)
    for line in data.title_lines:
        c.text(X, y, line, fit_font(c, line, black, size, R - X), INK)
        y += dy
    tall = _tall(data)
    y += 45 if tall else 70
    y = _course_card(c, data, X, y, R); y += 90 if tall else 160
    y = _info_cards(c, data, X, y, R)
    _motto(c, data, max(3180, y + 60), X, R)
    return c.img
