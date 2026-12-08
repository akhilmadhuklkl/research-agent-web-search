import pytest

from backend.services.query_planner import parse_query_plan


def test_parse_query_plan_deduplicates_and_normalizes_queries() -> None:
    plan = parse_query_plan(
        {"queries": ["  RAG benefits  ", "rag benefits", "RAG risks"]},
        max_queries=5,
    )

    assert plan.queries == ["RAG benefits", "RAG risks"]


def test_parse_query_plan_rejects_empty_queries() -> None:
    with pytest.raises(ValueError, match="usable query"):
        parse_query_plan({"queries": [" "]}, max_queries=5)
