from dataclasses import dataclass

from backend.services.evidence_collection import EvidenceCollector
from src.models import CleanedPage, Evidence


@dataclass
class FakeExtractor:
    def extract(self, page: CleanedPage) -> list[Evidence]:
        if "broken" in page.url:
            raise RuntimeError("extraction failed")
        return [
            Evidence("RAG retrieves context", page.url, "support", "high"),
            Evidence("RAG retrieves context", page.url, "duplicate support", "medium"),
        ]


def test_collector_deduplicates_evidence_and_keeps_failures() -> None:
    documents = [
        CleanedPage("https://example.com/good", "Good", "text"),
        CleanedPage("https://broken.example", "Broken", "text"),
    ]
    result = EvidenceCollector(FakeExtractor()).collect(documents)

    assert len(result.evidence) == 1
    assert result.evidence[0].confidence == "high"
    assert result.failures[0].url == "https://broken.example"
