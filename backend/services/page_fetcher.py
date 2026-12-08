"""Retrieve web pages for later content cleaning."""

from typing import Any

import requests

from src.config import Settings, get_settings
from src.models import FetchedPage


class PageFetcher:
    """Download HTML pages with bounded, testable HTTP behavior."""

    def __init__(self, settings: Settings | None = None, session: Any | None = None):
        self.settings = settings or get_settings()
        self.session = session or requests.Session()

    def fetch(self, url: str) -> FetchedPage:
        """Fetch one page and retain a bounded amount of HTML."""
        if not url.strip():
            raise ValueError("Page URL cannot be empty")

        response = self.session.get(
            url.strip(),
            headers={"User-Agent": "ResearchAgent/0.1 (+local development)"},
            timeout=20,
        )
        response.raise_for_status()
        content_type = response.headers.get("content-type", "").split(";", 1)[0].strip()
        return FetchedPage(
            url=url.strip(),
            status_code=response.status_code,
            content_type=content_type,
            html=response.text[: self.settings.max_page_chars],
        )
