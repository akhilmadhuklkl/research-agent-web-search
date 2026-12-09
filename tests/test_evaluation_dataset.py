import json
from pathlib import Path


def test_evaluation_dataset_has_unique_usable_questions() -> None:
    path = Path(__file__).parents[1] / "evaluation" / "questions.json"
    records = json.loads(path.read_text(encoding="utf-8"))
    assert len(records) >= 8
    assert len({record["id"] for record in records}) == len(records)
    assert all(len(record["question"]) >= 12 for record in records)
    assert all(record["category"] and record["expected_focus"] for record in records)
