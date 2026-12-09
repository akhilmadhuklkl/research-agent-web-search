from backend.services.query_planner import QueryPlan
from backend.services.research_discovery import ResearchDiscovery
from src.models import Source


class Planner:
    def plan(self, question: str) -> QueryPlan:
        return QueryPlan(queries=["query"])


class Search:
    def search(self, query: str, max_results: int | None = None) -> list[Source]:
        return [Source("Preferred", "https://preferred.test/page"), Source("Excluded", "https://bad.test/page")]


def test_discovery_applies_domain_controls() -> None:
    result = ResearchDiscovery(Planner(), Search(), max_sources=2).discover(
        "question", excluded_domains={"bad.test"}, preferred_domains={"preferred.test"}
    )
    assert [source.title for source in result.sources] == ["Preferred"]
