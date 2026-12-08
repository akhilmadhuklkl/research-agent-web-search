import pytest

from backend.services.evidence_extractor import parse_evidence_records


def test_parse_evidence_records_requires_matching_source_url() -> None:
    records = parse_evidence_records(
        [{
            "claim": "RAG retrieves external context before generation.",
            "source_url": "https://example.com/rag",
            "supporting_text": "The system retrieves context before generation.",
            "confidence": "high",
        }],
        "https://example.com/rag",
    )

    assert records[0].confidence == "high"


def test_parse_evidence_records_rejects_wrong_source() -> None:
    with pytest.raises(ValueError, match="source URL"):
        parse_evidence_records(
            [{
                "claim": "Unsupported claim",
                "source_url": "https://other.example",
                "supporting_text": "Text",
            }],
            "https://example.com/rag",
        )
