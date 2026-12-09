"""In-process asynchronous research runs for local progress streaming."""

from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
from typing import Any
from uuid import uuid4


class AsyncRunManager:
    def __init__(self, pipeline_factory: Callable[[], Any]):
        self.pipeline_factory = pipeline_factory
        self.executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="research")
        self.runs: dict[str, dict[str, Any]] = {}
        self.lock = Lock()

    def submit(self, question: str, excluded_domains: set[str], preferred_domains: set[str]) -> str:
        run_id = str(uuid4())
        with self.lock:
            self.runs[run_id] = {"run_id": run_id, "status": "queued", "question": question, "stages": []}
        self.executor.submit(self._execute, run_id, question, excluded_domains, preferred_domains)
        return run_id

    def _execute(self, run_id: str, question: str, excluded_domains: set[str], preferred_domains: set[str]) -> None:
        with self.lock:
            self.runs[run_id].update({"status": "running", "current_stage": None})

        def on_progress(stage: str, stages: list[str]) -> None:
            with self.lock:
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
                self.runs[run_id].update({"status": "completed", "current_stage": None, "stages": result.stages, "result": result})
        except Exception as exc:  # noqa: BLE001 - preserve failure for polling clients
            with self.lock:
                self.runs[run_id].update({"status": "failed", "error": str(exc)})

    def get(self, run_id: str) -> dict[str, Any] | None:
        with self.lock:
            return dict(self.runs[run_id]) if run_id in self.runs else None
