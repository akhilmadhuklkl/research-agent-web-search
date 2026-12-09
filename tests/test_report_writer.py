from backend.services.report_writer import EvidenceReportWriter
from src.models import Evidence


def test_writer_numbers_sources_and_keeps_claims_traceable() -> None:
    draft = EvidenceReportWriter().write(
        "What changed?",
        [
            Evidence("First supported claim", "https://one.example", "Source text"),
            Evidence("Second supported claim", "https://one.example", "More text"),
            Evidence("Third supported claim", "https://two.example", "Other text"),
        ],
    )

    assert draft.citations == ["https://one.example", "https://two.example"]
    assert "First supported claim [1]" in draft.markdown
    assert "Second supported claim [1]" in draft.markdown
    assert "Third supported claim [2]" in draft.markdown
    assert "[1]: https://one.example" in draft.markdown


def test_writer_reports_missing_evidence() -> None:
    draft = EvidenceReportWriter().write("An unanswered question", [])
    assert "No supported findings were extracted." in draft.markdown
    assert "No sources were available." in draft.markdown


def test_writer_includes_evidence_location_in_citation() -> None:
    draft = EvidenceReportWriter().write(
        "A question", [Evidence("A claim", "https://one.example", "support", location="Page 2")]
    )
    assert "A claim [1, Page 2]" in draft.markdown
