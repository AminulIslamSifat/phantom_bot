"""Draw the routine table image directly in code (Pillow).

Replaces the screenshot-API photo of the routine web page: same table,
same colours and layout as web/templates/routine_display.html +
web/static/site.css, rendered from the routine data itself.
No browser, no external API, works offline and in ~50 ms.
"""
from __future__ import annotations

import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
_FONT_DIR = ROOT / "coverpage" / "studio" / "assets" / "fonts"

WHITE = (255, 255, 255)
HEADER_BG = (249, 249, 249)
LAB_BG = (240, 243, 252)
PILL_BG = (219, 228, 251)
BORDER = (168, 173, 181)
TEXT = (15, 23, 42)
MUTED = (91, 100, 117)
ACCENT = (29, 78, 216)

# Column widths at 1920px, matching the web table's proportions.
DAY_W = 230
PERIOD_W = [175, 175, 195, 205, 205, 195, 175, 150, 95, 120]


def _font(bold: bool, size: int) -> ImageFont.FreeTypeFont:
    name = "NotoSansMono-Bold.ttf" if bold else "NotoSansMono-Regular.ttf"
    path = _FONT_DIR / name
    if not path.exists():  # system fallback
        path = Path("/usr/share/fonts/truetype/noto") / name
    return ImageFont.truetype(str(path), int(size))


def auto_merge(routine: list) -> list:
    """Same merging as the web page: consecutive identical course+teacher
    slots (up to 4) become one wide cell, rolls combined."""
    out = []
    for day in routine:
        slots, merged, i = day.get("slots", []), [], 0
        while i < len(slots):
            slot = slots[i]
            if slot.get("course") and not slot.get("colspan"):
                run = 1
                while (i + run < len(slots) and run < 4
                       and slots[i + run].get("course") == slot.get("course")
                       and slots[i + run].get("teacher") == slot.get("teacher")
                       and not slots[i + run].get("colspan")):
                    run += 1
                if run >= 2:
                    rolls = []
                    for x in slots[i:i + run]:
                        if x.get("roll") and x["roll"] not in rolls:
                            rolls.append(x["roll"])
                    merged.append({**slot, "colspan": run,
                                   "roll": ", ".join(rolls) or slot.get("roll")})
                    i += run
                    continue
            merged.append(slot)
            i += 1
        out.append({**day, "slots": merged})
    return out


def _fit(draw, text, bold, size, max_w):
    while size > 14 and draw.textlength(text, font=_font(bold, size)) > max_w:
        size -= 2
    return _font(bold, size)


def _center(draw, cx, y, text, font, fill, spacing=0):
    if spacing:
        w = sum(draw.textlength(c, font=font) for c in text) \
            + spacing * (len(text) - 1)
        x = cx - w / 2
        for ch in text:
            draw.text((x, y), ch, font=font, fill=fill)
            x += draw.textlength(ch, font=font) + spacing
        return w
    w = draw.textlength(text, font=font)
    draw.text((cx - w / 2, y), text, font=font, fill=fill)
    return w


def _period_label(draw, cx, y, text):
    """'1st' -> big 1 with small raised ST, like the web page."""
    m = re.match(r"^(\d+)(st|nd|rd|th)$", str(text), re.I)
    if not m:
        _center(draw, cx, y, str(text).upper(), _font(True, 27), MUTED, spacing=3)
        return
    num, suffix = m.group(1), m.group(2).upper()
    f_num, f_suf = _font(True, 30), _font(True, 19)
    w = draw.textlength(num, font=f_num) + 3 + draw.textlength(suffix, font=f_suf)
    x = cx - w / 2
    draw.text((x, y), num, font=f_num, fill=MUTED)
    draw.text((x + draw.textlength(num, font=f_num) + 3, y - 6),
              suffix, font=f_suf, fill=MUTED)


