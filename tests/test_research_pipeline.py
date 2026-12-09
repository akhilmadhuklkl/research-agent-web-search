from pathlib import Path

from backend.services.evidence_collection import EvidenceCollectionResult
from backend.services.research_discovery import DiscoveryResult
from backend.services.research_pipeline import ResearchPipeline
from backend.services.source_processing import SourceProcessingResult
from src.models import CleanedPage, Evidence, Source


class FakeDiscovery:
    def discover(self, question: str) -> DiscoveryResult:
        return DiscoveryResult([question], [Source("Example", "https://example.test")])


class FakeProcessor:
    def process(self, sources: list[Source]) -> SourceProcessingResult:
        return SourceProcessingResult([CleanedPage(sources[0].url, "Example", "text")], [])


class FakeCollector:
    def collect(self, documents: list[CleanedPage]) -> EvidenceCollectionResult:
        return EvidenceCollectionResult([Evidence("Supported fact", documents[0].url, "text")], [])


class FakeConflicts:
    def detect(self, evidence: list[Evidence]) -> list:
        return []


class FakeStore:
    def save(self, question: str, markdown: str) -> Path:
        return Path("reports/test-report.md")


def test_pipeline_runs_stages_in_order_and_returns_saved_report() -> None:
    result = ResearchPipeline(
        FakeDiscovery(), FakeProcessor(), FakeCollector(), FakeConflicts(), store=FakeStore()
    ).run("What is true?")

    assert result.discovery.queries == ["What is true?"]
    assert result.collection.evidence[0].claim == "Supported fact"
    assert "Supported fact [1]" in result.markdown
    assert result.report_path == Path("reports/test-report.md")
    assert result.history_id
