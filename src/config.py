"""Safe loading and validation of application configuration."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


def _positive_int(name: str, default: int) -> int:
    value = os.getenv(name, str(default)).strip()
    try:
        parsed = int(value)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer") from exc
    if parsed < 1:
        raise ValueError(f"{name} must be greater than zero")
    return parsed


@dataclass(frozen=True)
class Settings:
    """Runtime settings loaded from environment variables."""

    openai_api_key: str | None
    tavily_api_key: str | None
    openai_model: str
    max_search_queries: int
    max_sources: int
    max_page_chars: int
    reports_dir: Path
    llm_base_url: str = "https://generativelanguage.googleapis.com/v1beta/openai/"
    supabase_url: str | None = None
    supabase_publishable_key: str | None = None
    supabase_auth_enabled: bool = False
    rate_limit_max_requests: int = 30
    rate_limit_window_seconds: int = 60
    cors_allowed_origins: tuple[str, ...] = ("http://localhost:5173", "http://localhost:5174")

    @property
    def reports_path(self) -> Path:
        """Return the report directory as an absolute project path."""
        path = Path(self.reports_dir)
        return path if path.is_absolute() else PROJECT_ROOT / path

    def require_openai_key(self) -> str:
        """Return the OpenAI key or explain how to configure it."""
        if not self.openai_api_key:
            raise RuntimeError("GEMINI_API_KEY or OPENAI_API_KEY is not configured in .env")
        return self.openai_api_key

    def require_tavily_key(self) -> str:
        """Return the Tavily key or explain how to configure it."""
        if not self.tavily_api_key:
            raise RuntimeError("TAVILY_API_KEY is not configured in .env")
        return self.tavily_api_key


def get_settings() -> Settings:
    """Build settings without exposing secret values in logs or output."""
    return Settings(
        openai_api_key=os.getenv("GEMINI_API_KEY") or os.getenv("OPENAI_API_KEY") or None,
        tavily_api_key=os.getenv("TAVILY_API_KEY") or None,
        openai_model=os.getenv("GEMINI_MODEL", os.getenv("OPENAI_MODEL", "gemini-2.0-flash")).strip(),
        max_search_queries=_positive_int("MAX_SEARCH_QUERIES", 5),
        max_sources=_positive_int("MAX_SOURCES", 6),
        max_page_chars=_positive_int("MAX_PAGE_CHARS", 200_000),
        reports_dir=Path(os.getenv("REPORTS_DIR", "reports").strip()),
        llm_base_url=os.getenv(
            "LLM_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/"
        ).strip(),
        supabase_url=os.getenv("SUPABASE_URL") or None,
        supabase_publishable_key=os.getenv("SUPABASE_PUBLISHABLE_KEY") or None,
        supabase_auth_enabled=os.getenv("SUPABASE_AUTH_ENABLED", "false").strip().lower() in {"1", "true", "yes"},
        rate_limit_max_requests=_positive_int("RATE_LIMIT_MAX_REQUESTS", 30),
        rate_limit_window_seconds=_positive_int("RATE_LIMIT_WINDOW_SECONDS", 60),
        cors_allowed_origins=tuple(origin.strip() for origin in os.getenv("CORS_ALLOWED_ORIGINS", "http://localhost:5173,http://localhost:5174").split(",") if origin.strip()),
    )
