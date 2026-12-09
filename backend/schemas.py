"""Request and response models for the research API."""

from typing import Literal

from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    """Question submitted by the frontend to begin a research run."""

    question: str = Field(min_length=12, max_length=500)
    excluded_domains: list[str] = Field(default_factory=list, max_length=20)
    preferred_domains: list[str] = Field(default_factory=list, max_length=20)


class FollowUpRequest(BaseModel):
    run_id: str
    question: str = Field(min_length=12, max_length=500)


class ResearchRunResponse(BaseModel):
    """Completed research output returned to the client."""

    run_id: str
    status: Literal["completed"]
    question: str
    report_markdown: str
    report_path: str
    artifact_path: str
    source_urls: list[str]
    conflicts: list[dict[str, str]]
    source_failures: list[dict[str, str]]
    evidence_failures: list[dict[str, str]]
    stages: list[str]
    metrics: dict[str, int | float]


class ResearchHistoryItem(BaseModel):
    run_id: str
    question: str
    status: str
    report_path: str
    artifact_path: str
    metrics: dict[str, int | float]
    created_at: str
