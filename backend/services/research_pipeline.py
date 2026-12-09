"""Coordinate the complete research workflow from question to saved report."""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter
from typing import Protocol

from backend.services.conflict_detector import ConflictRecord
from backend.services.evidence_collection import (
    EvidenceCollectionResult,
    EvidenceCollector,
    EvidenceFailure,
)
from backend.services.evidence_validator import EvidenceValidator
from backend.services.history_store import ResearchHistoryStore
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
    metrics: dict[str, int | float]
    history_id: str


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
        history_store: ResearchHistoryStore | None = None,
    ):
        self.discovery = discovery
        self.processor = processor
        self.collector = collector
        self.conflict_detector = conflict_detector
        self.writer = writer or EvidenceReportWriter()
        self.store = store or MarkdownReportStore()
        self.validator = validator or EvidenceValidator()
        self.artifact_store = artifact_store or RunArtifactStore()
        self.history_store = history_store or ResearchHistoryStore()

    def run(
        self,
        question: str,
        excluded_domains: set[str] | None = None,
        preferred_domains: set[str] | None = None,
        progress_callback: Callable[[str, list[str]], None] | None = None,
    ) -> ResearchRunResult:
        started = perf_counter()
        stages: list[str] = []

        def mark_stage(stage: str) -> None:
            stages.append(stage)
            if progress_callback:
                progress_callback(stage, stages.copy())

        if excluded_domains or preferred_domains:
            discovery = self.discovery.discover(
                question, excluded_domains=excluded_domains, preferred_domains=preferred_domains
            )
        else:
            discovery = self.discovery.discover(question)
        mark_stage("discovery")
        if not discovery.sources:
            detail = discovery.failures[0]["error"] if discovery.failures else "No sources were found"
            raise ValueError(f"Research could not continue: {detail}")
        processing = self.processor.process(discovery.sources)
        mark_stage("processing")
        if not processing.documents:
            raise ValueError("Research could not continue: no readable pages were found")
        collection = self.collector.collect(processing.documents)
        mark_stage("extraction")
        validation = self.validator.validate(collection.evidence, processing.documents)
        collection.evidence = validation.evidence
        collection.failures.extend(EvidenceFailure(url=url, error=error) for url, error in validation.failures)
        mark_stage("validation")
        conflicts = self.conflict_detector.detect(collection.evidence)
        mark_stage("conflicts")
        draft = self.writer.write(question, collection.evidence, conflicts)
        report_path = self.store.save(question, draft.markdown)
        mark_stage("report")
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
        metrics: dict[str, int | float] = {
            "queries": len(discovery.queries),
            "sources": len(discovery.sources),
            "pages_processed": len(processing.documents),
            "evidence_records": len(collection.evidence),
            "conflicts": len(conflicts),
            "failures": len(discovery.failures) + len(processing.failures) + len(collection.failures),
            "duration_seconds": round(perf_counter() - started, 3),
        }
        artifact["metrics"] = metrics
        artifact_path = self.artifact_store.save(question, artifact)
        history_id = self.history_store.record(question, report_path, artifact_path, metrics)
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
            metrics=metrics,
            history_id=history_id,
        )
