"""Cover Page section for the Phantom Bot website (/panel/cover).

The 54 cover designs live in coverpage/studio/ (Pillow, server-side
rendering — no in-browser Python runtime). Subjects, teachers and
experiment titles come from the same MongoDB collections the Telegram
bot and the Settings pages use (subject_teachers / subject_experiments),
so editing them in Settings updates the cover section and the bot.

If MongoDB is unreachable or still holds only the old semester's
subjects, the current CSE 2-2 list in coverpage/current_subjects.json
is served instead, so the page is never empty or stale.
"""
from __future__ import annotations

import io
import json
import re
import sys
import threading
import time
from pathlib import Path

from flask import jsonify, render_template, request, send_file

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "coverpage" / "studio"))

from core import CoverData, load_designs, sort_key  # noqa: E402

DESIGNS, DESIGN_ERRORS = load_designs()
CURRENT = json.loads(
    (ROOT / "coverpage" / "current_subjects.json").read_text(encoding="utf-8"))
TEACHER_DIRECTORY = json.loads(
    (Path(__file__).parent / "cover_teachers.json").read_text(encoding="utf-8"))

RENDER_LOCK = threading.Lock()
_data_cache: dict = {"data": None, "expires_at": 0.0}

DEPT_LONG = {
    "CSE": "Computer Science & Engineering",
    "EEE": "Electrical & Electronic Engineering",
    "MATH": "Mathematics",
    "HUM": "Humanities",
}


def normalize(key: str) -> str:
    return re.sub(r"[\s\-]+", "", str(key)).upper()


def _teacher_out(raw: dict) -> dict | None:
    if not isinstance(raw, dict) or not str(raw.get("name", "")).strip():
        return None
    dept = str(raw.get("department") or raw.get("deptLong") or "").strip()
    if dept.upper() in DEPT_LONG:
        dept = DEPT_LONG[dept.upper()]
    if not dept and raw.get("dept_short"):
        dept = DEPT_LONG.get(str(raw["dept_short"]).upper(), str(raw["dept_short"]))
    return {
        "name": str(raw["name"]).strip(),
        "designation": str(raw.get("designation", "")).strip(),
        "deptLong": dept or "Computer Science & Engineering",
    }


def _experiments_out(raw) -> list:
    out = []
    if isinstance(raw, dict):
        for no, detail in raw.items():
            title = detail.get("title", "") if isinstance(detail, dict) else str(detail)
            if str(title).strip():
                out.append({"no": str(no), "title": str(title).strip()})
    out.sort(key=lambda e: int(e["no"]) if e["no"].isdigit() else 9999)
    return out


def _fallback_subjects() -> list:
    subjects = []
    for s in CURRENT["subjects"]:
        teachers = [t for t in (_teacher_out(t) for t in s["teachers"]) if t]
        subjects.append({
            "code": s["subject"], "title": s["title"], "type": s["type"],
            "teachers": teachers, "experiments": [],
        })
    return subjects


def _subjects_from_db(phantom_db) -> list:
    exp_by_norm = {}
    for doc in phantom_db["subject_experiments"].find():
        exp_by_norm[doc.get("normalized") or normalize(doc.get("subject", ""))] = \
            _experiments_out(doc.get("experiments", {}))
    subjects = []
    for doc in phantom_db["subject_teachers"].find():
        if doc.get("active") is False:
            continue  # old-semester subjects stay in Settings, off the cover page
        teachers, seen = [], set()
        for key in ("1", "2"):
            t = _teacher_out(doc.get(key, {}))
            if t and t["name"].lower() not in seen:
                seen.add(t["name"].lower())
                teachers.append(t)
        code = str(doc.get("subject", "")).strip()
        if not code:
            continue
        subjects.append({
            "code": code,
            "title": str(doc.get("title", "")).strip(),
            "type": doc.get("type", "sessional"),
            "teachers": teachers,
            "experiments": exp_by_norm.get(
                doc.get("normalized") or normalize(code), []),
        })
    subjects.sort(key=lambda s: (s["code"].split()[0], s["code"]))
    return subjects


def cover_data(phantom_db) -> dict:
    now = time.time()
    if _data_cache["data"] is not None and _data_cache["expires_at"] > now:
        return _data_cache["data"]
    subjects, source = [], "fallback"
    try:
        subjects = _subjects_from_db(phantom_db)
        if subjects:
            source = "phantom"
    except Exception as e:  # Mongo down must not break the cover page
        print(f"[cover] subject load error: {e}")
    # Stale-DB guard: if none of the current semester's subjects are
    # active yet (pre-sync deploy), serve the current list, not 2-1.
    current_codes = {normalize(s["subject"]) for s in CURRENT["subjects"]}
    if not any(normalize(s["code"]) in current_codes for s in subjects):
        subjects, source = _fallback_subjects(), "fallback"
    data = {
        "subjects": subjects,
        "teachers": TEACHER_DIRECTORY,
        "source": source,
        "semester": CURRENT["label"],
    }
    _data_cache.update(data=data, expires_at=now + 60)
    return data


