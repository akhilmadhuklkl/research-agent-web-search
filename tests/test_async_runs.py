from pathlib import Path
from types import SimpleNamespace

from backend.services.async_runs import AsyncRunManager


class FakePipeline:
    def run(self, question: str, excluded: set[str], preferred: set[str]) -> SimpleNamespace:
        return SimpleNamespace(stages=["discovery", "report"], report_path=Path("report.md"), artifact_path=Path("artifact.json"), metrics={})


def test_async_manager_completes_background_run() -> None:
    manager = AsyncRunManager(FakePipeline)
    run_id = manager.submit("question", set(), set())
    manager.executor.shutdown(wait=True)
    state = manager.get(run_id)
    assert state is not None
    assert state["status"] == "completed"
    assert state["stages"] == ["discovery", "report"]
