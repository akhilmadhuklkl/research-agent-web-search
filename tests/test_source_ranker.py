from backend.services.source_ranker import (
    filter_report_sources,
    rank_sources,
    source_score,
)
from src.models import Source


def test_authoritative_sources_rank_first() -> None:
    sources = [
        Source("Blog", "https://example.com/post", "summary"),
        Source("Study", "https://research.edu/paper", "summary", "2025-01-01"),
        Source("Guidance", "https://who.int/guidance", "summary"),
    ]

    ranked = rank_sources(sources)
    assert ranked[0].title == "Study"
    assert ranked[1].title == "Guidance"
    assert ranked[2].title == "Blog"


def test_score_is_explainable_and_metadata_helps() -> None:
    dated = Source("Title", "https://example.com", "snippet", "2025")
    undated = Source("Title", "https://example.com", "snippet")
    assert source_score(dated) > source_score(undated)


def test_low_context_sources_rank_below_primary_sources() -> None:
    assert source_score(Source("Primary", "https://fidoalliance.org/passkeys", "text")) > source_score(
        Source("Post", "https://medium.com/post", "text")
    )


def test_low_context_sources_are_excluded_from_report_candidates() -> None:
    sources = [Source("Post", "https://medium.com/post", "text"), Source("Docs", "https://docs.example", "text")]
    assert [source.title for source in filter_report_sources(sources)] == ["Docs"]
