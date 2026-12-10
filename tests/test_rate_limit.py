from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from backend import main
from backend.rate_limit import InMemoryRateLimiter, research_rate_limiter


def test_in_memory_limiter_rejects_after_limit() -> None:
    limiter = InMemoryRateLimiter()
    limiter.check("client", 1, 60)
    with pytest.raises(HTTPException) as error:
        limiter.check("client", 1, 60)
    assert error.value.status_code == 429


def test_research_route_returns_429_when_configured(monkeypatch) -> None:
    settings = SimpleNamespace(rate_limit_max_requests=1, rate_limit_window_seconds=60)
    monkeypatch.setattr("backend.rate_limit.get_settings", lambda: settings)
    research_rate_limiter.events.clear()
    client = TestClient(main.app)
    first = client.post("/api/research/async", json={"question": "How does rate limiting work?"})
    second = client.post("/api/research/async", json={"question": "How does rate limiting work?"})
    assert first.status_code == 200
    assert second.status_code == 429
