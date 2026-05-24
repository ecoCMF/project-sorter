from pathlib import Path
from project_sorter.parser import parse_input


def test_parse_sample_json():
    path = Path("samples/sample_takeout.json")
    records = parse_input(path)
    assert len(records) == 2
    assert records[0].title == "Marketing site refresh"
    assert "landing page" in records[0].transcript.lower()
