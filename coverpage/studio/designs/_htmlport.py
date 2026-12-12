"""Shared body renderer for the HTML-generator ports (v58-v66).

Underscore file: not registered as a design. Each port supplies its
own masthead/decoration and calls draw_body() with theme colours and
card/course styles. All text comes from CoverData; long stress text
wraps/shrinks via fit_font/wrap_text.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import (W, H, font, sans, sans_b, sans_sb, black, serif, serif_b,
                  serif_i, fit_font, wrap_text, paste_logo)


def mono(s):
    return font("NotoSansMono-Regular.ttf", s)


def mono_b(s):
    return font("NotoSansMono-Bold.ttf", s)


def dashed_rect(d, box, fill, width=4, dash=26, gap=18):
    x0, y0, x1, y1 = box
    x = x0
    while x < x1:
        d.line([x, y0, min(x + dash, x1), y0], fill=fill, width=width)
        d.line([x, y1, min(x + dash, x1), y1], fill=fill, width=width)
        x += dash + gap
    y = y0
    while y < y1:
        d.line([x0, y, x0, min(y + dash, y1)], fill=fill, width=width)
        d.line([x1, y, x1, min(y + dash, y1)], fill=fill, width=width)
        y += dash + gap


def logo_chip(c, cx, y, height, pad=34, radius=48, fill=(255, 255, 255)):
    """Logo on a white rounded chip (magazine/terminal in the HTML)."""
    from core import _logo
    w = int(_logo().width * height / _logo().height)
    c.d.rounded_rectangle([cx - w / 2 - pad, y - pad, cx + w / 2 + pad,
                           y + height + pad], radius=radius, fill=fill)
    paste_logo(c.img, cx, y, height)
    c.refresh()
    return w


def _people(data):
    return [(data.submitted_by_label, data.submitted_by,
             data.submitted_by_details),
            (data.submitted_to_label, data.submitted_to,
             data.submitted_to_details)]


def draw_body(c, data, x, r, y, *, ink, accent, muted,
              align="left", title_font=black, title_size=116,
              title_upper=False, eyebrow=True, eyebrow_color=None,
              course_fill=None, course_outline=None, course_dashed=False,
              course_radius=32, course_code_color=None,
              course_name_color=None, course_center=False,
              course_ruled=False, rule_color=None,
              card_fill=None, card_outline=None, card_radius=30,
              card_left_bar=None, card_top_arch=False, card_divider=None,
              name_font=sans_sb, label_font=sans_b, detail_font=sans,
              motto_color=None, gap_scale=1.0):
    """Eyebrow -> title -> course -> submitted cards -> motto/date."""
    d = c.d
    tall = (len(data.title_lines) > 3 or len(data.submitted_by_details) > 3
            or len(data.submitted_to_details) > 3)
    gs = gap_scale * (0.72 if tall else 1.0)
    width = r - x
    cx = (x + r) / 2

    def put(s, yy, fnt, fill, spacing=0):
        if align == "center":
            return c.center(s, yy, fnt, fill, spacing=spacing, cx=cx)
        return c.text(x, yy, s, fnt, fill, spacing=spacing)

    if eyebrow:
        put(data.eyebrow, y,
            fit_font(c, data.eyebrow, label_font, 46, width, spacing=12),
            eyebrow_color or accent, spacing=12)
        y += int(118 * gs) + 20
    tsize = title_size - 14 if tall else title_size
    for line in data.title_lines:
        s = line.upper() if title_upper else line
        put(s, y, fit_font(c, s, title_font, tsize, width), ink)
        y += int(tsize * 1.22)
    y += int(64 * gs)

    # ---- course block
    name_lines = wrap_text(c, data.course_name, detail_font(48), width - 180)
    ch = 250 + 66 * len(name_lines)
    if course_ruled:
        d.line([x, y, r, y], fill=rule_color or ink, width=14)
        d.line([x, y + ch + 30, r, y + ch + 30], fill=rule_color or ink,
               width=4)
        inner_x, inner_y = x, y + 44
    else:
        if course_fill or course_outline:
            if course_dashed:
                dashed_rect(d, [x, y, r, y + ch], course_outline, width=5)
            else:
                d.rounded_rectangle([x, y, r, y + ch], radius=course_radius,
                                    fill=course_fill, outline=course_outline,
                                    width=4 if course_outline else 1)
        inner_x, inner_y = x + 76, y + 44
    if course_center:
        c.center("COURSE", inner_y, label_font(38), accent, spacing=10, cx=cx)
        c.center(data.course_code, inner_y + 66,
                 fit_font(c, data.course_code, title_font, 84, width - 200),
                 course_code_color or ink, cx=cx)
        yy = inner_y + 178
        for ln in name_lines:
            c.center(ln, yy, detail_font(46), course_name_color or muted,
                     cx=cx)
            yy += 64
    else:
        c.text(inner_x, inner_y, "COURSE", label_font(38), accent, spacing=10)
        c.text(inner_x, inner_y + 66, data.course_code,
               fit_font(c, data.course_code, title_font, 84, width - 180),
               course_code_color or ink)
        yy = inner_y + 178
        for ln in name_lines:
            c.text(inner_x, yy, ln, detail_font(46),
                   course_name_color or muted)
            yy += 64
    y += ch + (30 if course_ruled else 0) + int(120 * gs)

    # ---- submitted cards
    card_w = (width - 56) // 2
    prepared = []
    for head, name, lines in _people(data):
        nl = wrap_text(c, name, name_font(54), card_w - 120)
        dl = []
        for ln in lines:
            dl += wrap_text(c, ln, detail_font(47), card_w - 120)
        prepared.append((head, nl, dl))
    card_h = max(196 + 72 * len(nl) + 74 * len(dl) + 36
                 for _, nl, dl in prepared)
    card_h = max(card_h, 500 if tall else 560)
    for i, (head, nl, dl) in enumerate(prepared):
        bx = x + i * (card_w + 56)
        if card_top_arch:
            # big rounded top corners, small rounded bottom (floral)
            d.rounded_rectangle([bx, y, bx + card_w, y + card_h],
                                radius=card_radius, fill=card_fill,
                                corners=(True, True, False, False))
            d.rounded_rectangle([bx, y + card_h - 120, bx + card_w,
                                 y + card_h], radius=44, fill=card_fill,
                                corners=(False, False, True, True))
            if card_outline:
                d.arc([bx, y, bx + 2 * card_radius, y + 2 * card_radius],
                      start=180, end=270, fill=card_outline, width=3)
                d.arc([bx + card_w - 2 * card_radius, y, bx + card_w,
                       y + 2 * card_radius], start=270, end=360,
                      fill=card_outline, width=3)
                d.line([bx + card_radius, y, bx + card_w - card_radius, y],
                       fill=card_outline, width=3)
                d.line([bx, y + card_radius, bx, y + card_h - 44],
                       fill=card_outline, width=3)
                d.line([bx + card_w, y + card_radius, bx + card_w,
                        y + card_h - 44], fill=card_outline, width=3)
                d.arc([bx, y + card_h - 88, bx + 88, y + card_h],
                      start=90, end=180, fill=card_outline, width=3)
                d.arc([bx + card_w - 88, y + card_h - 88, bx + card_w,
                       y + card_h], start=0, end=90, fill=card_outline,
                      width=3)
                d.line([bx + 44, y + card_h, bx + card_w - 44, y + card_h],
                       fill=card_outline, width=3)
        elif card_fill or card_outline:
            d.rounded_rectangle([bx, y, bx + card_w, y + card_h],
                                radius=card_radius, fill=card_fill,
                                outline=card_outline,
                                width=4 if card_outline else 1)
        if card_left_bar:
            d.rectangle([bx, y + 6, bx + 9, y + card_h - 6],
                        fill=card_left_bar)
        if card_divider and i == 1:
            d.line([bx - 28, y, bx - 28, y + card_h], fill=card_divider,
                   width=3)
        tx = bx + 62
        top = y + (120 if card_top_arch else 56)
        if align == "center" and card_top_arch:
            ccx = bx + card_w / 2
            c.center(head, top, fit_font(c, head, label_font, 37,
                                         card_w - 120, spacing=6),
                     accent, spacing=6, cx=ccx)
            yy = top + 92
            for ln in nl:
                c.center(ln, yy, name_font(54), ink, cx=ccx)
                yy += 72
            yy += 24
            for ln in dl:
                c.center(ln, yy, detail_font(47), muted, cx=ccx)
                yy += 74
        else:
            c.text(tx, top, head,
                   fit_font(c, head, label_font, 37, card_w - 120, spacing=6),
                   accent, spacing=6)
            yy = top + 92
            for ln in nl:
                c.text(tx, yy, ln, name_font(54), ink)
                yy += 72
            yy += 24
            for ln in dl:
                c.text(tx, yy, ln, detail_font(47), muted)
                yy += 74
    y += card_h + int(110 * gs)

    # ---- motto + date
    c.center(data.motto, y, fit_font(c, data.motto, serif_i, 52, width),
             motto_color or muted, cx=cx)
    y += 88
    if data.date:
        c.center(data.date, y, detail_font(46), motto_color or muted, cx=cx)
        y += 76
    return y
