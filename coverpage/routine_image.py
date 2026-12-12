"""Draw the routine table image directly in code (Pillow).

Design A-improved, critique 8.2/10: theory plain like the website,
only labs carded.

Design: the plain website table, refined — white, calm, one accent.
Theory classes plain, labs as soft inset cards, merged lab time,
footer identifying section/week. Critique-gated at 8/10 before adoption.
No browser, no screenshot API, works offline in ~0.1 s.
"""
from __future__ import annotations

import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
_FONT_DIR = ROOT / "coverpage" / "studio" / "assets" / "fonts"

WHITE = (255, 255, 255)
HEADER_BG = (248, 250, 252)
LAB_BG = (238, 242, 255)
LAB_EDGE = (199, 210, 254)
PILL_BG = (224, 231, 255)
PILL_INK = (55, 48, 163)
BORDER = (237, 242, 247)
TEXT = (15, 23, 42)
MUTED = (100, 116, 139)
SLATE = (71, 85, 105)
TEACHER_INK = (51, 65, 85)

# Measured from the website table, then tuned: narrower day/break,
# wider period columns so MATH 2213 breathes.
DAY_W = 228
PERIOD_W = [150, 222, 230, 212, 212, 188, 118, 146, 103, 142]


def _font(bold: bool, size: float) -> ImageFont.FreeTypeFont:
    name = "NotoSans-SemiBold.ttf" if bold else "NotoSans-Regular.ttf"
    path = _FONT_DIR / name
    if not path.exists():
        path = Path("/usr/share/fonts/truetype/noto") / name
    return ImageFont.truetype(str(path), int(size))


def auto_merge(routine: list) -> list:
    """Consecutive identical course+teacher slots (up to 4) merge into
    one wide cell, rolls combined — same rule as the web page."""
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
    while size > 15 and draw.textlength(
            text, font=_font(bold, size)) > max_w:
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


