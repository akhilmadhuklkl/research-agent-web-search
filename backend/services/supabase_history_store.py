"""Supabase REST-backed research history for authenticated users."""

import json
from pathlib import Path
from typing import Any
from uuid import uuid4

import requests


class SupabaseHistoryError(RuntimeError):
    """Raised when the hosted history service cannot complete a request."""


class SupabaseHistoryStore:
    """Persist the same history shape as SQLite, scoped by the verified user."""

    def __init__(self, url: str, publishable_key: str, access_token: str, user_id: str):
        self.base_url = url.rstrip("/")
        self.headers = {
            "apikey": publishable_key,
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }
        self.user_id = user_id

    @property
    def endpoint(self) -> str:
        return f"{self.base_url}/rest/v1/research_runs"

    def record(self, question: str, report_path: Path, artifact_path: Path, metrics: dict[str, int | float], status: str = "completed") -> str:
        run_id = str(uuid4())
        payload = {
            "id": run_id,
            "user_id": self.user_id,
            "question": question,
            "status": status,
            "report_markdown": report_path.read_text(encoding="utf-8"),
            "report_path": str(report_path),
            "artifact": json.loads(artifact_path.read_text(encoding="utf-8")),
            "artifact_path": str(artifact_path),
            "metrics": metrics,
        }
        self._request("post", headers={**self.headers, "Prefer": "return=minimal"}, json=payload)
        return run_id

    def list_recent(self, limit: int = 20) -> list[dict[str, Any]]:
        response = self._request("get", headers=self.headers, params={"select": "id,question,status,report_path,artifact_path,metrics,created_at", "user_id": f"eq.{self.user_id}", "order": "created_at.desc", "limit": limit})
        return [self._normalize(item) for item in response.json()]

    def get(self, run_id: str) -> dict[str, Any] | None:
        response = self._request("get", headers=self.headers, params={"select": "*", "id": f"eq.{run_id}", "user_id": f"eq.{self.user_id}", "limit": 1})
        rows = response.json()
        return self._normalize(rows[0], include_content=True) if rows else None

    @staticmethod
    def _normalize(item: dict[str, Any], include_content: bool = False) -> dict[str, Any]:
        normalized = {
            "run_id": item["id"],
            "question": item["question"],
            "status": item["status"],
            "report_path": item.get("report_path") or "",
            "artifact_path": item.get("artifact_path") or "",
            "metrics": item.get("metrics") or {},
            "created_at": item["created_at"],
        }
        if include_content:
            normalized["report_markdown"] = item.get("report_markdown") or ""
            normalized["artifact"] = item.get("artifact") or {}
        return normalized

    def _request(self, method: str, **kwargs: Any) -> requests.Response:
        try:
            response = getattr(requests, method)(self.endpoint, timeout=10, **kwargs)
            response.raise_for_status()
            return response
        except requests.RequestException as exc:
            raise SupabaseHistoryError("Supabase history is temporarily unavailable") from exc
