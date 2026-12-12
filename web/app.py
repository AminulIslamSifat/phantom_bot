
"""
Flask web admin panel — migrated from ruet-cse.
All original logic preserved; adapted for phantom_bot monorepo structure.
"""

from dotenv import load_dotenv
load_dotenv()

import os
import json
from pathlib import Path
from urllib.parse import quote_plus
from flask import Flask, Response, render_template, request, redirect, url_for, jsonify, session
from pymongo import MongoClient
from bson.objectid import ObjectId
import bson
from datetime import datetime, date, timezone, timedelta
import re
from concurrent.futures import ThreadPoolExecutor


class _PrefixMiddleware:
    """WSGI middleware that strips a URL prefix so Flask sees clean paths
    while generating URLs with the prefix intact."""

    def __init__(self, app, prefix: str):
        self.app = app
        self.prefix = prefix.rstrip("/")

    def __call__(self, environ, start_response):
        script_name = environ.get("SCRIPT_NAME", "")
        path_info = environ.get("PATH_INFO", "")
        # Strip prefix from PATH_INFO so Flask routes match
        if path_info.startswith(self.prefix):
            environ["PATH_INFO"] = path_info[len(self.prefix):] or "/"
        environ["SCRIPT_NAME"] = script_name + self.prefix
        return self.app(environ, start_response)


BASE_DIR = Path(__file__).parent

# ── MongoDB ────────────────────────────────────────────────────────────────
MONGODB_USERNAME     = os.environ.get("MONGODB_USERNAME", "")
MONGODB_USER_PASSWORD = os.environ.get("MONGODB_USER_PASSWORD", "")

if MONGODB_USERNAME and MONGODB_USER_PASSWORD:
    client = MongoClient(
        f"mongodb+srv://{quote_plus(MONGODB_USERNAME)}:{quote_plus(MONGODB_USER_PASSWORD)}"
        "@cluster0.5ckeilq.mongodb.net/?appName=Cluster0",
        serverSelectionTimeoutMS=5000)
else:
    # No credentials (local dev): importing must not crash. Queries fail
    # fast and pages that can fall back (cover page) do.
    print("[web] MongoDB credentials missing — database features unavailable")
    client = MongoClient("mongodb://127.0.0.1:27017", serverSelectionTimeoutMS=1500)
schedule_db  = client["schedule"]
phantom_db   = client["phantom_bot_db"]

# ── Admin Auth ────────────────────────────────────────────────────────────
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired

ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin")
_auth_serializer: URLSafeTimedSerializer | None = None
AUTH_COOKIE = "admin_token"
AUTH_MAX_AGE = 86400  # 24h


def _get_serializer(app) -> URLSafeTimedSerializer:
    global _auth_serializer
    if _auth_serializer is None:
        _auth_serializer = URLSafeTimedSerializer(app.secret_key, salt="admin-auth")
    return _auth_serializer


def _is_admin_logged_in(app) -> bool:
    token = request.cookies.get(AUTH_COOKIE)
    if not token:
        return False
    try:
        _get_serializer(app).loads(token, max_age=AUTH_MAX_AGE)
        return True
    except (BadSignature, SignatureExpired):
        return False

SCHEDULE_TYPES = ["CT", "Assignment", "Semester Final", "Backlog"]

_home_stats_cache = {"data": None, "expires_at": None}


def clear_home_stats_cache():
    _home_stats_cache["data"] = None


def get_collection(schedule_type: str):
    return schedule_db[schedule_type.lower().replace(" ", "_")]


def normalize(key: str) -> str:
    return re.sub(r"[\s\-]+", "", key).upper()


def _routine_path(week: str) -> Path:
    return BASE_DIR / f"routine_{week}_week.json"


def _load_routine(week: str) -> dict:
    """Canonical routine data — editor, pages, bot and image all read
    this exact shape (coverpage.routine_data.normalize_routine)."""
    from coverpage.routine_data import normalize_routine
    raw = None
    try:
        doc = phantom_db["routine"].find_one({"_id": f"{week}_week"})
        if doc:
            raw = {k: doc.get(k) for k in ("periods", "times", "routine")}
    except Exception as e:
        print(f"[_load_routine] MongoDB fetch error: {e}")
    if not raw or not raw.get("routine"):
        p = _routine_path(week)
        if p.exists():
            raw = json.loads(p.read_text(encoding="utf-8"))
    if not raw:
        return {"periods": [], "times": [], "routine": []}
    try:
        return normalize_routine(raw)
    except ValueError:
        return raw


