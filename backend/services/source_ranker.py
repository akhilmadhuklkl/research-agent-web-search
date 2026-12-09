"""Rank discovered sources using a small, explainable quality heuristic."""

from urllib.parse import urlsplit

from src.models import Source

AUTHORITATIVE_SUFFIXES = (".gov", ".edu", ".ac.uk")
AUTHORITATIVE_DOMAINS = {"who.int", "wikipedia.org", "nature.com", "arxiv.org"}
PRIMARY_DOMAINS = {"fidoalliance.org", "osti.gov", "mongodb.com", "postgresql.org"}
LOW_CONTEXT_DOMAINS = {"medium.com", "linkedin.com", "reddit.com", "substack.com", "dev.to"}


def source_score(source: Source) -> tuple[int, int, int]:
    """Return authority, metadata, and content scores for stable sorting."""
    host = urlsplit(source.url).netloc.casefold().removeprefix("www.")
    authority = 0
    if host.endswith(AUTHORITATIVE_SUFFIXES) or any(
        host == domain or host.endswith(f".{domain}") for domain in AUTHORITATIVE_DOMAINS
    ):
        authority = 3
    elif any(host == domain or host.endswith(f".{domain}") for domain in PRIMARY_DOMAINS):
        authority = 2
    elif host in LOW_CONTEXT_DOMAINS or any(host.endswith(f".{domain}") for domain in LOW_CONTEXT_DOMAINS):
        authority = 0
    elif host:
        authority = 1
    metadata = int(bool(source.published_date))
    content = int(bool(source.title.strip())) + int(bool(source.snippet.strip()))
    return authority, metadata, content


def rank_sources(sources: list[Source], preferred_domains: set[str] | None = None) -> list[Source]:
    """Sort sources best-first without changing the original objects."""
    preferred = {domain.casefold().removeprefix("www.") for domain in (preferred_domains or set())}
    return sorted(
        sources,
        key=lambda source: (
            int(urlsplit(source.url).netloc.casefold().removeprefix("www.") in preferred),
            source_score(source),
        ),
        reverse=True,
    )


def filter_report_sources(sources: list[Source]) -> list[Source]:
    """Exclude the lowest-context tier from report candidates."""
    return [source for source in sources if source_score(source)[0] > 0]
