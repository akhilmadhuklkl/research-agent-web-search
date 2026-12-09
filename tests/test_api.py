from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from backend import main
from backend.schemas import ResearchRequest
from backend.services.evidence_collection import EvidenceCollectionResult
from backend.services.research_discovery import DiscoveryResult
from backend.services.source_processing import SourceProcessingResult
from src.models import Source


def fake_result() -> SimpleNamespace:
    return SimpleNamespace(
        markdown="# Report\n",
        report_path=Path("reports/report.md"),
        artifact_path=Path("reports/report.json"),
        discovery=DiscoveryResult(["focused query"], [Source("Source", "https://example.test")]),
        processing=SourceProcessingResult([], []),
        collection=EvidenceCollectionResult([], []),
        conflicts=[],
        stages=["discovery", "report"],
        metrics={"queries": 1, "sources": 1, "duration_seconds": 0.1},
        history_id="saved-run",
    )


class FakePipeline:
    def run(self, question: str) -> SimpleNamespace:
        assert question == "What should we research?"
        return fake_result()


def test_research_route_maps_pipeline_result(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(main, "build_pipeline", lambda: FakePipeline())
    response = main.create_research_run(ResearchRequest(question="What should we research?"))

    assert response.status == "completed"
    assert response.report_markdown == "# Report\n"
    assert response.source_urls == ["https://example.test"]
    assert response.metrics["sources"] == 1


def test_research_route_translates_pipeline_value_error(monkeypatch: pytest.MonkeyPatch) -> None:
    class FailedPipeline:
        def run(self, question: str) -> SimpleNamespace:
            raise ValueError("no readable pages")

    monkeypatch.setattr(main, "build_pipeline", lambda: FailedPipeline())
    with pytest.raises(HTTPException) as error:
        main.create_research_run(ResearchRequest(question="What should we research?"))
    assert error.value.status_code == 422
    assert error.value.detail == "no readable pages"


def test_request_model_rejects_short_questions() -> None:
    with pytest.raises(ValueError):
        ResearchRequest(question="too short")


def test_evaluation_summary_compares_saved_artifacts(monkeypatch: pytest.MonkeyPatch) -> None:
    item = {"run_id": "saved-run", "question": "A useful research question", "created_at": "2026-01-01T00:00:00+00:00", "metrics": {}}
    artifact = {"sources": [{"url": "https://example.test"}], "evidence": [{"source_url": "https://example.test"}], "conflicts": [], "source_failures": [], "evidence_failures": [], "metrics": {"duration_seconds": 2}}

    class FakeHistory:
        def list_recent(self, limit: int) -> list[dict]:
            return [item]

        def get(self, run_id: str) -> dict:
            return {"artifact": artifact}

    monkeypatch.setattr(main, "_history_store", FakeHistory())
    response = main.get_evaluation_summary()

    assert response["total_runs"] == 1
    assert response["runs"][0]["quality"]["evidence_source_coverage"] == 1.0
    assert response["averages"]["duration_seconds"] == 2.0


def test_diagnostics_never_returns_secret_values(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    settings = SimpleNamespace(
        openai_api_key="secret-gemini-key",
        tavily_api_key="secret-tavily-key",
        openai_model="gemini-flash-lite-latest",
        max_search_queries=3,
        max_sources=4,
        max_page_chars=200000,
        llm_base_url="https://example.test/",
        reports_path=tmp_path,
    )
    monkeypatch.setattr(main, "get_settings", lambda: settings)
    response = main.get_diagnostics()

    assert response["providers"]["gemini"]["configured"] is True
    assert response["providers"]["tavily"]["configured"] is True
    assert "secret" not in str(response)
