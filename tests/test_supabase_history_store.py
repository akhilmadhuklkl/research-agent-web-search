import json
from pathlib import Path
from types import SimpleNamespace

import pytest
import requests

from backend.services.supabase_history_store import (
    SupabaseHistoryError,
    SupabaseHistoryStore,
)


def test_supabase_history_store_records_and_reads_user_scoped_rows(monkeypatch, tmp_path: Path) -> None:
    report = tmp_path / "report.md"
    artifact = tmp_path / "artifact.json"
    report.write_text("# Report", encoding="utf-8")
    artifact.write_text(json.dumps({"sources": []}), encoding="utf-8")
    calls = []

    def fake_request(method, *args, **kwargs):
        calls.append((method, kwargs))
        if method == "POST":
            return SimpleNamespace(raise_for_status=lambda: None, json=list)
        return SimpleNamespace(raise_for_status=lambda: None, json=lambda: [{"id": "run-1", "question": "A valid question", "status": "completed", "report_path": "report.md", "artifact_path": "artifact.json", "metrics": {"sources": 1}, "created_at": "2026-01-01T00:00:00Z", "report_markdown": "# Report", "artifact": {"sources": []}}])

    monkeypatch.setattr("backend.services.supabase_history_store.requests.post", lambda *args, **kwargs: fake_request("POST", *args, **kwargs))
    monkeypatch.setattr("backend.services.supabase_history_store.requests.get", lambda *args, **kwargs: fake_request("GET", *args, **kwargs))
    store = SupabaseHistoryStore("https://project.supabase.co", "publishable", "token", "user-1")
    run_id = store.record("A valid question", report, artifact, {"sources": 1})
    assert run_id
    assert store.list_recent(5)[0]["run_id"] == "run-1"
    assert store.get("run-1")["report_markdown"] == "# Report"
    assert calls[0][1]["json"]["user_id"] == "user-1"


def test_supabase_history_store_translates_network_failures(monkeypatch) -> None:
    monkeypatch.setattr("backend.services.supabase_history_store.requests.get", lambda *args, **kwargs: (_ for _ in ()).throw(requests.ConnectionError("offline")))
    store = SupabaseHistoryStore("https://project.supabase.co", "publishable", "token", "user-1")
    with pytest.raises(SupabaseHistoryError, match="temporarily unavailable"):
        store.list_recent()
