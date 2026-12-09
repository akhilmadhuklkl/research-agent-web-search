"""Compute baseline quality metrics from saved run artifacts."""

from typing import Any


def evaluate_artifact(artifact: dict[str, Any]) -> dict[str, int | float]:
    """Return automated metrics; source correctness still requires human review."""
    sources = artifact.get("sources", [])
    urls = [str(source.get("url", "")).strip() for source in sources]
    evidence = artifact.get("evidence", [])
    evidence_with_sources = sum(bool(item.get("source_url", "").strip()) for item in evidence)
    duplicate_count = len(urls) - len({url for url in urls if url})
    metrics = artifact.get("metrics", {})
    return {
        "source_count": len(sources),
        "evidence_count": len(evidence),
        "evidence_source_coverage": round(evidence_with_sources / len(evidence), 3) if evidence else 1.0,
        "duplicate_source_rate": round(duplicate_count / len(urls), 3) if urls else 0.0,
        "conflict_count": len(artifact.get("conflicts", [])),
        "failure_count": len(artifact.get("source_failures", [])) + len(artifact.get("evidence_failures", [])),
        "duration_seconds": float(metrics.get("duration_seconds", 0)),
    }


def aggregate_metrics(results: list[dict[str, Any]]) -> dict[str, float]:
    """Average compatible numeric metrics across multiple evaluated runs."""
    if not results:
        return {}
    keys = set().union(*(result.keys() for result in results))
    return {
        key: round(sum(float(result.get(key, 0)) for result in results) / len(results), 3)
        for key in keys
        if all(isinstance(result.get(key, 0), (int, float)) for result in results)
    }
