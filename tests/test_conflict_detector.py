import pytest

from backend.services.conflict_detector import parse_conflict_records


def test_parse_conflicts_requires_known_distinct_sources() -> None:
    records = parse_conflict_records(
        [{"topic": "Treatment effect", "source_a_url": "https://one.example", "position_a": "Reports improvement.", "source_b_url": "https://two.example", "position_b": "Reports no clear improvement.", "explanation": "The studies reach different conclusions."}],
        {"https://one.example", "https://two.example"},
    )
    assert records[0].topic == "Treatment effect"


def test_parse_conflicts_rejects_unknown_source() -> None:
    with pytest.raises(ValueError, match="not present"):
        parse_conflict_records(
            [{"topic": "Topic", "source_a_url": "https://unknown.example", "position_a": "A", "source_b_url": "https://two.example", "position_b": "B", "explanation": "Different."}],
            {"https://two.example"},
        )


def test_parse_conflicts_rejects_same_source_twice() -> None:
    with pytest.raises(ValueError, match="different sources"):
        parse_conflict_records(
            [{"topic": "Topic", "source_a_url": "https://one.example", "position_a": "A", "source_b_url": "https://one.example", "position_b": "B", "explanation": "Different."}],
            {"https://one.example"},
        )
