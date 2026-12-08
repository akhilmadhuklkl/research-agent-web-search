from dataclasses import dataclass


@dataclass
class Source:
    title: str
    url: str
    snippet: str = ""


@dataclass
class Evidence:
    claim: str
    source_url: str
    supporting_text: str
    confidence: str = "unknown"