def render_routine_image(data: dict, size=(1920, 912),
                         week: str | None = None) -> Image.Image:
    width, height = size
    s = width / 1920
    periods = data.get("periods", [])
    times = [str(t).replace("-", "–") for t in data.get("times", [])]
    routine = auto_merge(data.get("routine", []))
    break_cols = {i for i, p in enumerate(periods)
                  if str(p).strip().lower() == "break"}

    widths = [DAY_W] + PERIOD_W[:len(periods)]
    widths = [w * width / sum(widths) for w in widths]
    xs = [0]
    for w in widths:
        xs.append(xs[-1] + w)
    footer_h = 48 * s
    header_h, time_h = 62 * s, 57 * s
    body_top = header_h + time_h
    body_h = (height - footer_h - body_top) / max(len(routine), 1)
    ys = [0, header_h, body_top] + \
        [body_top + i * body_h for i in range(1, len(routine) + 1)]

    img = Image.new("RGB", (width, height), WHITE)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width, body_top], fill=HEADER_BG)
    d.rectangle([0, body_top, xs[1], height - footer_h], fill=HEADER_BG)
    for i in break_cols:
        d.rectangle([xs[1 + i], 0, xs[2 + i], height - footer_h],
                    fill=HEADER_BG)

    # lab cards (theory stays plain — the card means "lab")
    for r, day in enumerate(routine):
        col = 1
        for slot in day["slots"]:
            span = int(slot.get("colspan") or 1)
            if slot.get("isLab") and slot.get("course"):
                d.rounded_rectangle(
                    [xs[col] + 12 * s, ys[2 + r] + 8 * s,
                     xs[col + span] - 12 * s, ys[3 + r] - 8 * s],
                    radius=16 * s, fill=LAB_BG, outline=LAB_EDGE,
                    width=max(1, int(2 * s)))
            col += span

    # header
    _center(d, xs[1] / 2, 17 * s, "DAY / PERIOD",
            _font(True, 22 * s), MUTED, spacing=2)
    _center(d, xs[1] / 2, header_h + 14 * s, "TIME",
            _font(True, 22 * s), MUTED, spacing=3)
    # split lab time ("2:30–", "–––", "–4:00") reads as one range
    merged_time = {}
    raw = [str(t).strip() for t in data.get("times", [])]
    for i in range(len(raw) - 2):
        a, b, c = raw[i], raw[i + 1], raw[i + 2]
        if a.endswith("-") and set(b) <= {"-"} and c.startswith("-"):
            merged_time[i] = (i + 2, f"{a[:-1]}–{c[1:]}")
    skip = {j for i, (end, _) in merged_time.items()
            for j in range(i + 1, end + 1)}
    for i, period in enumerate(periods):
        cx = (xs[1 + i] + xs[2 + i]) / 2
        m = re.match(r"^(\d+)(st|nd|rd|th)$", str(period), re.I)
        if m:
            f_num, f_suf = _font(True, 32 * s), _font(True, 16 * s)
            w = d.textlength(m.group(1), font=f_num) + 2 \
                + d.textlength(m.group(2).upper(), font=f_suf)
            x = cx - w / 2
            d.text((x, 14 * s), m.group(1), font=f_num, fill=TEXT)
            d.text((x + d.textlength(m.group(1), font=f_num) + 2, 9 * s),
                   m.group(2).upper(), font=f_suf, fill=SLATE)
        else:
            _center(d, cx, 18 * s, str(period).upper(),
                    _font(True, 22 * s), MUTED, spacing=2)
        if i in merged_time:
            end, label = merged_time[i]
            _center(d, (xs[1 + i] + xs[2 + end]) / 2, header_h + 13 * s,
                    label, _font(True, 25 * s), SLATE)
        elif i < len(times) and i not in skip:
            font = _fit(d, times[i], True, 25 * s, widths[1 + i] - 12 * s)
            _center(d, cx, header_h + 13 * s, times[i], font, SLATE)

    # body
    for r, day in enumerate(routine):
        mid = (ys[2 + r] + ys[3 + r]) / 2
        _center(d, xs[1] / 2, mid - 19 * s, day.get("day", ""),
                _font(True, 30 * s), TEXT)
        col = 1
        for slot in day["slots"]:
            span = int(slot.get("colspan") or 1)
            cx = (xs[col] + xs[col + span]) / 2
            cell_w = xs[col + span] - xs[col]
            course = slot.get("course")
            if course:
                teacher = slot.get("teacher")
                if teacher:
                    teacher = str(teacher).replace(" Lab / ", " / ") \
                        .replace(" - ", " · ")
                pill = str(slot["roll"]).replace(",", ", ") \
                    if slot.get("roll") else None
                block_h = (44 + (36 if teacher else 0)
                           + (54 if pill else 0)) * s
                y = mid - block_h / 2
                font = _fit(d, str(course), True, 32 * s, cell_w - 20 * s)
                _center(d, cx, y, str(course), font, TEXT)
                y += 44 * s
                if teacher:
                    font = _fit(d, teacher, False, 28 * s, cell_w - 64 * s)
                    _center(d, cx, y, teacher, font, TEACHER_INK)
                    y += 36 * s
                if pill:
                    font = _fit(d, pill, True, 27 * s, cell_w - 64 * s)
                    tw = d.textlength(pill, font=font)
                    d.rounded_rectangle(
                        [cx - tw / 2 - 17 * s, y + 6 * s,
                         cx + tw / 2 + 17 * s, y + 46 * s],
                        radius=20 * s, fill=PILL_BG)
                    _center(d, cx, y + 11 * s, pill, font, PILL_INK)
            col += span

    # grid
    lw = max(1, int(2 * s))
    for y in ys:
        d.line([0, y, width, y], fill=BORDER, width=lw)
    d.line([xs[1], 0, xs[1], height - footer_h], fill=BORDER, width=lw)
    for x in xs[2:-1]:
        d.line([x, 0, x, header_h], fill=BORDER, width=lw)
    merged_starts = {1 + i for i in merged_time}
    for idx, x in enumerate(xs[2:-1], start=2):
        if idx - 1 in merged_starts or \
                any(1 + i < idx <= 1 + end
                    for i, (end, _) in merged_time.items()):
            continue
        d.line([x, header_h, x, body_top], fill=BORDER, width=lw)
    for r, day in enumerate(routine):
        col = 1
        for slot in day["slots"]:
            col += int(slot.get("colspan") or 1)
            if col < len(xs) - 1:
                d.line([xs[col], ys[2 + r], xs[col], ys[3 + r]],
                       fill=BORDER, width=lw)

    # footer identification
    d.line([0, height - footer_h, width, height - footer_h],
           fill=BORDER, width=lw)
    label = "CSE 2-2 · Section C"
    if week:
        label += f" — {week.capitalize()} Week"
    d.text((18 * s, height - footer_h + 11 * s), label,
           font=_font(True, 24 * s), fill=SLATE)
    d.rectangle([1, 1, width - 2, height - 2],
                outline=(203, 213, 225), width=lw)
    return img


def save_routine_image(data: dict, output_path, size=(1920, 912),
                       week: str | None = None) -> str:
    img = render_routine_image(data, size=size, week=week)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix.lower() == ".pdf":
        img.save(out, "PDF", resolution=150.0)
    elif out.suffix.lower() in (".jpg", ".jpeg"):
        img.save(out, "JPEG", quality=92)
    else:
        img.save(out, "PNG")
    return str(out)
