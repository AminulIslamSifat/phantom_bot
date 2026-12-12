#!/usr/bin/env python3
"""Shared engine for the RUET cover-page design system.

Every design in designs/ is a small module exposing:
    META = {"id": "v50", "name": "...", "tags": [...], "palette": {...}}
    def render(data: CoverData) -> PIL.Image.Image: ...

Designs draw with the Canvas helper below (same API the original
generator scripts used: c.text / c.center / c.d / paste_logo), but all
words come from CoverData instead of being hardcoded.
"""
from __future__ import annotations

import importlib.util
import os
import traceback
from dataclasses import dataclass, field, fields
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 2480, 3508  # A4 @ 300 dpi
ROOT = Path(__file__).resolve().parent
DESIGNS_DIR = ROOT / "designs"
ASSETS_DIR = ROOT / "assets"
LOGO_PATH = ASSETS_DIR / "RUET-Logo.png"

_FONT_DIRS = [ROOT / "assets" / "fonts", Path("/usr/share/fonts/truetype/noto")]


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    for d in _FONT_DIRS:
        path = d / name
        if path.exists():
            return ImageFont.truetype(str(path), int(size))
    raise FileNotFoundError(f"font {name} not found in {_FONT_DIRS}")


# Font shortcuts (same names the original scripts used)
def sans(s): return font("NotoSans-Regular.ttf", s)
def sans_b(s): return font("NotoSans-Bold.ttf", s)
def sans_sb(s): return font("NotoSans-SemiBold.ttf", s)
def sans_i(s): return font("NotoSans-Italic.ttf", s)
def black(s): return font("NotoSansDisplay-Black.ttf", s)
def serif(s): return font("NotoSerif-Regular.ttf", s)
def serif_b(s): return font("NotoSerif-Bold.ttf", s)
def serif_sb(s): return font("NotoSerifDisplay-SemiBold.ttf", s)
def serif_i(s): return font("NotoSerif-Italic.ttf", s)


# ---------------------------------------------------------------- data
@dataclass
class CoverData:
    """All text on a cover. Defaults are Sifat's usual RUET CSE cover."""
    eyebrow: str = "LAB REPORT"
    title_lines: list = field(default_factory=lambda: [
        "Fundamentals of", "Technical Writing", "and Communication"])
    course_code: str = "CSE – 2200"
    course_name: str = "Technical Writing and Presentation Sessional"
    submitted_by_label: str = "SUBMITTED BY"
    submitted_by: str = "Your Name"
    submitted_by_details: list = field(default_factory=lambda: [
        "Roll: 0000000", "Section: C", "Session: 2024–2025"])
    submitted_to_label: str = "SUBMITTED TO"
    submitted_to: str = "Teacher Name"
    submitted_to_details: list = field(default_factory=lambda: [
        "Assistant Professor", "Department of CSE, RUET"])
    university_lines: list = field(default_factory=lambda: [
        "Rajshahi University of", "Engineering & Technology"])
    department: str = "Department of Computer Science & Engineering"
    motto: str = "Heaven’s Light is Our Guide"
    date: str = ""  # optional, e.g. "10 December 2026"; empty = not shown

    # -- derived helpers designs may use
    @property
    def university(self) -> str:
        return " ".join(self.university_lines)

    @property
    def university_upper(self) -> str:
        return self.university.upper()

    @property
    def title_text(self) -> str:
        return " ".join(self.title_lines)

    @property
    def submitted_by_details_joined(self) -> str:
        return "  ·  ".join(self.submitted_by_details)

    @property
    def submitted_to_details_joined(self) -> str:
        return ", ".join(self.submitted_to_details)

    @classmethod
    def from_dict(cls, d: dict) -> "CoverData":
        known = {f.name for f in fields(cls)}
        unknown = set(d) - known
        if unknown:
            raise ValueError(f"unknown CoverData field(s): {sorted(unknown)}")
        return cls(**d)

    def with_overrides(self, overrides: dict) -> "CoverData":
        """Return a copy with --set style overrides applied.

        List fields accept a list, or a string split on '|' (or newlines).
        """
        import copy
        data = copy.deepcopy(self)
        list_fields = {f.name for f in fields(self)
                       if isinstance(getattr(self, f.name), list)}
        for key, value in overrides.items():
            if not hasattr(data, key):
                raise ValueError(f"unknown CoverData field: {key}")
            if key in list_fields and isinstance(value, str):
                sep = "|" if "|" in value else "\n"
                value = [p.strip() for p in value.split(sep) if p.strip()]
            setattr(data, key, value)
        return data


