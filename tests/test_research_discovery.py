from backend.services.query_planner import QueryPlan
from backend.services.research_discovery import ResearchDiscovery, normalize_url
from src.models import Source


class FakePlanner:
    def plan(self, question: str) -> QueryPlan:
        assert question == "How does RAG work?"
        return QueryPlan(queries=["RAG overview", "RAG overview risks"])


class FakeSearchClient:
    def search(self, query: str, max_results: int | None = None) -> list[Source]:
        assert max_results == 3
        return [
            Source("Shared", "https://Example.com/source/", "shared"),
            Source(query, f"https://example.com/{query.replace(' ', '-')}", query),
        ]


def test_discovery_deduplicates_sources_across_queries() -> None:
    result = ResearchDiscovery(FakePlanner(), FakeSearchClient()).discover(
        "How does RAG work?", max_results_per_query=3
    )

    assert result.queries == ["RAG overview", "RAG overview risks"]
    assert result.failures == []
    assert [source.title for source in result.sources] == [
        "Shared",
        "RAG overview",
        "RAG overview risks",
    ]


def test_normalize_url_removes_host_case_and_trailing_slash() -> None:
    assert normalize_url("HTTPS://Example.COM/source/") == "https://example.com/source"


def test_discovery_continues_when_one_query_fails() -> None:
    class PartialSearchClient(FakeSearchClient):
        def search(self, query: str, max_results: int | None = None) -> list[Source]:
            if query == "RAG overview":
                raise RuntimeError("provider timeout")
            return super().search(query, max_results)

    result = ResearchDiscovery(FakePlanner(), PartialSearchClient()).discover("How does RAG work?", 3)
    assert len(result.sources) == 2
    assert result.failures == [{"query": "RAG overview", "error": "provider timeout"}]


def test_discovery_limits_sources_after_ranking() -> None:
    result = ResearchDiscovery(FakePlanner(), FakeSearchClient(), max_sources=2).discover(
        "How does RAG work?", max_results_per_query=3
    )
    assert len(result.sources) == 2