def render_routine_image(data: dict, size=(1920, 1080)) -> Image.Image:
    width, height = size
    scale = width / 1920
    periods = data.get("periods", [])
    times = data.get("times", [])
    routine = auto_merge(data.get("routine", []))

    # column x boundaries
    widths = [DAY_W] + PERIOD_W[:len(periods)]
    total = sum(widths)
    widths = [w * width / total for w in widths]
    xs = [0]
    for w in widths:
        xs.append(xs[-1] + w)

    header_h, time_h = 62 * scale, 57 * scale
    body_h = (height - header_h - time_h) / max(len(routine), 1)
    ys = [0, header_h, header_h + time_h]
    for i in range(len(routine)):
        ys.append(ys[-1] + body_h)

    img = Image.new("RGB", (width, height), WHITE)
    d = ImageDraw.Draw(img)

    # header backgrounds
    d.rectangle([0, 0, width, ys[2]], fill=HEADER_BG)
    # lab cell backgrounds
    for r, day in enumerate(routine):
        col = 1
        for slot in day["slots"]:
            span = int(slot.get("colspan") or 1)
            if slot.get("isLab"):
                d.rectangle([xs[col], ys[2 + r], xs[col + span], ys[3 + r]],
                            fill=LAB_BG)
            col += span

    # header text
    _center(d, xs[1] / 2, 16 * scale, "DAY / PERIOD",
            _font(True, int(24 * scale)), MUTED, spacing=2)
    _center(d, xs[1] / 2, ys[1] + 13 * scale, "TIME",
            _font(True, int(26 * scale)), MUTED, spacing=3)
    for i, period in enumerate(periods):
        cx = (xs[1 + i] + xs[2 + i]) / 2
        _period_label(d, cx, 15 * scale, period)
    for i, time in enumerate(times[:len(periods)]):
        cx = (xs[1 + i] + xs[2 + i]) / 2
        font = _fit(d, str(time), True, int(28 * scale), widths[1 + i] - 12)
        _center(d, cx, ys[1] + 12 * scale, str(time), font, MUTED)

    # body
    for r, day in enumerate(routine):
        top, bottom = ys[2 + r], ys[3 + r]
        mid = (top + bottom) / 2
        font = _fit(d, day.get("day", ""), True, int(34 * scale), widths[0] - 28)
        _center(d, xs[1] / 2, mid - 22 * scale, day.get("day", ""), font, TEXT)
        col = 1
        for slot in day["slots"]:
            span = int(slot.get("colspan") or 1)
            x0, x1 = xs[col], xs[col + span]
            cx, cell_w = (x0 + x1) / 2, x1 - x0
            course = slot.get("course")
            if not course:
                _center(d, cx, mid - 16 * scale, "-",
                        _font(False, int(26 * scale)), MUTED)
            else:
                lines = [(str(course), True, 36, TEXT)]
                if slot.get("teacher"):
                    lines.append((str(slot["teacher"]), False, 26, MUTED))
                pill = str(slot["roll"]) if slot.get("roll") else None
                block_h = 48 * scale + (38 * scale if len(lines) > 1 else 0) \
                    + (58 * scale if pill else 0)
                y = mid - block_h / 2
                for text, bold, size, fill in lines:
                    font = _fit(d, text, bold, int(size * scale), cell_w - 20)
                    _center(d, cx, y, text, font, fill)
                    y += (48 if bold else 38) * scale
                if pill:
                    font = _fit(d, pill, True, int(33 * scale), cell_w - 44)
                    tw = d.textlength(pill, font=font)
                    pad_x, pill_h = 16 * scale, 48 * scale
                    d.rounded_rectangle(
                        [cx - tw / 2 - pad_x, y + 4 * scale,
                         cx + tw / 2 + pad_x, y + 4 * scale + pill_h],
                        radius=pill_h / 2, fill=PILL_BG)
                    _center(d, cx, y + 10 * scale, pill, font, ACCENT)
            col += span

    # grid lines (drawn last, like border-collapse; merged cells have
    # no internal verticals in body rows)
    for y in ys:
        d.line([0, y, width, y], fill=BORDER, width=max(1, int(2 * scale)))
    d.line([xs[1], 0, xs[1], height], fill=BORDER, width=max(1, int(2 * scale)))
    for x in xs[2:-1]:  # header verticals run through both header rows
        d.line([x, 0, x, ys[2]], fill=BORDER, width=max(1, int(2 * scale)))
    for r, day in enumerate(routine):
        col = 1
        for slot in day["slots"]:
            span = int(slot.get("colspan") or 1)
            col += span
            if col < len(xs) - 1:
                d.line([xs[col], ys[2 + r], xs[col], ys[3 + r]],
                       fill=BORDER, width=max(1, int(2 * scale)))
    return img


def save_routine_image(data: dict, output_path, size=(1920, 1080)) -> str:
    img = render_routine_image(data, size=size)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix.lower() == ".pdf":
        img.save(out, "PDF", resolution=150.0)
    elif out.suffix.lower() in (".jpg", ".jpeg"):
        img.save(out, "JPEG", quality=92)
    else:
        img.save(out, "PNG")
    return str(out)