def stress_data() -> CoverData:
    """Long-text stress case used by `cover check`."""
    return CoverData(
        eyebrow="LAB REPORT — EXPERIMENT NO. 12",
        title_lines=["Microprocessors and", "Assembly Language",
                     "Sessional Laboratory", "Work and Viva"],
        course_code="CSE – 2206",
        course_name="Microprocessors and Assembly Language Sessional "
                    "Based on CSE 2205 Theory",
        submitted_by="Md Aminul Islam Sifat Chowdhury",
        submitted_by_details=["Roll: 2403123", "Section: C",
                              "Session: 2024–2025", "Group: 07"],
        submitted_to="Dr. Sadia Zaman Mishu Rahman",
        submitted_to_details=["Assistant Professor",
                              "Department of Computer Science & Engineering",
                              "Rajshahi University of Engineering & Technology"],
        date="10 December 2026",
    )


@dataclass
class Palette:
    bg: tuple = (255, 255, 255)
    primary: tuple = (18, 48, 86)     # navy
    accent: tuple = (18, 122, 134)    # teal
    ink: tuple = (28, 34, 46)
    muted: tuple = (105, 114, 130)
    line: tuple = (214, 222, 232)
    tint: tuple = (238, 243, 248)

    def as_dict(self) -> dict:
        return {k: "#%02x%02x%02x" % tuple(v[:3])
                for k, v in self.__dict__.items()}


# Shared colours from the originals
NAVY = (18, 48, 86)
TEAL = (18, 122, 134)
INK = (28, 34, 46)
MUT = (105, 114, 130)
LINE = (214, 222, 232)
TINT = (238, 243, 248)


# ---------------------------------------------------------------- logo
_logo_cache = None


def _logo() -> Image.Image:
    global _logo_cache
    if _logo_cache is None:
        img = Image.open(LOGO_PATH).convert("RGBA")
        _logo_cache = img.crop(img.getbbox())
    return _logo_cache


def paste_logo(img: Image.Image, cx: float, y: float, height: int) -> int:
    """Paste logo centred at cx, top at y, given height. Returns width."""
    logo = _logo()
    w = int(logo.width * height / logo.height)
    resized = logo.resize((w, int(height)), Image.LANCZOS)
    img.paste(resized, (int(cx - w / 2), int(y)), resized)
    return w


def paste_logo_xy(img: Image.Image, x: float, y: float, height: int) -> int:
    """Paste logo with top-left at (x, y), given height. Returns width."""
    logo = _logo()
    w = int(logo.width * height / logo.height)
    resized = logo.resize((w, int(height)), Image.LANCZOS)
    img.paste(resized, (int(x), int(y)), resized)
    return w


# ---------------------------------------------------------------- canvas
# Last canvas created, so `cover check` can inspect text-overflow records
# even though render() only returns the image. Single-threaded use only.
LAST_CANVAS = None


