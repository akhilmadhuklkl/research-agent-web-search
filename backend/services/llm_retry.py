"""Bounded retry handling for transient LLM-provider failures."""

import time
from collections.abc import Callable
from typing import Any, TypeVar

T = TypeVar("T")


def call_with_retries(
    operation: Callable[[], T],
    attempts: int = 3,
    delay_seconds: float = 1.0,
    sleeper: Callable[[float], Any] = time.sleep,
) -> T:
    """Retry 429 and temporary 5xx errors with capped exponential backoff."""
    if attempts < 1:
        raise ValueError("attempts must be greater than zero")
    for attempt in range(attempts):
        try:
            return operation()
        except Exception as exc:
            status_code = getattr(exc, "status_code", None)
            if status_code not in {429, 500, 502, 503, 504} or attempt == attempts - 1:
                raise
            sleeper(delay_seconds * (2**attempt))
    raise RuntimeError("Retry loop exited unexpectedly")
