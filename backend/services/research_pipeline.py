"""Coordinate the complete research workflow from question to saved report."""

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from backend.services.conflict_detector import ConflictRecord
from backend.services.evidence_collection import (
    EvidenceCollectionResult,
    EvidenceCollector,
    EvidenceFailure,
)
from backend.services.evidence_validator import EvidenceValidator
from backend.services.report_store import MarkdownReportStore
from backend.services.report_writer import EvidenceReportWriter
from backend.services.research_discovery import DiscoveryResult, ResearchDiscovery
from backend.services.run_artifact_store import RunArtifactStore
from backend.services.source_processing import SourceProcessingResult, SourceProcessor
from src.models import Evidence


class ConflictDetector(Protocol):
    def detect(self, evidence: list[Evidence]) -> list[ConflictRecord]: ...


@dataclass
class ResearchRunResult:
    question: str
    discovery: DiscoveryResult
    processing: SourceProcessingResult
    collection: EvidenceCollectionResult
    conflicts: list[ConflictRecord]
    markdown: str
    report_path: Path
    artifact_path: Path
    stages: list[str]


class ResearchPipeline:
    """Run every research stage in order and return a complete audit-friendly result."""

    def __init__(
        self,
        discovery: ResearchDiscovery,
        processor: SourceProcessor,
        collector: EvidenceCollector,
        conflict_detector: ConflictDetector,
        writer: EvidenceReportWriter | None = None,
        store: MarkdownReportStore | None = None,
        validator: EvidenceValidator | None = None,
        artifact_store: RunArtifactStore | None = None,
    ):
        self.discovery = discovery
        self.processor = processor
        self.collector = collector
        self.conflict_detector = conflict_detector
        self.writer = writer or EvidenceReportWriter()
        self.store = store or MarkdownReportStore()
        self.validator = validator or EvidenceValidator()
        self.artifact_store = artifact_store or RunArtifactStore()

    def run(self, question: str) -> ResearchRunResult:
        stages: list[str] = []
        discovery = self.discovery.discover(question)
        stages.append("discovery")
        if not discovery.sources:
            detail = discovery.failures[0]["error"] if discovery.failures else "No sources were found"
            raise ValueError(f"Research could not continue: {detail}")
        processing = self.processor.process(discovery.sources)
        stages.append("processing")
        if not processing.documents:
            raise ValueError("Research could not continue: no readable pages were found")
        collection = self.collector.collect(processing.documents)
        stages.append("extraction")
        validation = self.validator.validate(collection.evidence, processing.documents)
        collection.evidence = validation.evidence
        collection.failures.extend(EvidenceFailure(url=url, error=error) for url, error in validation.failures)
        stages.append("validation")
        conflicts = self.conflict_detector.detect(collection.evidence)
        stages.append("conflicts")
        draft = self.writer.write(question, collection.evidence, conflicts)
        report_path = self.store.save(question, draft.markdown)
        stages.append("report")
        artifact = {
            "question": question,
            "queries": discovery.queries,
            "discovery_failures": discovery.failures,
            "sources": [source.__dict__ for source in discovery.sources],
            "evidence": [item.__dict__ for item in collection.evidence],
            "conflicts": [item.model_dump() for item in conflicts],
            "source_failures": [item.__dict__ for item in processing.failures],
            "evidence_failures": [item.__dict__ for item in collection.failures],
            "stages": stages,
        }
        artifact_path = self.artifact_store.save(question, artifact)
        return ResearchRunResult(
            question=question,
            discovery=discovery,
            processing=processing,
            collection=collection,
            conflicts=conflicts,
            markdown=draft.markdown,
            report_path=report_path,
            artifact_path=artifact_path,
            stages=stages,
        )