def _current_week() -> str:
    """Odd/even this week — same calibration the bot uses."""
    try:
        doc = phantom_db["routine_week_selector"].find_one(
            {"id": "routine_week_selector"}) or {}
        selector = doc.get("week", "odd")
    except Exception:
        selector = "odd"
    from datetime import date as _date
    calibration = _date(2026, 7, 9) if selector == "even" else _date(2026, 7, 2)
    weeks = (_date.today() - calibration).days // 7
    is_even = weeks % 2 == 0
    return "even" if is_even else "odd"


def _today_context() -> dict:
    from datetime import date as _date
    week = _current_week()
    data = _load_routine(week)
    today_name = _date.today().strftime("%A")
    classes = []
    for day in data.get("routine", []):
        if day.get("day") != today_name:
            continue
        idx = 0
        for slot in day.get("slots", []):
            span = slot.get("colspan") or 1
            if slot.get("course"):
                time = (data["times"][idx]
                        if idx < len(data["times"]) else "")
                if span > 1 and idx + span - 1 < len(data["times"]):
                    a = time.rstrip("-")
                    b = data["times"][idx + span - 1].lstrip("-")
                    if a and b:
                        time = f"{a}–{b}"
                classes.append({
                    "course": slot["course"],
                    "teacher": slot.get("teacher", ""),
                    "roll": slot.get("roll", ""),
                    "time": time,
                    "lab": bool(slot.get("isLab")),
                })
            idx += span
    return {"week": week, "day": today_name,
            "date": _date.today().strftime("%a, %d %b"),
            "classes": classes}


