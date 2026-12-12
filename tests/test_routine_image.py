import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from coverpage.routine_image import auto_merge, render_routine_image, save_routine_image
from coverpage.routine_data import normalize_routine, routine_hash
from coverpage.routine_cache import ensure_routine_image

DATA = json.loads((Path(__file__).parents[1] / "web" / "routine_even_week.json").read_text())

def test_render_size_and_pdf(tmp_path):
    img = render_routine_image(normalize_routine(DATA), week="even")
    assert img.size == (1920, 912)
    out = save_routine_image(DATA, tmp_path / "routine.pdf", week="even")
    assert Path(out).read_bytes()[:4] == b"%PDF"

def test_auto_merge_combines_rolls():
    routine = [{"day": "Sat", "slots": [
        {"course": "CSE 2205", "teacher": "SZM", "roll": "1-30"},
        {"course": "CSE 2205", "teacher": "SZM", "roll": "31-60"},
        {"course": None},
    ]}]
    merged = auto_merge(routine)[0]["slots"]
    assert merged[0]["colspan"] == 2 and merged[0]["roll"] == "1-30, 31-60"

def test_normalize_pads_and_cleans():
    out = normalize_routine({
        "periods": ["1st", "2nd"], "times": ["8:00-8:50"],
        "routine": [{"day": "Saturday", "slots": [
            {"course": " CSE 2201 ", "teacher": "", "roll": "  ",
             "isLab": False, "junk": 1}]}]})
    assert out["times"] == ["8:00-8:50", ""]
    assert out["routine"][0]["slots"] == [
        {"course": "CSE 2201"}, {"course": None}]

def test_normalize_rejects_overfull_day():
    try:
        normalize_routine({"periods": ["1st"], "times": [""],
            "routine": [{"day": "Saturday", "slots": [
                {"course": "X", "colspan": 3}]}]})
        assert False, "should have raised"
    except ValueError as e:
        assert "Saturday" in str(e)

def test_image_regenerates_only_on_change(tmp_path):
    out = tmp_path / "routine_odd_week.png"
    path, changed = ensure_routine_image("odd", DATA, out)
    assert changed and Path(path).exists()
    mtime = Path(path).stat().st_mtime_ns
    _, changed = ensure_routine_image("odd", DATA, out)
    assert not changed
    assert Path(path).stat().st_mtime_ns == mtime
    tweaked = json.loads(json.dumps(DATA))
    tweaked["routine"][0]["slots"][4]["course"] = "CSE 9999"
    _, changed = ensure_routine_image("odd", tweaked, out)
    assert changed

def test_hash_ignores_junk_fields():
    a = routine_hash(DATA)
    junk = json.loads(json.dumps(DATA))
    junk["routine"][0]["slots"][0]["whatever"] = "x"
    assert routine_hash(junk) == a
