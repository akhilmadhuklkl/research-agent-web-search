from dataclasses import dataclass


@dataclass
class Source:
    title: str
    url: str
    snippet: str = ""
    published_date: str | None = None


@dataclass
class FetchedPage:
    url: str
    status_code: int
    content_type: str
    html: str
    content: bytes | None = None


@dataclass
class CleanedPage:
    url: str
    title: str
    text: str


@dataclass
class Evidence:
    claim: str
    source_url: str
    supporting_text: str
    confidence: str = "unknown"
    location: str | None = None
    source_title: str | None = None