def create_app(url_prefix: str = "") -> Flask:
    """Factory function to create the Flask web admin app.

    Args:
        url_prefix: Set to "/panel" when running behind a reverse proxy
                    so Flask generates correct static/template URLs.
    """
    app = Flask(
        __name__,
        template_folder=str(BASE_DIR / "templates"),
        static_folder=str(BASE_DIR / "static"),
    )
    if url_prefix:
        app.wsgi_app = _PrefixMiddleware(app.wsgi_app, url_prefix)
        # Rewrite absolute href/action paths so they include the prefix.
        # <base> doesn't fix absolute paths like href="/" — only relative ones.
        import re as _re
        _abs_attr = _re.compile(rf'((?:href|action|src)\s*=\s*")(/(?!/|{url_prefix.lstrip("/")}/))')

        @app.after_request
        def _rewrite_paths(response):
            if response.content_type and "text/html" in response.content_type:
                data = response.get_data(as_text=True)
                data = _abs_attr.sub(rf'\1{url_prefix}\2', data)
                response.set_data(data)
            return response
    app.secret_key = os.environ.get("SECRET_KEY", "ruet-cse-change-this-secret")

    @app.template_filter("nice_date")
    def _nice_date(value):
        try:
            d = datetime.strptime(str(value).strip(), "%Y-%m-%d").date()
        except (ValueError, AttributeError):
            return value or ""
        delta = (d - date.today()).days
        rel = ("today" if delta == 0 else "tomorrow" if delta == 1
               else f"in {delta} days" if delta > 1
               else f"{-delta} days ago")
        return f"{d.strftime('%a, %d %b')} · {rel}"

    @app.context_processor
    def _inject():
        path = request.path
        page = ("home" if path in ("/", "/panel", "/panel/")
                else "routine" if "/routine" in path
                else "cover" if "/cover" in path
                else "schedule" if "/schedule" in path
                else "teachers" if "/teachers" in path
                else "experiments" if "/experiments" in path
                else "login" if path.endswith("/admin/login")
                else "admin" if "/admin" in path else "")
        return {"is_admin": _is_admin_logged_in(app), "page": page}

    def require_admin():
        """None if logged in, else a response. Settings edits are admin-only;
        viewing subjects/teachers/experiments stays public."""
        if _is_admin_logged_in(app):
            return None
        if request.path.endswith("/save") or request.is_json:
            return jsonify({"error": "Admin login required"}), 401
        return redirect(url_for("admin_login"))

    def _settings_changed():
        clear_home_stats_cache()
        try:
            from web.cover import clear_cover_cache
            clear_cover_cache()
        except Exception:
            pass


    # ────────────────────────────────────────────────────────────────────────
    # Homepage
    # ────────────────────────────────────────────────────────────────────────

    @app.route("/")
    def home():
        now = datetime.now(timezone.utc)
        if _home_stats_cache["data"] is not None and _home_stats_cache["expires_at"] > now:
            cached = _home_stats_cache["data"]
            return render_template("index.html",
                schedule_count=cached["schedule_count"],
                teachers_count=cached["teachers_count"],
                experiments_count=cached["experiments_count"],
                today=_today_context(),
            )

        def get_count(coll_name_or_type, is_phantom=False):
            coll = phantom_db[coll_name_or_type] if is_phantom else get_collection(coll_name_or_type)
            try:
                return coll.estimated_document_count()
            except Exception:
                try:
                    return coll.count_documents({})
                except Exception:
                    return 0  # DB down: home page still renders

        jobs = [(t, False) for t in SCHEDULE_TYPES] + [("subject_teachers", True), ("subject_experiments", True)]
        with ThreadPoolExecutor(max_workers=6) as executor:
            results = list(executor.map(lambda args: get_count(*args), jobs))

        schedule_count = sum(results[:4])
        teachers_count = results[4]
        experiments_count = results[5]

        cached_data = {
            "schedule_count": schedule_count,
            "teachers_count": teachers_count,
            "experiments_count": experiments_count
        }
        _home_stats_cache["data"] = cached_data
        _home_stats_cache["expires_at"] = now + timedelta(seconds=60)

        return render_template("index.html",
            schedule_count=schedule_count,
            teachers_count=teachers_count,
            experiments_count=experiments_count,
            today=_today_context(),
        )

    # ────────────────────────────────────────────────────────────────────────
    # Routine — display & data API
    # ────────────────────────────────────────────────────────────────────────

    @app.route("/routine/<week>")
    def routine_display(week):
        if week not in ("odd", "even"):
            return "Not found", 404
        data = _load_routine(week)
        return render_template("routine_display.html", week=week, data=data)

    @app.route("/api/routine-image")
    @app.route("/api/routine-image/<week>.png")
    @app.route("/api/routine-image/<week>.pdf")
    def api_routine_image(week=None):
        """Public API: hit it, get the routine image.

        /api/routine-image              current week's PNG
        /api/routine-image?week=odd     odd week (even works too)
        /api/routine-image/odd.png      same, explicit
        /api/routine-image/odd.pdf      PDF instead
        Regenerated only when the routine changed; ETag = content hash,
        so If-None-Match gets a 304.
        """
        week = week or request.args.get("week") or _current_week()
        return routine_image(week)

    @app.route("/routine/<week>.png")
    @app.route("/routine/<week>.pdf")
    def routine_image(week):
        """Routine image drawn in code, regenerated ONLY when the
        routine content changed; otherwise the cached file is served."""
        if week not in ("odd", "even"):
            return "Not found", 404
        from coverpage.routine_cache import ensure_routine_image
        from coverpage.routine_data import routine_hash
        data = _load_routine(week)
        ext = ("pdf" if request.path.endswith(".pdf")
               or request.args.get("format") == "pdf" else "png")
        cache = Path(".data/routine_cache") / f"routine_{week}_week.{ext}"
        path, _ = ensure_routine_image(week, data, cache)
        etag = routine_hash(data)
        if request.headers.get("If-None-Match") == etag:
            return Response(status=304)
        resp = Response(Path(path).read_bytes(),
                        mimetype="application/pdf" if ext == "pdf"
                        else "image/png")
        resp.headers["ETag"] = etag
        resp.headers["Cache-Control"] = "public, max-age=300"
        return resp

    @app.route("/routine/data/<week>.json")
    def routine_data(week):
        if week not in ("odd", "even"):
            return jsonify({"error": "Not found"}), 404
        return jsonify(_load_routine(week))

    @app.route("/routine/editor")
    def routine_editor():
        # Public by owner's order: anyone may open and edit the routine.
        return render_template("routine_editor.html", url_prefix=url_prefix or "")

    @app.route("/routine/save", methods=["POST"])
    def routine_save():
        # Public by owner's order (see routine_editor).
        payload = request.get_json(silent=True) or {}
        week = payload.get("week")
        data = payload.get("data")

        if week not in ("odd", "even") or not data:
            return jsonify({"error": "Invalid payload"}), 400

        from coverpage.routine_data import normalize_routine, routine_hash
        try:
            data = normalize_routine(data)
        except ValueError as e:
            return jsonify({"error": str(e)}), 400
        try:
            changed = routine_hash(_load_routine(week)) != routine_hash(data)
            if changed:
                _routine_path(week).write_text(
                    json.dumps(data, indent=2, ensure_ascii=False),
                    encoding="utf-8")
                phantom_db["routine"].update_one(
                    {"_id": f"{week}_week"},
                    {"$set": {**data, "week": week,
                              "updated_at": datetime.now(timezone.utc)}},
                    upsert=True,
                )
            return jsonify({"ok": True, "changed": changed, "data": data})
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    # ────────────────────────────────────────────────────────────────────────
    # Public read-only schedule feed (no auth; consumed by external apps)
    # ────────────────────────────────────────────────────────────────────────

    _public_schedule_cache: dict = {"data": None, "expires_at": None}

    @app.route("/api/public/schedule")
    def public_schedule():
        now = datetime.now(timezone.utc)
        docs = _public_schedule_cache["data"]
        if docs is None or _public_schedule_cache["expires_at"] <= now:
            docs = []
            for col_name in schedule_db.list_collection_names():
                if col_name.startswith("system."):
                    continue
                if col_name == "ct":
                    display_type = "CT"
                elif col_name == "assignment":
                    display_type = "Assignment"
                elif col_name == "semester_final":
                    display_type = "Semester Final"
                elif col_name == "backlog":
                    display_type = "Backlog"
                else:
                    display_type = col_name.replace("_", " ").title()
                for doc in schedule_db[col_name].find():
                    docs.append({
                        "type": display_type,
                        "subject": doc.get("subject") or "",
                        "date": (doc.get("date") or "").strip(),
                        "time": (doc.get("time") or "").strip(),
                        "teacher": doc.get("teacher") or "",
                        "topic": doc.get("topic") or "",
                        "syllabus": doc.get("syllabus") or "",
                    })
            docs.sort(key=lambda s: (s["date"] or "9999-12-31", s["time"]))
            _public_schedule_cache["data"] = docs
            _public_schedule_cache["expires_at"] = now + timedelta(seconds=300)

        resp = jsonify(docs)
        resp.headers["Access-Control-Allow-Origin"] = "*"
        resp.headers["Cache-Control"] = "public, max-age=300"
        return resp

    # ────────────────────────────────────────────────────────────────────────
    # Schedule CRUD
    # ────────────────────────────────────────────────────────────────────────

    @app.route("/schedule")
    def schedule_index():
        schedules = []
        for stype in SCHEDULE_TYPES:
            coll = get_collection(stype)
            for d in coll.find().sort("date", -1):
                d["_id"] = str(d["_id"])
                d["type"] = stype
                schedules.append(d)
        return render_template("schedule_index.html", types=SCHEDULE_TYPES, schedules=schedules)

    @app.route("/schedule/add", methods=["POST"])
    def schedule_add():
        denied = require_admin()
        if denied: return denied
        stype = request.form.get("type", "").strip()
        if stype not in SCHEDULE_TYPES:
            return "Invalid type", 400
        subject = request.form.get("subject", "").strip()
        teacher = request.form.get("teacher", "").strip()
        date_str = request.form.get("date", "").strip()
        time_str = request.form.get("time", "").strip()
        topic = request.form.get("topic", "").strip()
        syllabus = request.form.get("syllabus", "").strip()
        if not subject:
            return "Subject required", 400
        doc = {"subject": subject, "teacher": teacher, "date": date_str,
               "time": time_str, "topic": topic, "syllabus": syllabus}
        get_collection(stype).insert_one(doc)
        clear_home_stats_cache()
        return redirect(url_for("schedule_index"))

    def _resolve_stype(slug: str) -> str | None:
        for t in SCHEDULE_TYPES:
            if t.lower().replace(" ", "_") == slug:
                return t
        return None

    @app.route("/schedule/edit/<stype>/<oid>", methods=["GET", "POST"])
    def schedule_edit(stype, oid):
        stype = _resolve_stype(stype) or stype
        if stype not in SCHEDULE_TYPES:
            return "Invalid type", 400
        try:
            oid_obj = ObjectId(oid)
        except bson.errors.InvalidId:
            return "Invalid ID", 404
        coll = get_collection(stype)
        doc = coll.find_one({"_id": oid_obj})
        if not doc:
            return "Not found", 404
        if request.method == "POST":
            denied = require_admin()
            if denied: return denied
            update = {
                "subject": request.form.get("subject", "").strip(),
                "teacher": request.form.get("teacher", "").strip(),
                "date": request.form.get("date", "").strip(),
                "time": request.form.get("time", "").strip(),
                "topic": request.form.get("topic", "").strip(),
                "syllabus": request.form.get("syllabus", "").strip(),
            }
            coll.update_one({"_id": oid_obj}, {"$set": update})
            clear_home_stats_cache()
            return redirect(url_for("schedule_index"))
        doc["_id"] = str(doc["_id"])
        doc["type"] = stype
        if isinstance(doc.get("date"), (date, datetime)):
            doc["date"] = doc["date"].strftime("%Y-%m-%d")
        return render_template("schedule_edit.html", schedule=doc)

    @app.route("/schedule/delete/<stype>/<oid>", methods=["POST"])
    def schedule_delete(stype, oid):
        denied = require_admin()
        if denied: return denied
        stype = _resolve_stype(stype) or stype
        if stype not in SCHEDULE_TYPES:
            return "Invalid type", 400
        try:
            get_collection(stype).delete_one({"_id": ObjectId(oid)})
            clear_home_stats_cache()
        except bson.errors.InvalidId:
            return "Invalid ID", 404
        return redirect(url_for("schedule_index"))

    # ────────────────────────────────────────────────────────────────────────
    # Experiments CRUD
    # ────────────────────────────────────────────────────────────────────────

    @app.route("/experiments")
    def experiments():
        docs = list(phantom_db["subject_experiments"].find())
        for d in docs:
            d["_id"] = str(d["_id"])
        return render_template("experiments.html", subjects=docs, is_admin=_is_admin_logged_in(app))

    @app.route("/experiments/add", methods=["POST"])
    def add_experiment_subject():
        denied = require_admin()
        if denied: return denied
        subject = request.form.get("subject", "").strip()
        if not subject:
            return "Subject name is required", 400
        norm = normalize(subject)
        if not phantom_db["subject_experiments"].find_one({"normalized": norm}):
            phantom_db["subject_experiments"].insert_one({
                "subject": subject, "normalized": norm,
                "type": request.form.get("type", "sessional"),
                "experiments": {}
            })
            _settings_changed()
        return redirect(url_for("experiments"))

    @app.route("/experiments/edit/<oid>", methods=["GET", "POST"])
    def edit_experiment_subject(oid):
        denied = require_admin()
        if denied: return denied
        try:
            oid_obj = ObjectId(oid)
        except bson.errors.InvalidId:
            return "Invalid ID", 404
        doc = phantom_db["subject_experiments"].find_one({"_id": oid_obj})
        if not doc:
            return "Not found", 404
        if request.method == "POST":
            action = request.form.get("action")
            if action == "add_exp":
                exp_no = request.form.get("exp_no", "").strip()
                exp_title = request.form.get("exp_title", "").strip()
                if exp_no and exp_title:
                    experiments_data = doc.get("experiments", {})
                    experiments_data[exp_no] = {
                        "title": exp_title,
                        "type": request.form.get("exp_type", "Lab Report"),
                    }
                    phantom_db["subject_experiments"].update_one({"_id": oid_obj},
                        {"$set": {"experiments": experiments_data}})
            elif action == "delete_exp":
                exp_no = request.form.get("exp_no", "").strip()
                if exp_no:
                    experiments_data = doc.get("experiments", {})
                    if exp_no in experiments_data:
                        del experiments_data[exp_no]
                        phantom_db["subject_experiments"].update_one({"_id": oid_obj},
                            {"$set": {"experiments": experiments_data}})
            return redirect(url_for("edit_experiment_subject", oid=oid))
        doc["_id"] = str(doc["_id"])
        experiments_sorted = dict(sorted(
            ((no, detail if isinstance(detail, dict)
              else {"title": str(detail), "type": "Lab Report"})
             for no, detail in doc.get("experiments", {}).items()),
            key=lambda x: int(x[0]) if x[0].isdigit() else 9999
        ))
        return render_template("edit_experiment.html", subject=doc, experiments=experiments_sorted)

    @app.route("/experiments/delete/<oid>", methods=["POST"])
    def delete_experiment_subject(oid):
        denied = require_admin()
        if denied: return denied
        try:
            phantom_db["subject_experiments"].delete_one({"_id": ObjectId(oid)})
            clear_home_stats_cache()
        except bson.errors.InvalidId:
            return "Invalid ID", 404
        return redirect(url_for("experiments"))

    # ────────────────────────────────────────────────────────────────────────
    # Subject Teachers CRUD
    # ────────────────────────────────────────────────────────────────────────

    @app.route("/teachers")
    def teachers():
        docs = list(phantom_db["subject_teachers"].find())
        for d in docs:
            d["_id"] = str(d["_id"])
        return render_template("teachers.html", subjects=docs, is_admin=_is_admin_logged_in(app))

    @app.route("/teachers/sync-current", methods=["POST"])
    def sync_current_teachers():
        """Admin: replace the active subject list with the current
        semester (coverpage/current_subjects.json); old subjects are
        marked inactive, not deleted."""
        denied = require_admin()
        if denied: return denied
        from coverpage.sync_subjects import sync_current_subjects
        result = sync_current_subjects(phantom_db, force=True)
        _settings_changed()
        return redirect(url_for("teachers"))

    @app.route("/teachers/add", methods=["POST"])
    def add_teacher_subject():
        denied = require_admin()
        if denied: return denied
        subject = request.form.get("subject", "").strip()
        title   = request.form.get("title", "").strip()
        stype   = request.form.get("type", "sessional").strip()
        if not subject:
            return "Subject name is required", 400
        norm = normalize(subject)
        if not phantom_db["subject_teachers"].find_one({"normalized": norm}):
            phantom_db["subject_teachers"].insert_one({
                "subject": subject, "normalized": norm, "title": title,
                "type": stype, "1": {}, "2": {}
            })
            _settings_changed()
        return redirect(url_for("teachers"))

    @app.route("/teachers/edit/<oid>", methods=["GET", "POST"])
    def edit_teacher_subject(oid):
        denied = require_admin()
        if denied: return denied
        try:
            oid_obj = ObjectId(oid)
        except bson.errors.InvalidId:
            return "Invalid ID", 404
        doc = phantom_db["subject_teachers"].find_one({"_id": oid_obj})
        if not doc:
            return "Not found", 404
        if request.method == "POST":
            action = request.form.get("action")
            if action == "update_meta":
                new_code = request.form.get("subject", "").strip() or doc.get("subject", "")
                clash = phantom_db["subject_teachers"].find_one(
                    {"normalized": normalize(new_code), "_id": {"$ne": oid_obj}})
                if clash:
                    return f"Subject {new_code} already exists", 400
                phantom_db["subject_teachers"].update_one({"_id": oid_obj}, {"$set": {
                    "subject": new_code,
                    "normalized": normalize(new_code),
                    "title": request.form.get("title", "").strip(),
                    "type":  request.form.get("type", "sessional"),
                    "active": request.form.get("active") == "on",
                }})
                _settings_changed()
            elif action == "update_teacher":
                key = request.form.get("key", "1")
                if key in ("1", "2"):
                    phantom_db["subject_teachers"].update_one({"_id": oid_obj}, {"$set": {key: {
                        "name":        request.form.get("name", "").strip(),
                        "designation": request.form.get("designation", "").strip(),
                        "department":  request.form.get("department", "").strip(),
                        "dept_short":  request.form.get("dept_short", "").strip(),
                    }}})
                _settings_changed()
            return redirect(url_for("edit_teacher_subject", oid=oid))
        doc["_id"] = str(doc["_id"])
        return render_template("edit_teacher.html", subject=doc)

    @app.route("/teachers/delete/<oid>", methods=["POST"])
    def delete_teacher_subject(oid):
        denied = require_admin()
        if denied: return denied
        try:
            phantom_db["subject_teachers"].delete_one({"_id": ObjectId(oid)})
            clear_home_stats_cache()
        except bson.errors.InvalidId:
            return "Invalid ID", 404
        return redirect(url_for("teachers"))

    # ────────────────────────────────────────────────────────────────────────
    # Admin Panel — user management
    # ────────────────────────────────────────────────────────────────────────

    def load_users():
        """Load all active users from the unified phantom_bot_db.users collection."""
        try:
            def fetch_admins():
                return list(phantom_db["admin"].find())
            def fetch_users():
                return list(phantom_db["users"].find({}))

            with ThreadPoolExecutor(max_workers=2) as executor:
                fut_admins = executor.submit(fetch_admins)
                fut_users = executor.submit(fetch_users)
                admins_docs = fut_admins.result()
                users_docs = fut_users.result()

            admin_rolls = {
                str(doc["roll"])
                for doc in admins_docs
                if doc.get("roll") is not None
            }

            users = []
            for user_data in users_docs:
                roll = user_data.get("roll")
                if roll is None:
                    continue
                roll = str(roll)
                if not user_data.get("user_id"):
                    continue
                users.append({
                    "roll": roll,
                    "name": user_data.get("name", "Unknown"),
                    "is_admin": roll in admin_rolls,
                    "user_id": str(user_data.get("user_id", "")),
                    "section": user_data.get("section", ""),
                })

            users.sort(key=lambda u: u["roll"])
            return users
        except Exception as e:
            print(f"[load_users] Error: {e}")
            return []

    @app.route("/admin/login", methods=["GET", "POST"])
    def admin_login():
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "").strip()
            if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
                token = _get_serializer(app).dumps(username)
                resp = redirect(url_for("admin_panel"))
                resp.set_cookie(AUTH_COOKIE, token, max_age=AUTH_MAX_AGE, path="/", httponly=True, samesite="Lax")
                return resp
            return render_template("admin_login.html", error="Invalid credentials")
        return render_template("admin_login.html")

    @app.route("/admin/logout")
    def admin_logout():
        resp = redirect(url_for("home"))
        resp.delete_cookie(AUTH_COOKIE, path="/")
        return resp

    @app.route("/admin")
    def admin_panel():
        if not _is_admin_logged_in(app):
            return redirect(url_for("admin_login"))
        return render_template("admin_panel.html", url_prefix=url_prefix or "")

    @app.route("/admin/api/users")
    def admin_api_users():
        if not _is_admin_logged_in(app):
            return jsonify({"error": "Unauthorized"}), 401
        users = load_users()
        for u in users:
            u["status"] = "admin" if u.get("is_admin") else "user"
            u.setdefault("section", "")
            u.setdefault("user_id", "")
        return jsonify(users)

    @app.route("/admin/promote", methods=["POST"])
    def admin_promote():
        if not _is_admin_logged_in(app):
            return jsonify({"error": "Unauthorized"}), 401
        data = request.get_json(silent=True) or {}
        roll = data.get("roll", "").strip()
        user_id = data.get("user_id", "").strip()
        if not roll:
            return jsonify({"error": "Roll required"}), 400
        phantom_db["admin"].update_one(
            {"roll": roll},
            {"$set": {"roll": roll, "user_id": user_id, "promoted_at": datetime.now(timezone.utc)}},
            upsert=True,
        )
        return jsonify({"ok": True, "roll": roll, "status": "admin"})

    @app.route("/admin/demote", methods=["POST"])
    def admin_demote():
        if not _is_admin_logged_in(app):
            return jsonify({"error": "Unauthorized"}), 401
        data = request.get_json(silent=True) or {}
        roll = data.get("roll", "").strip()
        if not roll:
            return jsonify({"error": "Roll required"}), 400
        phantom_db["admin"].delete_one({"roll": roll})
        return jsonify({"ok": True, "roll": roll, "status": "user"})

    # ────────────────────────────────────────────────────────────────────────
    # Cover Page section (/cover) — designs + Phantom subject/teacher data
    # ────────────────────────────────────────────────────────────────────────
    from web.cover import register_cover_routes
    register_cover_routes(app, phantom_db)

    return app
