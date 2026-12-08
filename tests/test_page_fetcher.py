from dataclasses import dataclass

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


def test_fetcher_returns_bounded_html_and_metadata() -> None:
    session = FakeSession()
    settings = Settings("openai", "tavily", "model", 5, 6, 10, "reports")
    page = PageFetcher(settings=settings, session=session).fetch("https://example.com")

    assert page.url == "https://example.com"
    assert page.content_type == "text/html"
    assert len(page.html) == 10
    assert session.request[1]["headers"]["User-Agent"].startswith("ResearchAgent/")
