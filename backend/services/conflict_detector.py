"""Detect disagreements between source-backed evidence records."""

import json
from typing import Any

from openai import OpenAI
from pydantic import BaseModel, Field

from backend.services.llm_retry import call_with_retries
from src.config import Settings, get_settings
from src.models import Evidence


class ConflictRecord(BaseModel):
    """A pair of source-backed positions that cannot both be treated as identical."""

    topic: str = Field(min_length=1)
    source_a_url: str = Field(min_length=1)
    position_a: str = Field(min_length=1)
    source_b_url: str = Field(min_length=1)
    position_b: str = Field(min_length=1)
    explanation: str = Field(min_length=1)


def parse_conflict_records(
    payload: str | list[dict[str, Any]], source_urls: set[str]
) -> list[ConflictRecord]:
    """Validate conflicts and ensure both cited sources are in the evidence set."""
    data = json.loads(payload) if isinstance(payload, str) else payload
    records = [ConflictRecord.model_validate(item) for item in data]
    normalized_urls = {url.strip() for url in source_urls}
    for record in records:
        if record.source_a_url.strip() not in normalized_urls:
            raise ValueError("Conflict source A URL is not present in the evidence")
        if record.source_b_url.strip() not in normalized_urls:
            raise ValueError("Conflict source B URL is not present in the evidence")
        if record.source_a_url.strip() == record.source_b_url.strip():
            raise ValueError("A conflict must cite two different sources")
    return records


class OpenAIConflictDetector:
    """Use an LLM to flag disagreements while preserving source traceability."""

    def __init__(self, settings: Settings | None = None, client: Any | None = None):
        self.settings = settings or get_settings()
        self.client = client or OpenAI(
            api_key=self.settings.require_openai_key(), base_url=self.settings.llm_base_url
        )

    def detect(self, evidence: list[Evidence]) -> list[ConflictRecord]:
        source_urls = {item.source_url.strip() for item in evidence}
        if len(source_urls) < 2:
            return []
        evidence_text = "\n\n".join(
            f"Source URL: {item.source_url}\nClaim: {item.claim}\nSupport: {item.supporting_text}"
            for item in evidence
        )
        response = call_with_retries(lambda: self.client.chat.completions.create(
            model=self.settings.openai_model,
            temperature=0,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": "Identify only meaningful disagreements between the supplied source-backed claims."},
                {
                    "role": "user",
                    "content": (
                        "Return JSON with a conflicts array. Each conflict must include topic, source_a_url, "
                        "position_a, source_b_url, position_b, and explanation. Return an empty array when "
                        "the sources agree or do not address the same topic.\n\nEvidence:\n"
                        f"{evidence_text}"
                    ),
                },
            ],
        ))
        content = response.choices[0].message.content
        if not content:
            raise ValueError("Model returned empty conflict analysis")
        payload = json.loads(content)
        return parse_conflict_records(payload.get("conflicts", []), source_urls)