def clear_cover_cache() -> None:
    _data_cache.update(data=None, expires_at=0.0)


# ------------------------------------------------------------------ render
_LIST_FIELDS = {"title_lines", "submitted_by_details",
                "submitted_to_details", "university_lines"}
_STR_FIELDS = {"eyebrow", "course_code", "course_name", "submitted_by_label",
               "submitted_by", "submitted_to_label", "submitted_to",
               "department", "motto", "date"}


def clean_fields(raw) -> dict:
    out: dict = {}
    if not isinstance(raw, dict):
        return out
    for key in _STR_FIELDS:
        if isinstance(raw.get(key), str):
            out[key] = raw[key].strip()[:300]
    for key in _LIST_FIELDS:
        val = raw.get(key)
        if isinstance(val, str):
            val = val.split("\n")
        if isinstance(val, list):
            lines = [str(v).strip()[:200] for v in val[:8]]
            out[key] = [ln for ln in lines if ln] or [""]
    return out


def render_image(design_id: str, fields: dict, bw: bool = False):
    module = DESIGNS.get(design_id)
    if module is None:
        return None
    data = CoverData.from_dict({**CoverData().__dict__, **fields})
    with RENDER_LOCK:  # engine canvas tracking is not thread-safe
        img = module.render(data).convert("RGB")
    if bw:  # print-shop mode: grayscale, cheaper and photocopy-safe
        img = img.convert("L").convert("RGB")
    return img


def safe_filename(payload: dict, ext: str) -> str:
    fields = payload.get("fields") or {}
    code = re.sub(r"[^a-z0-9]+", "-",
                  str(fields.get("course_code", "")).lower()).strip("-")
    kind = "lab-report" if payload.get("coverType") == "lab" else "assignment"
    number = re.sub(r"[^a-z0-9]+", "", str(payload.get("number", "")).lower())
    roll = ""
    for line in fields.get("submitted_by_details") or []:
        m = re.search(r"(\d{7})", str(line))
        if m:
            roll = m.group(1)
            break
    parts = ["cover", code, kind, number, roll, str(payload.get("designId", ""))]
    return "-".join(p for p in parts if p) + "." + ext


def register_cover_routes(app, phantom_db) -> None:
    @app.route("/cover")
    def cover_page():
        return render_template("cover.html")

    @app.route("/cover/api/data")
    def cover_api_data():
        resp = jsonify(cover_data(phantom_db))
        resp.headers["Cache-Control"] = "public, max-age=60"
        return resp

    @app.route("/cover/api/designs")
    def cover_api_designs():
        designs = []
        for design_id in sorted(DESIGNS, key=sort_key):
            meta = DESIGNS[design_id].META
            designs.append({
                "id": design_id,
                "name": meta.get("name", design_id),
                "tags": meta.get("tags", []),
                "palette": meta.get("palette", {}),
                # relative: resolves under /panel/ in production, / locally
                "thumb": f"static/cover/thumbs/{design_id}.jpg",
            })
        return jsonify(designs=designs)

    @app.route("/cover/api/preview", methods=["POST"])
    def cover_api_preview():
        payload = request.get_json(silent=True) or {}
        img = render_image(str(payload.get("designId", "v50")),
                           clean_fields(payload.get("fields") or {}),
                           bw=bool(payload.get("bw")))
        if img is None:
            return jsonify(error="unknown design"), 404
        img.thumbnail((900, 1273))
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=86)
        buf.seek(0)
        resp = send_file(buf, mimetype="image/jpeg")
        resp.headers["Cache-Control"] = "no-store"
        return resp

    @app.route("/cover/api/download/<fmt>", methods=["POST"])
    def cover_api_download(fmt):
        if fmt not in ("pdf", "png"):
            return jsonify(error="format must be pdf or png"), 400
        payload = request.get_json(silent=True) or {}
        img = render_image(str(payload.get("designId", "v50")),
                           clean_fields(payload.get("fields") or {}),
                           bw=bool(payload.get("bw")))
        if img is None:
            return jsonify(error="unknown design"), 404
        buf = io.BytesIO()
        if fmt == "pdf":
            img.save(buf, "PDF", resolution=300.0)
            mime = "application/pdf"
        else:
            img.save(buf, "PNG")
            mime = "image/png"
        buf.seek(0)
        return send_file(buf, mimetype=mime, as_attachment=True,
                         download_name=safe_filename(payload, fmt))

    @app.route("/cover/healthz")
    def cover_healthz():
        return jsonify(ok=True, designs=len(DESIGNS),
                       design_errors=list(DESIGN_ERRORS))
