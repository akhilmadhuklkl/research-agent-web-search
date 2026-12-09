"""Store local research-run metadata in SQLite."""

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

from src.config import Settings, get_settings


class ResearchHistoryStore:
    """Persist lightweight run metadata without storing secrets or page contents."""

    def __init__(self, settings: Settings | None = None, database_path: Path | None = None):
        self.settings = settings or get_settings()
        self.database_path = database_path or self.settings.reports_path / "research_history.db"
        self._initialize()

    def _initialize(self) -> None:
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS research_runs (
                    run_id TEXT PRIMARY KEY,
                    question TEXT NOT NULL,
                    status TEXT NOT NULL,
                    report_path TEXT NOT NULL,
                    artifact_path TEXT NOT NULL,
                    metrics_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )"""
            )

    def record(
        self,
        question: str,
        report_path: Path,
        artifact_path: Path,
        metrics: dict[str, int | float],
        status: str = "completed",
    ) -> str:
        run_id = str(uuid4())
        with self._connection() as connection:
            connection.execute(
                "INSERT INTO research_runs VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    run_id,
                    question,
                    status,
                    str(report_path),
                    str(artifact_path),
                    json.dumps(metrics),
                    datetime.now(UTC).isoformat(),
                ),
            )
        return run_id

    def list_recent(self, limit: int = 20) -> list[dict[str, Any]]:
        with self._connection() as connection:
            connection.row_factory = sqlite3.Row
            rows = connection.execute(
                "SELECT * FROM research_runs ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(row) | {"metrics": json.loads(row["metrics_json"])} for row in rows]

    def get(self, run_id: str) -> dict[str, Any] | None:
        with self._connection() as connection:
            connection.row_factory = sqlite3.Row
            row = connection.execute("SELECT * FROM research_runs WHERE run_id = ?", (run_id,)).fetchone()
        if row is None:
            return None
        item = dict(row) | {"metrics": json.loads(row["metrics_json"])}
        report_path = Path(item["report_path"])
        artifact_path = Path(item["artifact_path"])
        item["report_markdown"] = report_path.read_text(encoding="utf-8")
        item["artifact"] = json.loads(artifact_path.read_text(encoding="utf-8"))
        return item

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        """Manage both SQLite transactions and explicit connection cleanup."""
        connection = sqlite3.connect(self.database_path)
        try:
            with connection:
                yield connection
        finally:
            connection.close()
