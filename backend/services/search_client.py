"""Tavily web-search integration."""

from typing import Any

import requests

from src.config import Settings, get_settings
from src.models import Source

TAVILY_SEARCH_URL = "https://api.tavily.com/search"


class TavilySearchClient:
    """Search Tavily and convert results into project-owned source models."""

    def __init__(
        self,
        settings: Settings | None = None,
        session: Any | None = None,
    ):
        self.settings = settings or get_settings()
        self.session = session or requests.Session()

    def search(self, query: str, max_results: int | None = None) -> list[Source]:
        """Return cleaned sources for one search query."""
        if not query.strip():
            raise ValueError("Search query cannot be empty")

        response = self.session.post(
            TAVILY_SEARCH_URL,
            json={
                "api_key": self.settings.require_tavily_key(),
                "query": query.strip(),
                "search_depth": "basic",
                "include_answer": False,
                "max_results": max_results or self.settings.max_sources,
            },
            timeout=20,
        )
        response.raise_for_status()
        payload = response.json()
        return [self._to_source(item) for item in payload.get("results", []) if item.get("url")]

    @staticmethod
    def _to_source(item: dict[str, Any]) -> Source:
        """Convert one Tavily result without exposing provider-specific data."""
        return Source(
            title=str(item.get("title", "Untitled source")).strip(),
            url=str(item["url"]).strip(),
            snippet=str(item.get("content", item.get("snippet", ""))).strip(),
            published_date=item.get("published_date"),
        )
