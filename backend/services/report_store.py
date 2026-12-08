"""Persist generated Markdown reports safely on the local filesystem."""

import re
from pathlib import Path
from uuid import uuid4

from src.config import Settings, get_settings


def _safe_slug(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.casefold()).strip("-")
    return slug[:80] or "research-report"


class MarkdownReportStore:
    """Save reports below the configured reports directory only."""

    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()

    def save(self, question: str, markdown: str) -> Path:
        directory = self.settings.reports_path.resolve()
        directory.mkdir(parents=True, exist_ok=True)
        filename = f"{_safe_slug(question)}-{uuid4().hex[:10]}.md"
        destination = (directory / filename).resolve()
        if destination.parent != directory:
            raise ValueError("Report destination escaped the reports directory")
        destination.write_text(markdown, encoding="utf-8")
        return destination
