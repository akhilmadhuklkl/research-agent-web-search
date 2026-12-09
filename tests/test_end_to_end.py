import json
from pathlib import Path

from backend.services.evidence_collection import EvidenceCollectionResult
from backend.services.report_store import MarkdownReportStore
from backend.services.research_discovery import DiscoveryResult
from backend.services.research_pipeline import ResearchPipeline
from backend.services.run_artifact_store import RunArtifactStore
from backend.services.source_processing import SourceProcessingResult
from src.config import Settings
from src.models import CleanedPage, Evidence, Source


class FakeDiscovery:
    def discover(self, question: str) -> DiscoveryResult:
        return DiscoveryResult(["focused query"], [Source("Official source", "https://example.test")])


class FakeProcessor:
    def process(self, sources: list[Source]) -> SourceProcessingResult:
        return SourceProcessingResult(
            [CleanedPage(sources[0].url, "Official source", "The result is supported.")], []
        )


class FakeCollector:
    def collect(self, documents: list[CleanedPage]) -> EvidenceCollectionResult:
        return EvidenceCollectionResult(
            [Evidence("The result is supported", documents[0].url, "The result is supported.")], []
        )


class FakeConflictDetector:
    def detect(self, evidence: list[Evidence]) -> list:
        return []


def test_complete_local_run_writes_report_and_artifact(tmp_path: Path) -> None:
    settings = Settings(None, None, "test", 5, 6, 1000, tmp_path)
    result = ResearchPipeline(
        FakeDiscovery(),
        FakeProcessor(),
        FakeCollector(),
        FakeConflictDetector(),
        store=MarkdownReportStore(settings),
        artifact_store=RunArtifactStore(settings),
    ).run("What is the result?")

    assert result.report_path.exists()
    assert result.artifact_path.exists()
    assert "The result is supported [1]" in result.report_path.read_text(encoding="utf-8")
    artifact = json.loads(result.artifact_path.read_text(encoding="utf-8"))
    assert artifact["question"] == "What is the result?"
    assert artifact["metrics"]["evidence_records"] == 1
