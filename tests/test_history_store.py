from pathlib import Path

from backend.services.history_store import ResearchHistoryStore


def test_history_store_records_and_lists_recent_runs(tmp_path: Path) -> None:
    store = ResearchHistoryStore(database_path=tmp_path / "history.db")
    run_id = store.record("A question", tmp_path / "report.md", tmp_path / "artifact.json", {"sources": 4})

    runs = store.list_recent()
    assert runs[0]["run_id"] == run_id
    assert runs[0]["question"] == "A question"
    assert runs[0]["metrics"] == {"sources": 4}
