from backend.schemas import ResearchRunResponse


def test_api_response_requires_report_and_artifact_paths() -> None:
    response = ResearchRunResponse(
        run_id="run",
        status="completed",
        question="A valid research question",
        report_markdown="# Report",
        report_path="reports/report.md",
        artifact_path="reports/report.json",
        source_urls=[],
        conflicts=[],
        source_failures=[],
        evidence_failures=[],
        stages=["report"],
        metrics={"duration_seconds": 0.1},
    )
    assert response.artifact_path.endswith(".json")
