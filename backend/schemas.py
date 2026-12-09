"""Request and response models for the research API."""

from typing import Literal

from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    """Question submitted by the frontend to begin a research run."""

    question: str = Field(min_length=12, max_length=500, description="Specific research question to investigate.")
    excluded_domains: list[str] = Field(default_factory=list, max_length=20, description="Domains to omit from discovery.")
    preferred_domains: list[str] = Field(default_factory=list, max_length=20, description="Domains to prioritize during ranking.")


class FollowUpRequest(BaseModel):
    run_id: str = Field(description="Saved history ID to use as context.")
    question: str = Field(min_length=12, max_length=500, description="Follow-up question to research.")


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
