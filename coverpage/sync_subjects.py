"""Sync Phantom's subject/teacher data to the current semester.

Source of truth for the current list: coverpage/current_subjects.json
(CSE 2-2, Section C). Syncing upserts those subjects as active and
marks every other subject inactive — old-semester data is kept in
Settings (and can be re-activated there), it just stops showing on
cover pages and in the bot. Experiment titles are never overwritten;
missing experiment subjects are created empty for Settings to fill.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

CURRENT_PATH = Path(__file__).parent / "current_subjects.json"


def _normalize(key: str) -> str:
    return re.sub(r"[\s\-]+", "", str(key)).upper()


def load_current() -> dict:
    return json.loads(CURRENT_PATH.read_text(encoding="utf-8"))


def sync_current_subjects(phantom_db, force: bool = False) -> dict:
    current = load_current()
    version = current["version"]
    meta = phantom_db["meta"]
    if not force:
        doc = meta.find_one({"_id": "subject_sync"})
        if doc and doc.get("version") == version:
            return {"synced": False, "version": version,
                    "reason": "already synced"}

    teachers_col = phantom_db["subject_teachers"]
    experiments_col = phantom_db["subject_experiments"]
    current_norms = []
    for s in current["subjects"]:
        norm = _normalize(s["subject"])
        current_norms.append(norm)
        t = s["teachers"]
        teachers_col.update_one(
            {"normalized": norm},
            {"$set": {
                "subject": s["subject"], "normalized": norm,
                "title": s["title"], "type": s["type"], "active": True,
                "1": t[0] if t else {},
                "2": t[1] if len(t) > 1 else (t[0] if t else {}),
            }},
            upsert=True,
        )
        experiments_col.update_one(
            {"normalized": norm},
            {"$set": {"subject": s["subject"], "normalized": norm,
                      "type": s["type"], "active": True},
             "$setOnInsert": {"experiments": {}}},
            upsert=True,
        )
    # Old-semester subjects: keep the data, take them off cover pages.
    teachers_col.update_many(
        {"normalized": {"$nin": current_norms}}, {"$set": {"active": False}})
    experiments_col.update_many(
        {"normalized": {"$nin": current_norms}}, {"$set": {"active": False}})
    meta.update_one({"_id": "subject_sync"},
                    {"$set": {"version": version}}, upsert=True)
    return {"synced": True, "version": version,
            "subjects": len(current_norms)}
