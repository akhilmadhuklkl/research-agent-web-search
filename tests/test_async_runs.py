from pathlib import Path
from threading import Event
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


def test_async_manager_cancels_during_pipeline() -> None:
    started = Event()
    release = Event()

    class SlowPipeline:
        def run(self, question: str, excluded: set[str], preferred: set[str], progress_callback=None) -> SimpleNamespace:
            started.set()
            release.wait(timeout=2)
            progress_callback("discovery", ["discovery"])
            return SimpleNamespace(stages=["discovery"], report_path=Path("report.md"), artifact_path=Path("artifact.json"), metrics={})

    manager = AsyncRunManager(SlowPipeline)
    run_id = manager.submit("question", set(), set())
    assert started.wait(timeout=2)
    assert manager.cancel(run_id)
    release.set()
    manager.executor.shutdown(wait=True)
    state = manager.get(run_id)
    assert state is not None
    assert state["status"] == "cancelled"
