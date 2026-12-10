from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from backend.auth import require_user


def test_auth_is_disabled_by_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("backend.auth.get_settings", lambda: SimpleNamespace(supabase_auth_enabled=False))
    assert require_user(None) is None


def test_enabled_auth_requires_a_bearer_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("backend.auth.get_settings", lambda: SimpleNamespace(supabase_auth_enabled=True))
    with pytest.raises(HTTPException) as error:
        require_user(None)
    assert error.value.status_code == 401


def test_enabled_auth_returns_supabase_user(monkeypatch: pytest.MonkeyPatch) -> None:
    settings = SimpleNamespace(
        supabase_auth_enabled=True,
        supabase_url="https://example.supabase.co",
        supabase_publishable_key="publishable",
    )
    monkeypatch.setattr("backend.auth.get_settings", lambda: settings)
    monkeypatch.setattr("backend.auth.requests.get", lambda *args, **kwargs: SimpleNamespace(ok=True, json=lambda: {"id": "user-1", "email": "user@example.com"}))
    user = require_user(HTTPAuthorizationCredentials(scheme="Bearer", credentials="token"))
    assert user is not None
    assert user.id == "user-1"