class Canvas:
    """A4 canvas with text helpers + overflow tracking.

    Text drawn partly outside the canvas is recorded in .violations
    (shapes bleeding off-canvas are fine and not recorded).
    """

    def __init__(self, bg=(255, 255, 255)):
        global LAST_CANVAS
        self.img = Image.new("RGB", (W, H), bg)
        self.d = ImageDraw.Draw(self.img, "RGBA")
        self.violations: list[str] = []
        LAST_CANVAS = self

    def refresh(self):
        """Re-create the draw object after pasting (logo etc.)."""
        self.d = ImageDraw.Draw(self.img, "RGBA")
        return self.d

    def text_width(self, s, fnt, spacing=0) -> float:
        if spacing and s:
            return sum(self.d.textlength(c, font=fnt) for c in s) \
                + spacing * (len(s) - 1)
        return self.d.textlength(s, font=fnt)

    def _check(self, s, x, y, w, fnt):
        size = getattr(fnt, "size", 40)
        if x < -4 or y < -4 or x + w > W + 4 or y + size * 1.35 > H + 4:
            self.violations.append(
                f"text {s!r} at ({int(x)},{int(y)}) width {int(w)} "
                f"size {size} exceeds canvas")

    def text(self, x, y, s, fnt, fill, spacing=0):
        s = str(s)
        w = self.text_width(s, fnt, spacing)
        self._check(s, x, y, w, fnt)
        if spacing:
            cx = x
            for ch in s:
                self.d.text((cx, y), ch, font=fnt, fill=fill)
                cx += self.d.textlength(ch, font=fnt) + spacing
            return cx
        self.d.text((x, y), s, font=fnt, fill=fill)
        return x + w

    def center(self, s, y, fnt, fill, spacing=0, cx=None):
        s = str(s)
        cx = W // 2 if cx is None else cx
        w = self.text_width(s, fnt, spacing)
        self._check(s, cx - w / 2, y, w, fnt)
        if spacing:
            x = cx - w / 2
            for ch in s:
                self.d.text((x, y), ch, font=fnt, fill=fill)
                x += self.d.textlength(ch, font=fnt) + spacing
        else:
            self.d.text((cx - w / 2, y), s, font=fnt, fill=fill)
        return w

    def right(self, s, x_right, y, fnt, fill, spacing=0):
        w = self.text_width(str(s), fnt, spacing)
        return self.text(x_right - w, y, s, fnt, fill, spacing=spacing)


# Short alias matching the original scripts
C = Canvas


# ---------------------------------------------------------------- text fitting
def wrap_text(c: Canvas, s: str, fnt, max_w: float) -> list[str]:
    """Word-wrap s to max_w pixels at font fnt."""
    words, lines, cur = str(s).split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if cur and c.d.textlength(trial, font=fnt) > max_w:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines or [""]


def fit_font(c: Canvas, s: str, font_fn, size: int, max_w: float,
             min_size: int = 30, spacing: int = 0):
    """Largest font (<= size) at which s fits max_w. Never below min_size."""
    s = str(s)
    while size > min_size and c.text_width(s, font_fn(size), spacing) > max_w:
        size -= 4
    return font_fn(size)


def initials(name: str) -> str:
    """'Md Aminul Islam Sifat' -> 'AS'; 'Dr. Zulia Rahman' -> 'ZR'."""
    parts = [p for p in str(name).replace(".", " ").split()
             if p.lower() not in ("md", "dr", "mr", "mrs", "ms", "prof")]
    if not parts:
        return "?"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


