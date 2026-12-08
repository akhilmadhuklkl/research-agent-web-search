from dataclasses import dataclass

from backend.services.search_client import TavilySearchClient
from src.config import Settings


@dataclass
class FakeResponse:
    payload: dict

    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict:
        return self.payload


class FakeSession:
    def __init__(self) -> None:
        self.request = None

    def post(self, url: str, **kwargs):
        self.request = (url, kwargs)
        return FakeResponse(
            {
                "results": [
                    {
                        "title": "RAG Guide",
                        "url": "https://example.com/rag",
                        "content": "A guide to retrieval-augmented generation.",
                        "published_date": "2026-01-01",
                    }
                ]
            }
        )


def test_tavily_search_maps_results_to_sources() -> None:
    session = FakeSession()
    settings = Settings("openai", "tavily", "model", 5, 6, 200_000, "reports")
    sources = TavilySearchClient(settings=settings, session=session).search("RAG", max_results=2)

    assert sources[0].title == "RAG Guide"
    assert sources[0].url == "https://example.com/rag"
    assert sources[0].published_date == "2026-01-01"
    assert session.request[1]["json"]["max_results"] == 2
