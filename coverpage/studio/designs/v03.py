import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (Canvas, Palette, W, H, NAVY, INK, MUT, LINE, paste_logo,
                  sans, sans_b, sans_sb, black, serif_sb, fit_font,
                  wrap_text, initials)
import random
from PIL import Image, ImageDraw

PAL = Palette(bg=(250, 251, 252), primary=(16, 42, 78),
              accent=(20, 145, 155), ink=INK, muted=MUT, line=LINE,
              tint=(232, 239, 247))
META = {"id": "v03", "name": "Navy side panel, logo badge in panel",
        "tags": ["side-panel", "navy", "badge", "cards"],
        "palette": PAL.as_dict()}


def render(data):
    c = Canvas(PAL.bg)
    d = c.d
    d.rectangle([0, 0, 430, H], fill=(16, 42, 78))
    d.rectangle([430, 0, 446, H], fill=(20, 145, 155))
    random.seed(7)
    for _ in range(46):
        x = random.randint(50, 380)
        yy = random.randint(80, H - 80)
        r = random.randint(4, 10)
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=(255, 255, 255, 70))
        if random.random() < .6:
            d.line([x, yy, x + random.randint(-90, 90), yy],
                   fill=(255, 255, 255, 45), width=3)
    # white badge + logo in panel
    d.rounded_rectangle([45, 120, 385, 560], radius=36, fill=(255, 255, 255))
    paste_logo(c.img, 215, 145, 390)
    c.refresh()
    d = c.d
    label = "LAB  REPORT" if data.eyebrow == "LAB REPORT" else data.eyebrow
    size = 120
    while size > 40 and c.text_width(label, black(size)) > 1520:
        size -= 6
    txt = Image.new('RGBA', (1600, 220), (0, 0, 0, 0))
    td = ImageDraw.Draw(txt)
    td.text((0, 40 if size == 120 else max(10, (220 - size) // 2 - 10)),
            label, font=black(size), fill=(255, 255, 255, 235))
    txt = txt.rotate(90, expand=True)
    c.img.paste(txt, (105, 1180), txt)
    c.refresh()
    d = c.d
    X = 620
    RIGHT = W - 260
    for r, col, wd in [(260, (31, 95, 153, 60), 26),
                       (190, (20, 145, 155, 70), 18),
                       (120, (16, 42, 78, 55), 12)]:
        d.ellipse([W - 260 - r, 120 - r, W - 260 + r, 120 + r],
                  outline=col, width=wd)
    y = 300
    uni = data.university_upper
    c.text(X, y, uni, fit_font(c, uni, sans_b, 38, RIGHT - X, spacing=5),
           (20, 145, 155), spacing=5)
    y += 95
    for ln in wrap_text(c, data.department, serif_sb(82), 1150):
        c.text(X, y, ln, fit_font(c, ln, serif_sb, 82, RIGHT - X), NAVY)
        y += 112
    y += 38
    d.line([X, y, RIGHT, y], fill=LINE, width=3)
    y += 230
    topic = (data.eyebrow + " TOPIC" if data.eyebrow == "LAB REPORT"
             else data.eyebrow)
    c.text(X, y, topic,
           fit_font(c, topic, sans_b, 40, RIGHT - X, spacing=9),
           (20, 145, 155), spacing=9)
    y += 105
    tall = len(data.title_lines) > 3
    tsize, tdy = (106, 134) if tall else (118, 150)
    for line in data.title_lines:
        c.text(X, y, line, fit_font(c, line, black, tsize, RIGHT - X), INK)
        y += tdy
    y += 110
    course_lines = wrap_text(c, data.course_name, sans(50), RIGHT - X - 140)
    card_h = 360 + 62 * (len(course_lines) - 1)
    d.rounded_rectangle([X, y, RIGHT, y + card_h], radius=34,
                        fill=(232, 239, 247))
    d.rectangle([X, y, X + 18, y + card_h], fill=(20, 145, 155))
    c.text(X + 70, y + 55, 'COURSE', sans_b(40), (20, 145, 155), spacing=9)
    c.text(X + 70, y + 130, data.course_code,
           fit_font(c, data.course_code, black, 92, RIGHT - X - 140), NAVY)
    yy = y + 255
    for ln in course_lines:
        c.text(X + 70, yy, ln, sans(50), MUT)
        yy += 62
    card_w = (RIGHT - X - 60) // 2
    people = [(data.submitted_by_label, data.submitted_by,
               data.submitted_by_details, NAVY),
              (data.submitted_to_label, data.submitted_to,
               data.submitted_to_details, (20, 145, 155))]
    prepared = []
    for head, name, lines, col in people:
        nl = wrap_text(c, name, sans_sb(58), card_w - 110)
        dl = []
        for ln in lines:
            dl += wrap_text(c, ln, sans(48), card_w - 110)
        prepared.append((head, name, nl, dl, col))
    people_h = max(560, max(235 + 78 * len(nl) + 18 + 70 * len(dl) + 20
                            for _, _, nl, dl, _ in prepared))
    y += card_h + (140 if tall or people_h > 560 else 220)
    for i, (head, name, nl, dl, col) in enumerate(prepared):
        x = X + i * (card_w + 60)
        d.rounded_rectangle([x, y, x + card_w, y + people_h], radius=30,
                            fill=(255, 255, 255), outline=LINE, width=3)
        d.ellipse([x + 55, y + 55, x + 125, y + 125], fill=col)
        ini = initials(name)
        w = d.textlength(ini, font=sans_b(36))
        c.text(x + 90 - w / 2, y + 68, ini, sans_b(36), (255, 255, 255))
        c.text(x + 55, y + 165, head,
               fit_font(c, head, sans_b, 38, card_w - 110, spacing=6),
               (20, 145, 155), spacing=6)
        yy = y + 235
        for ln in nl:
            c.text(x + 55, yy, ln, sans_sb(58), INK)
            yy += 78
        yy += 18
        for ln in dl:
            c.text(x + 55, yy, ln, sans(48), MUT)
            yy += 70
    y += people_h + (120 if tall or people_h > 560 else 260)
    d.line([X, y, RIGHT, y], fill=LINE, width=3)
    y += 80
    motto = f"“{data.motto}”"
    c.text(X, y, motto, fit_font(c, motto, sans, 50, RIGHT - X - 280), MUT)
    c.right('RUET · CSE', RIGHT, y, sans_b(44), NAVY)
    if data.date:
        c.text(X, y + 78, data.date,
               fit_font(c, data.date, sans, 44, RIGHT - X), MUT)
    return c.img
