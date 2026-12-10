"""Optional Supabase bearer-token authentication for the HTTP API."""

from dataclasses import dataclass

import requests
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.config import get_settings

bearer_scheme = HTTPBearer(auto_error=False)
bearer_credentials = Depends(bearer_scheme)


@dataclass(frozen=True)
class AuthenticatedUser:
    """The minimal identity needed by future user-scoped repositories."""

    id: str
    email: str | None = None


def require_user(
    credentials: HTTPAuthorizationCredentials | None = bearer_credentials,
) -> AuthenticatedUser | None:
    """Validate a Supabase access token when opt-in auth is enabled.

    Local mode deliberately returns ``None`` so the existing development workflow
    remains usable without credentials. When enabled, validation is delegated to
    Supabase Auth's user endpoint instead of trusting claims supplied by a client.
    """
    settings = get_settings()
    if not getattr(settings, "supabase_auth_enabled", False):
        return None
    if not getattr(settings, "supabase_url", None) or not getattr(settings, "supabase_publishable_key", None) or credentials is None:
        raise HTTPException(status_code=401, detail="A valid Supabase bearer token is required")

    try:
        response = requests.get(
            f"{settings.supabase_url.rstrip('/')}/auth/v1/user",
            headers={
                "apikey": settings.supabase_publishable_key,
                "Authorization": f"Bearer {credentials.credentials}",
            },
            timeout=5,
        )
    except requests.RequestException as exc:
        raise HTTPException(status_code=503, detail="Supabase authentication is unavailable") from exc

    if not response.ok:
        raise HTTPException(status_code=401, detail="The Supabase bearer token is invalid or expired")
    payload = response.json()
    user_id = payload.get("id")
    if not isinstance(user_id, str) or not user_id:
        raise HTTPException(status_code=401, detail="Supabase returned an invalid user identity")
    return AuthenticatedUser(id=user_id, email=payload.get("email"))
