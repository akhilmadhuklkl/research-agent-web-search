from pathlib import Path

from backend.services.evidence_collection import EvidenceCollectionResult
from backend.services.research_discovery import DiscoveryResult
from backend.services.research_pipeline import ResearchPipeline
from backend.services.source_processing import SourceProcessingResult
from src.models import CleanedPage, Evidence, Source


class D:
    def discover(self, question: str) -> DiscoveryResult:
        return DiscoveryResult(["query"], [Source("title", "https://example.test")])


class P:
    def process(self, sources: list[Source]) -> SourceProcessingResult:
        return SourceProcessingResult([CleanedPage(sources[0].url, "title", "support")], [])


class C:
    def collect(self, documents: list[CleanedPage]) -> EvidenceCollectionResult:
        return EvidenceCollectionResult([Evidence("claim", documents[0].url, "support")], [])


class X:
    def detect(self, evidence: list[Evidence]) -> list:
        return []


class S:
    def save(self, question: str, markdown: str) -> Path:
        return Path("report.md")


class A:
    def save(self, question: str, payload: dict) -> Path:
        return Path("artifact.json")


def test_pipeline_reports_run_metrics() -> None:
    result = ResearchPipeline(D(), P(), C(), X(), store=S(), artifact_store=A()).run("question")
    assert result.metrics["queries"] == 1
    assert result.metrics["sources"] == 1
    assert result.metrics["pages_processed"] == 1
    assert result.metrics["evidence_records"] == 1