# ---------------------------------------------------------------- shared body
def body(c: Canvas, data: CoverData, y: float, compact: bool = False,
         x: int = 340, right: int = None, pal: Palette = None) -> float:
    """The common body block from the originals: eyebrow, title, course
    card, submitted-by/to cards, motto (+ date). Returns bottom y."""
    pal = pal or Palette()
    right = W - 340 if right is None else right
    d = c.d
    # long content (4-line title, extra detail lines) tightens spacing
    # so the block still fits the page; default data keeps original rhythm
    tall = (len(data.title_lines) > 3 or len(data.submitted_by_details) > 3
            or len(data.submitted_to_details) > 3)
    c.text(x, y, data.eyebrow, fit_font(c, data.eyebrow, sans_b, 46,
                                        right - x, spacing=12),
           pal.accent, spacing=12)
    y += 125
    title_size, title_dy = (104, 134) if tall else (118, 150)
    for line in data.title_lines:
        c.text(x, y, line, fit_font(c, line, black, title_size, right - x),
               pal.ink)
        y += title_dy
    y += 40 if tall else (70 if compact else 100)
    course_lines = wrap_text(c, data.course_name, sans(48), right - x - 140)
    card_h = 275 + 68 * len(course_lines)
    d.rounded_rectangle([x, y, right, y + card_h], radius=32, fill=pal.tint)
    c.text(x + 70, y + 50, "COURSE", sans_b(40), pal.accent, spacing=10)
    c.text(x + 70, y + 120, data.course_code,
           fit_font(c, data.course_code, black, 88, right - x - 140),
           pal.primary)
    yy = y + 240
    for ln in course_lines:
        c.text(x + 70, yy, ln, sans(48), pal.muted)
        yy += 68
    y += card_h + (90 if tall else (150 if compact else 200))
    card_w = (right - x - 60) // 2
    people = [(data.submitted_by_label, data.submitted_by,
               data.submitted_by_details),
              (data.submitted_to_label, data.submitted_to,
               data.submitted_to_details)]
    # card height grows with wrapped names / extra detail lines
    prepared = []
    for head, name, lines in people:
        name_lines = wrap_text(c, name, sans_sb(54), card_w - 110)
        detail_lines = []
        for ln in lines:
            detail_lines += wrap_text(c, ln, sans(48), card_w - 110)
        prepared.append((head, name_lines, detail_lines))
    card_h = max(190 + 72 * len(nl) + 76 * len(dl) + 40
                 for _, nl, dl in prepared)
    card_h = max(card_h, 480 if tall else 600)
    for i, (head, name_lines, detail_lines) in enumerate(prepared):
        cx = x + i * (card_w + 60)
        d.rounded_rectangle([cx, y, cx + card_w, y + card_h], radius=30,
                            outline=pal.line, width=3)
        c.text(cx + 55, y + 60, head,
               fit_font(c, head, sans_b, 38, card_w - 110, spacing=6),
               pal.accent, spacing=6)
        yy = y + 150
        for ln in name_lines:
            c.text(cx + 55, yy, ln, sans_sb(54), pal.ink)
            yy += 72
        yy += 28
        for ln in detail_lines:
            c.text(cx + 55, yy, ln, sans(48), pal.muted)
            yy += 76
    y += card_h + (80 if tall else (130 if compact else 190))
    c.center(data.motto, y, fit_font(c, data.motto, serif_i, 52, right - x),
             pal.muted)
    y += 90
    if data.date:
        c.center(data.date, y, sans(46), pal.muted)
        y += 80
    return y


# ---------------------------------------------------------------- registry
def load_designs() -> tuple[dict, dict]:
    """Auto-discover designs/*.py (skipping _private files).

    Returns (designs, errors): designs maps id -> module, errors maps
    filename -> traceback string. A broken design never breaks the rest.
    """
    designs, errors = {}, {}
    for path in sorted(DESIGNS_DIR.glob("*.py")):
        if path.name.startswith("_"):
            continue
        try:
            spec = importlib.util.spec_from_file_location(
                f"cover_design_{path.stem}", path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            meta = module.META
            design_id = str(meta["id"])
            if design_id in designs:
                raise ValueError(f"duplicate design id {design_id!r}")
            if not callable(getattr(module, "render", None)):
                raise ValueError("module has no render(data) function")
            designs[design_id] = module
        except Exception:
            errors[path.name] = traceback.format_exc()
    return designs, errors


def sort_key(design_id: str):
    """v3 < v14 < v50 < anything-else (alphabetical)."""
    if design_id.startswith("v") and design_id[1:].isdigit():
        return (0, int(design_id[1:]), "")
    return (1, 0, design_id)


def save_image(img: Image.Image, out_path) -> Path:
    """Save as PNG or A4 PDF (by extension)."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix.lower() == ".pdf":
        img.save(out, "PDF", resolution=300.0)
    else:
        img.save(out)
    return out
