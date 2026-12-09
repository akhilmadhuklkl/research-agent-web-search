from dataclasses import dataclass

import pytest

from backend.services.page_fetcher import PageFetcher
from src.config import Settings


@dataclass
class FakeResponse:
    text: str
    status_code: int = 200
    headers: dict[str, str] | None = None

    def raise_for_status(self) -> None:
        return None


class FakeSession:
    def __init__(self) -> None:
        self.request = None

    def get(self, url: str, **kwargs):
        self.request = (url, kwargs)
        return FakeResponse("<html>" + "x" * 20 + "</html>", headers={"content-type": "text/html; charset=utf-8"})


def test_fetcher_returns_bounded_html_and_metadata(monkeypatch) -> None:
    monkeypatch.setattr("backend.services.page_fetcher.socket.getaddrinfo", lambda *args: [(None, None, None, None, ("93.184.216.34", 0))])
    session = FakeSession()
    settings = Settings("openai", "tavily", "model", 5, 6, 10, "reports")
    page = PageFetcher(settings=settings, session=session).fetch("https://example.com")

    assert page.url == "https://example.com"
    assert page.content_type == "text/html"
    assert len(page.html) == 10
    assert session.request[1]["headers"]["User-Agent"].startswith("ResearchAgent/")


def test_fetcher_rejects_private_and_credential_urls(monkeypatch) -> None:
    monkeypatch.setattr("backend.services.page_fetcher.socket.getaddrinfo", lambda *args: [(None, None, None, None, ("127.0.0.1", 0))])
    fetcher = PageFetcher(session=FakeSession())
    with pytest.raises(ValueError, match="private"):
        fetcher.fetch("http://localhost:8000/health")
    with pytest.raises(ValueError, match="credentials"):
        fetcher.fetch("https://user:pass@example.com/page")
