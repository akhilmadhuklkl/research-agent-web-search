from types import SimpleNamespace

from fastapi.testclient import TestClient

from backend import main


def test_protected_history_rejects_missing_credentials(monkeypatch) -> None:
    settings = SimpleNamespace(supabase_auth_enabled=True, supabase_url="https://example.supabase.co", supabase_publishable_key="publishable")
    monkeypatch.setattr("backend.auth.get_settings", lambda: settings)
    response = TestClient(main.app).get("/api/history")
    assert response.status_code == 401


def test_protected_history_accepts_verified_user(monkeypatch) -> None:
    settings = SimpleNamespace(supabase_auth_enabled=True, supabase_url="https://example.supabase.co", supabase_publishable_key="publishable")
    monkeypatch.setattr("backend.auth.get_settings", lambda: settings)
    monkeypatch.setattr("backend.auth.requests.get", lambda *args, **kwargs: SimpleNamespace(ok=True, json=lambda: {"id": "user-1", "email": "user@example.com"}))

    class FakeHistory:
        def list_recent(self, limit: int) -> list[dict]:
            return []

    monkeypatch.setattr(main, "_history_store", FakeHistory())
    response = TestClient(main.app).get("/api/history", headers={"Authorization": "Bearer valid-token"})
    assert response.status_code == 200
    assert response.json() == []


def test_async_run_manager_enforces_owner() -> None:
    from backend.services.async_runs import AsyncRunManager

    manager = AsyncRunManager(lambda: SimpleNamespace(run=lambda *args, **kwargs: None))
    run_id = "run-1"
    manager.runs[run_id] = {"run_id": run_id, "status": "queued", "owner_id": "user-1", "cancel_requested": False}
    assert manager.get(run_id, "user-2") is None
    assert manager.cancel(run_id, "user-2") is False
    assert manager.get(run_id, "user-1")["owner_id"] == "user-1"
    assert manager.cancel(run_id, "user-1") is True
