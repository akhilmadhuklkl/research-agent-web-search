"""Fetch and clean discovered sources without losing failure information."""

from dataclasses import dataclass
from typing import Protocol

from backend.services.page_cleaner import PageCleaner
from backend.services.page_fetcher import PageFetcher
from src.models import CleanedPage, Source


class Fetcher(Protocol):
    def fetch(self, url: str): ...


class Cleaner(Protocol):
    def clean(self, page): ...


@dataclass
class SourceFailure:
    url: str
    error: str


@dataclass
class SourceProcessingResult:
    documents: list[CleanedPage]
    failures: list[SourceFailure]


class SourceProcessor:
    """Process each source independently so one bad page does not stop a run."""

    def __init__(self, fetcher: Fetcher | None = None, cleaner: Cleaner | None = None):
        self.fetcher = fetcher or PageFetcher()
        self.cleaner = cleaner or PageCleaner()

    def process(self, sources: list[Source]) -> SourceProcessingResult:
        """Fetch and clean sources, collecting failures for later reporting."""
        documents: list[CleanedPage] = []
        failures: list[SourceFailure] = []
        for source in sources:
            try:
                document = self.cleaner.clean(self.fetcher.fetch(source.url))
                if not document.text:
                    raise ValueError("Page contained no readable text")
                documents.append(document)
            except Exception as exc:  # noqa: BLE001 - preserve per-source failures
                failures.append(SourceFailure(url=source.url, error=str(exc)))
        return SourceProcessingResult(documents=documents, failures=failures)
