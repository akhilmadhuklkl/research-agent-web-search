"""Validate that extracted claims are supported by fetched source text."""

import re
from dataclasses import dataclass

from src.models import CleanedPage, Evidence


@dataclass
class EvidenceValidationResult:
    evidence: list[Evidence]
    failures: list[tuple[str, str]]


class EvidenceValidator:
    """Keep only unique claims whose cited source and support are present."""

    def validate(self, evidence: list[Evidence], documents: list[CleanedPage]) -> EvidenceValidationResult:
        documents_by_url = {document.url.strip(): document for document in documents}
        accepted: list[Evidence] = []
        failures: list[tuple[str, str]] = []
        seen: set[tuple[str, str]] = set()
        for item in evidence:
            url = item.source_url.strip()
            key = (item.claim.casefold().strip(), url)
            if not item.claim.strip() or not item.supporting_text.strip():
                failures.append((url, "Claim or supporting text is empty"))
            elif url not in documents_by_url:
                failures.append((url, "Claim cites a source that was not fetched"))
            elif key in seen:
                failures.append((url, "Duplicate claim and source pair"))
            elif item.supporting_text.casefold().strip() not in documents_by_url[url].text.casefold():
                failures.append((url, "Supporting text was not found in the cleaned source"))
            elif not _numeric_claim_is_supported(item.claim, item.supporting_text):
                failures.append((url, "Numeric claim is not supported by the cited passage"))
            else:
                seen.add(key)
                accepted.append(item)
        return EvidenceValidationResult(accepted, failures)


def _numeric_claim_is_supported(claim: str, supporting_text: str) -> bool:
    """Require every number in a claim to appear in its cited passage."""
    numbers = re.findall(r"\d+(?:\.\d+)?", claim)
    return all(number in supporting_text for number in numbers)
