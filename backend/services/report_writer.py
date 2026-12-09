"""Render source-backed evidence into a concise Markdown report."""

from dataclasses import dataclass

from backend.services.conflict_detector import ConflictRecord
from src.models import Evidence


@dataclass
class ReportDraft:
    """A report body and the sources used to create it."""

    markdown: str
    citations: list[str]


class EvidenceReportWriter:
    """Create a deterministic report so unsupported claims cannot be introduced."""

    def write(
        self,
        question: str,
        evidence: list[Evidence],
        conflicts: list[ConflictRecord] | None = None,
    ) -> ReportDraft:
        citations: list[str] = []
        for item in evidence:
            if item.source_url not in citations:
                citations.append(item.source_url)

        lines = [f"# Research report: {question.strip()}", "", "## Findings", ""]
        if evidence:
            for index, item in enumerate(evidence, start=1):
                citation_number = citations.index(item.source_url) + 1
                location = f", {item.location}" if item.location else ""
                lines.append(f"- {item.claim} [{citation_number}{location}]")
        else:
            lines.append("No supported findings were extracted.")

        lines.extend(["", "## Sources", ""])
        if citations:
            lines.extend(
                f"[{index}]: {url}" for index, url in enumerate(citations, start=1)
            )
        else:
            lines.append("No sources were available.")

        if conflicts:
            lines.extend(["", "## Source disagreements", ""])
            for conflict in conflicts:
                lines.append(
                    f"- **{conflict.topic}:** {conflict.position_a} ([source](" 
                    f"{conflict.source_a_url})) vs. {conflict.position_b} ([source]("
                    f"{conflict.source_b_url})). {conflict.explanation}"
                )

        return ReportDraft(markdown="\n".join(lines) + "\n", citations=citations)
