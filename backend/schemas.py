"""Request and response models for the research API."""

from typing import Literal

from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    """Question submitted by the frontend to begin a research run."""

    question: str = Field(min_length=12, max_length=500)


class ResearchRunAccepted(BaseModel):
    """Acknowledgement returned before the research pipeline runs."""

    run_id: str
    status: Literal["queued"]
    question: str
