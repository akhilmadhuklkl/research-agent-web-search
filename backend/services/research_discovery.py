"""Orchestrate query planning and source discovery."""

from dataclasses import dataclass, field
from typing import Protocol
from urllib.parse import urlsplit, urlunsplit

from backend.services.query_planner import QueryPlan
from backend.services.source_ranker import filter_report_sources, rank_sources
from src.models import Source


class QueryPlanner(Protocol):
    def plan(self, question: str) -> QueryPlan: ...


class SearchClient(Protocol):
    def search(self, query: str, max_results: int | None = None) -> list[Source]: ...


@dataclass
class DiscoveryResult:
    """Sources discovered for a question and the queries that found them."""

    queries: list[str]
    sources: list[Source]
    failures: list[dict[str, str]] = field(default_factory=list)


def normalize_url(url: str) -> str:
    """Normalize URLs for duplicate detection without changing displayed URLs."""
    parts = urlsplit(url.strip())
    path = parts.path.rstrip("/") or "/"
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, parts.query, ""))


class ResearchDiscovery:
    """Run query planning and search while deduplicating source URLs."""

    def __init__(self, planner: QueryPlanner, search_client: SearchClient, max_sources: int = 6):
        self.planner = planner
        self.search_client = search_client
        self.max_sources = max_sources

    def discover(
        self,
        question: str,
        max_results_per_query: int | None = None,
        excluded_domains: set[str] | None = None,
        preferred_domains: set[str] | None = None,
    ) -> DiscoveryResult:
        """Generate queries, search each one, and return unique sources."""
        plan = self.planner.plan(question)
        excluded = {domain.casefold().removeprefix("www.") for domain in (excluded_domains or set())}
        sources: list[Source] = []
        failures: list[dict[str, str]] = []
        seen_urls: set[str] = set()
        for query in plan.queries:
            try:
                results = self.search_client.search(query, max_results_per_query)
            except Exception as exc:  # noqa: BLE001 - continue with other queries
                failures.append({"query": query, "error": str(exc)})
                continue
            for source in results:
                normalized = normalize_url(source.url)
                host = urlsplit(source.url).netloc.casefold().removeprefix("www.")
                if host in excluded or any(host.endswith(f".{domain}") for domain in excluded):
                    continue
                if normalized not in seen_urls:
                    seen_urls.add(normalized)
                    sources.append(source)
        ranked_sources = rank_sources(filter_report_sources(sources), preferred_domains)[: self.max_sources]
        return DiscoveryResult(queries=plan.queries, sources=ranked_sources, failures=failures)
