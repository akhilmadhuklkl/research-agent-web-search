from dataclasses import dataclass

from backend.services.source_processing import SourceProcessor
from src.models import CleanedPage, FetchedPage, Source


@dataclass
class FakeFetcher:
    def fetch(self, url: str) -> FetchedPage:
        if "broken" in url:
            raise RuntimeError("connection failed")
        return FetchedPage(url, 200, "text/html", "<p>content</p>")


class FakeCleaner:
    def clean(self, page: FetchedPage) -> CleanedPage:
        return CleanedPage(page.url, "Title", "Readable content")


def test_source_processor_keeps_successes_and_records_failures() -> None:
    sources = [Source("Good", "https://example.com/good"), Source("Broken", "https://broken.example")]
    result = SourceProcessor(FakeFetcher(), FakeCleaner()).process(sources)

    assert [document.url for document in result.documents] == ["https://example.com/good"]
    assert result.failures[0].url == "https://broken.example"
    assert result.failures[0].error == "connection failed"
