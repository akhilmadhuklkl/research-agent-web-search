from src.config import get_settings


def test_cors_origins_are_parsed_from_environment(monkeypatch) -> None:
    monkeypatch.setenv("CORS_ALLOWED_ORIGINS", "https://app.example, http://localhost:5173")
    settings = get_settings()
    assert settings.cors_allowed_origins == ("https://app.example", "http://localhost:5173")
