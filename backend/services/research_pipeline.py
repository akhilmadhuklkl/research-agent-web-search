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
    ):
        self.discovery = discovery
        self.processor = processor
        self.collector = collector
        self.conflict_detector = conflict_detector
        self.writer = writer or EvidenceReportWriter()
        self.store = store or MarkdownReportStore()
        self.validator = validator or EvidenceValidator()

    def run(self, question: str) -> ResearchRunResult:
        discovery = self.discovery.discover(question)
        processing = self.processor.process(discovery.sources)
        collection = self.collector.collect(processing.documents)
        validation = self.validator.validate(collection.evidence, processing.documents)
        collection.evidence = validation.evidence
        collection.failures.extend(EvidenceFailure(url=url, error=error) for url, error in validation.failures)
        conflicts = self.conflict_detector.detect(collection.evidence)
        draft = self.writer.write(question, collection.evidence, conflicts)
        report_path = self.store.save(question, draft.markdown)
        return ResearchRunResult(
            question=question,
            discovery=discovery,
            processing=processing,
            collection=collection,
            conflicts=conflicts,
            markdown=draft.markdown,
            report_path=report_path,
        )
