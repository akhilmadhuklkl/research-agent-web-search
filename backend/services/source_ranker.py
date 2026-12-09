"""Rank discovered sources using a small, explainable quality heuristic."""

from urllib.parse import urlsplit

from src.models import Source

AUTHORITATIVE_SUFFIXES = (".gov", ".edu", ".ac.uk")
AUTHORITATIVE_DOMAINS = {"who.int", "wikipedia.org", "nature.com", "arxiv.org"}


def source_score(source: Source) -> tuple[int, int, int]:
    """Return authority, metadata, and content scores for stable sorting."""
    host = urlsplit(source.url).netloc.casefold().removeprefix("www.")
    authority = 0
    if host.endswith(AUTHORITATIVE_SUFFIXES) or any(
        host == domain or host.endswith(f".{domain}") for domain in AUTHORITATIVE_DOMAINS
    ):
        authority = 2
    elif host:
        authority = 1
    metadata = int(bool(source.published_date))
    content = int(bool(source.title.strip())) + int(bool(source.snippet.strip()))
    return authority, metadata, content


def rank_sources(sources: list[Source]) -> list[Source]:
    """Sort sources best-first without changing the original objects."""
    return sorted(sources, key=source_score, reverse=True)
