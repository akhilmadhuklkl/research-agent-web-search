from pathlib import Path

from backend.services.history_store import ResearchHistoryStore


def test_history_store_reopens_report_and_artifact(tmp_path: Path) -> None:
    report = tmp_path / "report.md"
    artifact = tmp_path / "artifact.json"
    report.write_text("# Saved", encoding="utf-8")
    artifact.write_text('{"sources": [], "stages": []}', encoding="utf-8")
    store = ResearchHistoryStore(database_path=tmp_path / "history.db")
    run_id = store.record("Saved question", report, artifact, {"evidence_records": 0})

    saved = store.get(run_id)
    assert saved is not None
    assert saved["report_markdown"] == "# Saved"
    assert saved["artifact"]["stages"] == []
