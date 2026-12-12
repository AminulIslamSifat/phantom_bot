"""One canonical routine data shape for editor, display, bot and image.

Every path that touches routine data goes through normalize_routine():
the web editor save, the routine pages, the bot image updater and the
PNG/PDF endpoints. Same data in -> same data out -> same content hash,
so the image is regenerated only when the routine actually changes.
"""
from __future__ import annotations

import hashlib
import json

WEEKS = ("odd", "even")
DAYS = ["Saturday", "Sunday", "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday"]


def _clean(value) -> str:
    return str(value).strip() if value is not None else ""


def normalize_slot(slot: dict) -> dict:
    slot = slot if isinstance(slot, dict) else {}
    course = _clean(slot.get("course")) or None
    out: dict = {"course": course}
    if course:
        teacher = _clean(slot.get("teacher"))
        roll = _clean(slot.get("roll"))
        if teacher:
            out["teacher"] = teacher
        if roll:
            out["roll"] = roll
        if slot.get("isLab"):
            out["isLab"] = True
    try:
        span = int(slot.get("colspan") or 1)
    except (TypeError, ValueError):
        span = 1
    if span > 1:
        out["colspan"] = span
    return out


def normalize_routine(data: dict) -> dict:
    """Canonical form. Raises ValueError with a human message on bad data."""
    if not isinstance(data, dict):
        raise ValueError("Routine data must be an object.")
    periods = [_clean(p) for p in data.get("periods") or []]
    times = [_clean(t) for t in data.get("times") or []]
    if not periods:
        raise ValueError("At least one period is required.")
    if len(times) < len(periods):
        times += [""] * (len(periods) - len(times))
    times = times[:len(periods)]

    routine = []
    for day in data.get("routine") or []:
        if not isinstance(day, dict):
            continue
        name = _clean(day.get("day"))
        if not name:
            continue
        slots = [normalize_slot(s) for s in day.get("slots") or []]
        used = sum(s.get("colspan", 1) for s in slots)
        if used > len(periods):
            raise ValueError(
                f"{name} uses {used} periods but only "
                f"{len(periods)} exist. Shorten a class duration.")
        while used < len(periods):  # pad: every day spans every period
            slots.append({"course": None})
            used += 1
        routine.append({"day": name, "slots": slots})
    if not routine:
        raise ValueError("At least one day is required.")
    return {"periods": periods, "times": times, "routine": routine}


def routine_hash(data: dict) -> str:
    """Content hash of the canonical routine — the change detector."""
    canonical = json.dumps(normalize_routine(data), sort_keys=True,
                           ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]
