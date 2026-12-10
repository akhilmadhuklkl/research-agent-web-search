from pathlib import Path
from types import SimpleNamespace

from fastapi.testclient import TestClient

from backend import main


def test_http_health_and_diagnostics() -> None:
    client = TestClient(main.app)

    health = client.get("/health")
    diagnostics = client.get("/api/diagnostics")

    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert health.headers["X-Request-ID"]
    assert health.headers["X-Content-Type-Options"] == "nosniff"
    assert health.headers["X-Frame-Options"] == "DENY"
    assert health.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"
    assert diagnostics.status_code == 200
    assert set(diagnostics.json()) == {"version", "backend", "providers", "configuration", "storage", "authentication", "supabase_history"}


def test_http_request_id_can_be_provided_by_client() -> None:
    response = TestClient(main.app).get("/health", headers={"X-Request-ID": "trace-123"})
    assert response.headers["X-Request-ID"] == "trace-123"


def test_readiness_reports_missing_local_configuration(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(main, "get_settings", lambda: SimpleNamespace(reports_path=tmp_path, openai_api_key=None, tavily_api_key=None, supabase_auth_enabled=False))
    response = TestClient(main.app).get("/ready")
    assert response.status_code == 503
    assert response.json()["detail"]["status"] == "not_ready"


def test_openapi_documents_core_routes() -> None:
    schema = TestClient(main.app).get("/openapi.json").json()

    assert "evidence-first research pipeline" in schema["info"]["description"]
    assert "/api/research/async" in schema["paths"]
    assert "/api/research/async/{run_id}/events" in schema["paths"]
    assert "/api/evaluation/summary" in schema["paths"]


def test_http_validation_rejects_short_question() -> None:
    response = TestClient(main.app).post("/api/research/async", json={"question": "too short"})

    assert response.status_code == 422
    assert "question" in response.text


def test_http_async_contract_and_sse(monkeypatch) -> None:
    state = {"run_id": "http-run", "status": "completed", "question": "A valid research question", "stages": ["report"]}
    state["result"] = SimpleNamespace(history_id="history-1", report_path=Path("report.md"), artifact_path=Path("audit.json"), metrics={"sources": 1})

    class FakeAsyncRuns:
        def submit(self, question: str, excluded: set[str], preferred: set[str]) -> str:
            return "http-run"

        def get(self, run_id: str) -> dict:
            return dict(state) if run_id == "http-run" else None

        def cancel(self, run_id: str) -> bool:
            return run_id == "http-run"

    monkeypatch.setattr(main, "_async_runs", FakeAsyncRuns())
    client = TestClient(main.app)

    queued = client.post("/api/research/async", json={"question": "A valid research question"})
    status = client.get("/api/research/async/http-run")
    events = client.get("/api/research/async/http-run/events")
    cancelled = client.delete("/api/research/async/http-run")
    missing = client.get("/api/research/async/missing")

    assert queued.json() == {"run_id": "http-run", "status": "queued"}
    assert status.json()["status"] == "completed"
    assert "data:" in events.text
    assert events.headers["content-type"].startswith("text/event-stream")
    assert cancelled.json() == {"run_id": "http-run", "status": "cancelled"}
    assert missing.status_code == 404
