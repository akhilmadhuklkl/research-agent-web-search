from pathlib import Path
from types import SimpleNamespace

from backend.services.async_runs import AsyncRunManager


def test_async_smoke_run_preserves_progress_and_saved_metadata() -> None:
    observed_stages: list[str] = []

    class SmokePipeline:
        def run(self, question: str, excluded: set[str], preferred: set[str], progress_callback=None) -> SimpleNamespace:
            for stage in ["discovery", "processing", "extraction", "validation", "conflicts", "report"]:
                observed_stages.append(stage)
                progress_callback(stage, observed_stages.copy())
            return SimpleNamespace(
                history_id="history-1",
                stages=observed_stages.copy(),
                report_path=Path("reports/report.md"),
                artifact_path=Path("reports/audit.json"),
                metrics={"sources": 1, "evidence_records": 1},
            )

    manager = AsyncRunManager(SmokePipeline)
    run_id = manager.submit("How does the smoke workflow work?", set(), set())
    manager.executor.shutdown(wait=True)
    state = manager.get(run_id)

    assert state is not None
    assert state["status"] == "completed"
    assert state["stages"] == ["discovery", "processing", "extraction", "validation", "conflicts", "report"]
    assert state["result"].history_id == "history-1"
    assert state["result"].metrics["evidence_records"] == 1


def test_async_smoke_run_exposes_provider_failure() -> None:
    class FailingPipeline:
        def run(self, question: str, excluded: set[str], preferred: set[str], progress_callback=None) -> SimpleNamespace:
            raise RuntimeError("provider unavailable")

    manager = AsyncRunManager(FailingPipeline)
    run_id = manager.submit("How should failure be reported?", set(), set())
    manager.executor.shutdown(wait=True)
    state = manager.get(run_id)

    assert state is not None
    assert state["status"] == "failed"
    assert state["error"] == "provider unavailable"
