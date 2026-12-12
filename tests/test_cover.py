"""Cover page section tests — fake Mongo, no network, no credentials."""
import copy

import pytest
from flask import Flask

from coverpage.sync_subjects import sync_current_subjects
from web.cover import clear_cover_cache, cover_data, register_cover_routes


class FakeColl:
    def __init__(self, docs=None):
        self.docs = docs or []

    def _match(self, doc, query):
        for key, val in (query or {}).items():
            if isinstance(val, dict) and "$nin" in val:
                if doc.get(key) in val["$nin"]:
                    return False
            elif doc.get(key) != val:
                return False
        return True

    def find(self, query=None):
        return [copy.deepcopy(d) for d in self.docs if self._match(d, query)]

    def find_one(self, query=None):
        found = self.find(query)
        return found[0] if found else None

    def update_one(self, query, update, upsert=False):
        for doc in self.docs:
            if self._match(doc, query):
                doc.update(update.get("$set", {}))
                return
        if upsert:
            doc = dict(query)
            doc.update(update.get("$setOnInsert", {}))
            doc.update(update.get("$set", {}))
            self.docs.append(doc)

    def update_many(self, query, update):
        for doc in self.docs:
            if self._match(doc, query):
                doc.update(update.get("$set", {}))


class FakeDB:
    def __init__(self, teachers=None, experiments=None):
        self.cols = {
            "subject_teachers": FakeColl(teachers),
            "subject_experiments": FakeColl(experiments),
            "meta": FakeColl(),
        }

    def __getitem__(self, name):
        return self.cols[name]


OLD = [{"subject": "CSE 2101", "normalized": "CSE2101", "title": "Discrete",
        "type": "theory", "1": {"name": "Old Teacher"}, "2": {}}]


def test_stale_db_falls_back_to_current_subjects():
    clear_cover_cache()
    data = cover_data(FakeDB(teachers=copy.deepcopy(OLD)))
    codes = [s["code"] for s in data["subjects"]]
    assert data["source"] == "fallback"
    assert "CSE 2206" in codes and "CSE 2101" not in codes


def test_sync_upserts_current_and_deactivates_old():
    db = FakeDB(
        teachers=copy.deepcopy(OLD),
        experiments=[{"subject": "CSE 2206", "normalized": "CSE2206",
                      "experiments": {"1": "Keep me"}}],
    )
    result = sync_current_subjects(db, force=True)
    assert result["synced"] and result["subjects"] == 9
    teachers = {d["subject"]: d for d in db["subject_teachers"].docs}
    assert teachers["CSE 2206"]["active"] is True
    assert teachers["CSE 2206"]["1"]["name"] == "Sadia Zaman Mishu"
    assert teachers["CSE 2101"]["active"] is False  # kept, not deleted
    exps = {d["subject"]: d for d in db["subject_experiments"].docs}
    assert exps["CSE 2206"]["experiments"] == {"1": "Keep me"}  # not overwritten
    # second run without force is a no-op (admin edits survive restarts)
    assert sync_current_subjects(db)["synced"] is False


@pytest.fixture()
def client():
    clear_cover_cache()
    db = FakeDB(
        teachers=[{
            "subject": "CSE 2206", "normalized": "CSE2206",
            "title": "Microprocessors Sessional", "type": "sessional",
            "active": True,
            "1": {"name": "Sadia Zaman Mishu",
                  "designation": "Assistant Professor",
                  "department": "Computer Science & Engineering"},
            "2": {"name": "Md. Sozib Hossain",
                  "designation": "Assistant Professor", "department": "CSE"},
        }],
        experiments=[{"subject": "CSE 2206", "normalized": "CSE2206",
                      "experiments": {"1": {"title": "8086 addressing"}}}],
    )
    app = Flask(__name__, template_folder="../web/templates",
                static_folder="../web/static")
    register_cover_routes(app, db)
    return app.test_client()


def test_cover_page_and_data(client):
    assert client.get("/cover").status_code == 200
    data = client.get("/cover/api/data").get_json()
    assert data["source"] == "phantom"
    subject = data["subjects"][0]
    assert subject["teachers"][1]["deptLong"] == \
        "Computer Science & Engineering"
    assert subject["experiments"] == [{"no": "1", "title": "8086 addressing"}]
    designs = client.get("/cover/api/designs").get_json()["designs"]
    assert len(designs) == 54


def test_preview_and_downloads(client):
    fields = {
        "eyebrow": "LAB REPORT — EXPERIMENT NO. 1",
        "title_lines": ["8086 addressing modes"],
        "course_code": "CSE 2206", "course_name": "Microprocessors Sessional",
        "submitted_by": "Test Student",
        "submitted_by_details": ["Roll: 2403123", "Section: C"],
        "submitted_to": "Sadia Zaman Mishu",
        "submitted_to_details": ["Assistant Professor"],
    }
    payload = {"designId": "v50", "coverType": "lab", "number": "1",
               "fields": fields}
    assert client.post("/cover/api/preview", json=payload).status_code == 200
    pdf = client.post("/cover/api/download/pdf", json=payload)
    assert pdf.status_code == 200 and pdf.data[:4] == b"%PDF"
    assert "2403123" in pdf.headers["Content-Disposition"]
    assert client.post("/cover/api/download/png",
                       json=payload).status_code == 200
    bad = client.post("/cover/api/preview",
                      json={"designId": "nope", "fields": {}})
    assert bad.status_code == 404
