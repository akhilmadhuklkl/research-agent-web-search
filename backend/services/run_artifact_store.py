"""Persist structured research-run data for inspection and evaluation."""

import json
from pathlib import Path
from typing import Any
from uuid import uuid4

from backend.services.report_store import _safe_slug
from src.config import Settings, get_settings


class RunArtifactStore:
    """Save JSON artifacts inside the configured reports directory."""

    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()

    def save(self, question: str, payload: dict[str, Any]) -> Path:
        directory = self.settings.reports_path.resolve()
        directory.mkdir(parents=True, exist_ok=True)
        destination = (directory / f"{_safe_slug(question)}-{uuid4().hex[:10]}.json").resolve()
        if destination.parent != directory:
            raise ValueError("Artifact destination escaped the reports directory")
        destination.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return destination
