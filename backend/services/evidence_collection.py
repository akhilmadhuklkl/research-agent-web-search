"""Collect evidence from multiple cleaned documents."""

from dataclasses import dataclass
from typing import Protocol

from src.models import CleanedPage, Evidence


class EvidenceExtractor(Protocol):
    def extract(self, page: CleanedPage) -> list[Evidence]: ...


@dataclass
class EvidenceFailure:
    url: str
    error: str


@dataclass
class EvidenceCollectionResult:
    evidence: list[Evidence]
    failures: list[EvidenceFailure]


class EvidenceCollector:
    """Extract evidence independently from each document and deduplicate it."""

    def __init__(self, extractor: EvidenceExtractor):
        self.extractor = extractor

    def collect(self, documents: list[CleanedPage]) -> EvidenceCollectionResult:
        evidence: list[Evidence] = []
        failures: list[EvidenceFailure] = []
        seen: set[tuple[str, str]] = set()
        for document in documents:
            try:
                for item in self.extractor.extract(document):
                    key = (item.claim.casefold().strip(), item.source_url.strip())
                    if key not in seen:
                        seen.add(key)
                        evidence.append(item)
            except Exception as exc:  # noqa: BLE001 - preserve per-document failures
                failures.append(EvidenceFailure(url=document.url, error=str(exc)))
        return EvidenceCollectionResult(evidence=evidence, failures=failures)
