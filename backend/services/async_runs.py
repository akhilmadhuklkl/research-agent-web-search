"""In-process asynchronous research runs for local progress streaming."""

from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
from typing import Any
from uuid import uuid4


class ResearchCancelled(Exception):
    """Raised when a background run is cancelled between pipeline stages."""


class AsyncRunManager:
    def __init__(self, pipeline_factory: Callable[[], Any]):
        self.pipeline_factory = pipeline_factory
        self.executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="research")
        self.runs: dict[str, dict[str, Any]] = {}
        self.lock = Lock()

    def submit(self, question: str, excluded_domains: set[str], preferred_domains: set[str]) -> str:
        run_id = str(uuid4())
        with self.lock:
            self.runs[run_id] = {"run_id": run_id, "status": "queued", "question": question, "stages": [], "cancel_requested": False}
        self.executor.submit(self._execute, run_id, question, excluded_domains, preferred_domains)
        return run_id

    def _execute(self, run_id: str, question: str, excluded_domains: set[str], preferred_domains: set[str]) -> None:
        with self.lock:
            self.runs[run_id].update({"status": "running", "current_stage": None})

        def on_progress(stage: str, stages: list[str]) -> None:
            with self.lock:
                if self.runs[run_id].get("cancel_requested"):
                    raise ResearchCancelled("Research run cancelled by the user")
                self.runs[run_id].update({"current_stage": stage, "stages": stages})

        try:
            try:
                result = self.pipeline_factory().run(
                    question, excluded_domains, preferred_domains, progress_callback=on_progress
                )
            except TypeError as exc:
                if "progress_callback" not in str(exc):
                    raise
                result = self.pipeline_factory().run(question, excluded_domains, preferred_domains)
            with self.lock:
                if self.runs[run_id].get("cancel_requested"):
                    self.runs[run_id].update({"status": "cancelled", "current_stage": None})
                    return
                self.runs[run_id].update({"status": "completed", "current_stage": None, "stages": result.stages, "result": result})
        except ResearchCancelled as exc:
            with self.lock:
                self.runs[run_id].update({"status": "cancelled", "current_stage": None, "error": str(exc)})
        except Exception as exc:  # noqa: BLE001 - preserve failure for polling clients
            with self.lock:
                self.runs[run_id].update({"status": "failed", "error": str(exc)})

    def cancel(self, run_id: str) -> bool:
        with self.lock:
            run = self.runs.get(run_id)
            if run is None or run["status"] in {"completed", "failed", "cancelled"}:
                return False
            run["cancel_requested"] = True
            if run["status"] == "queued":
                run.update({"status": "cancelled", "current_stage": None, "error": "Research run cancelled by the user"})
            return True

    def get(self, run_id: str) -> dict[str, Any] | None:
        with self.lock:
            return dict(self.runs[run_id]) if run_id in self.runs else None
