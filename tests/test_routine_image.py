import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from coverpage.routine_image import auto_merge, render_routine_image, save_routine_image

DATA = json.loads((Path(__file__).parents[1] / "web" / "routine_even_week.json").read_text())

def test_render_size_and_pdf(tmp_path):
    img = render_routine_image(DATA)
    assert img.size == (1920, 1080)
    out = save_routine_image(DATA, tmp_path / "routine.pdf")
    assert Path(out).read_bytes()[:4] == b"%PDF"

def test_auto_merge_combines_rolls():
    routine = [{"day": "Sat", "slots": [
        {"course": "CSE 2205", "teacher": "SZM", "roll": "1-30"},
        {"course": "CSE 2205", "teacher": "SZM", "roll": "31-60"},
        {"course": None},
    ]}]
    merged = auto_merge(routine)[0]["slots"]
    assert merged[0]["colspan"] == 2 and merged[0]["roll"] == "1-30, 31-60"
