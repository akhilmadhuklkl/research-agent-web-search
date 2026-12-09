from evaluation.metrics import aggregate_metrics, evaluate_artifact


def test_evaluate_artifact_calculates_baseline_metrics() -> None:
    metrics = evaluate_artifact(
        {
            "sources": [{"url": "https://one.test"}, {"url": "https://one.test"}],
            "evidence": [{"source_url": "https://one.test"}, {"source_url": ""}],
            "conflicts": [{}],
            "source_failures": [{}],
            "evidence_failures": [],
            "metrics": {"duration_seconds": 1.25},
        }
    )
    assert metrics["evidence_source_coverage"] == 0.5
    assert metrics["duplicate_source_rate"] == 0.5
    assert metrics["conflict_count"] == 1


def test_aggregate_metrics_averages_runs() -> None:
    assert aggregate_metrics([{"duration_seconds": 1}, {"duration_seconds": 3}]) == {
        "duration_seconds": 2.0
    }
