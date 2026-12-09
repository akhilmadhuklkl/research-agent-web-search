from backend.services.evidence_validator import EvidenceValidator
from src.models import CleanedPage, Evidence


def test_validator_keeps_supported_unique_claims() -> None:
    document = CleanedPage("https://one.test", "One", "The sky is blue according to the source.")
    result = EvidenceValidator().validate(
        [Evidence("The sky is blue", document.url, "The sky is blue")], [document]
    )
    assert len(result.evidence) == 1
    assert result.failures == []


def test_validator_rejects_missing_source_and_unsupported_text() -> None:
    document = CleanedPage("https://one.test", "One", "Known text")
    result = EvidenceValidator().validate(
        [
            Evidence("Missing", "https://missing.test", "Unknown"),
            Evidence("Unsupported", document.url, "Not in page"),
        ],
        [document],
    )
    assert result.evidence == []
    assert len(result.failures) == 2


def test_validator_rejects_numeric_claim_without_matching_number() -> None:
    document = CleanedPage("https://one.test", "One", "The study found a meaningful improvement.")
    result = EvidenceValidator().validate(
        [Evidence("The study found a 35% improvement", document.url, document.text)], [document]
    )
    assert result.evidence == []
    assert "Numeric claim" in result.failures[0][1]
