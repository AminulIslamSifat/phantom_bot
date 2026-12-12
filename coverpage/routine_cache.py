"""Change-only routine image generation.

The PNG on disk is regenerated ONLY when the routine content hash
differs from the hash stored beside it (or the file is missing).
Unchanged routine -> existing file served as-is, zero rendering.
"""
from __future__ import annotations

import os
from pathlib import Path

from coverpage.routine_data import normalize_routine, routine_hash
from coverpage.routine_image import save_routine_image


def ensure_routine_image(week: str, data: dict, output_path) -> tuple[str, bool]:
    """Return (path, regenerated). Renders only on actual change."""
    data = normalize_routine(data)
    digest = routine_hash(data)
    out = Path(output_path)
    sidecar = out.with_suffix(out.suffix + ".hash")
    if out.exists() and sidecar.exists() \
            and sidecar.read_text(encoding="utf-8").strip() == digest:
        return str(out), False
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp" + out.suffix)
    save_routine_image(data, tmp, week=week)
    os.replace(tmp, out)
    sidecar.write_text(digest, encoding="utf-8")
    return str(out), True
