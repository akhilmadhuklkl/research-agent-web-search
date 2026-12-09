"""Extract source-backed claims from cleaned pages."""

import json
from typing import Any, Literal

from openai import OpenAI
from pydantic import BaseModel, Field

from backend.services.llm_retry import call_with_retries
from src.config import Settings, get_settings
from src.models import CleanedPage, Evidence


class EvidenceRecord(BaseModel):
    """A claim that can be traced to a specific source passage."""

    claim: str = Field(min_length=1)
    source_url: str = Field(min_length=1)
    supporting_text: str = Field(min_length=1)
    confidence: Literal["high", "medium", "low"] = "medium"
    location: str | None = None
    source_title: str | None = None

    def to_evidence(self) -> Evidence:
        return Evidence(
            claim=self.claim.strip(),
            source_url=self.source_url.strip(),
            supporting_text=self.supporting_text.strip(),
            confidence=self.confidence,
            location=self.location.strip() if self.location else None,
            source_title=self.source_title.strip() if self.source_title else None,
        )


def parse_evidence_records(payload: str | list[dict[str, Any]], source_url: str) -> list[Evidence]:
    """Validate model output and require every record to cite its page."""
    data = json.loads(payload) if isinstance(payload, str) else payload
    records = [EvidenceRecord.model_validate(item) for item in data]
    evidence: list[Evidence] = []
    for record in records:
        if record.source_url.strip() != source_url.strip():
            raise ValueError("Evidence source URL does not match the processed page")
        evidence.append(record.to_evidence())
    return evidence


class OpenAIEvidenceExtractor:
    """OpenAI-backed extractor with structured, source-bound output."""

    def __init__(self, settings: Settings | None = None, client: Any | None = None):
        self.settings = settings or get_settings()
        self.client = client or OpenAI(
            api_key=self.settings.require_openai_key(), base_url=self.settings.llm_base_url
        )

    def extract(self, page: CleanedPage) -> list[Evidence]:
        """Extract only claims supported by the supplied page text."""
        response = call_with_retries(lambda: self.client.chat.completions.create(
            model=self.settings.openai_model,
            temperature=0,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": "Extract only claims directly supported by the supplied source. Never invent facts.",
                },
                {
                    "role": "user",
                    "content": (
                        f"Source URL: {page.url}\nSource title: {page.title}\n\n"
                        "Return JSON with an evidence array. Each item must contain claim, source_url, "
                        "supporting_text, confidence (high, medium, or low), and optional location. If there is no support, "
                        "return an empty evidence array.\n\nPage text:\n"
                        f"{page.text}"
                    ),
                },
            ],
        ))
        content = response.choices[0].message.content
        if not content:
            raise ValueError("Model returned empty evidence")
        payload = json.loads(content)
        records = payload if isinstance(payload, list) else payload.get("evidence", [])
        evidence = parse_evidence_records(records, page.url)
        for item in evidence:
            item.source_title = item.source_title or page.title
        return evidence
