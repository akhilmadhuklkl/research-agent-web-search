"""Small in-memory rate limiter for local API protection."""

from collections import defaultdict, deque
from threading import Lock
from time import monotonic

from fastapi import HTTPException, Request

from src.config import get_settings


class InMemoryRateLimiter:
    def __init__(self) -> None:
        self.events: dict[str, deque[float]] = defaultdict(deque)
        self.lock = Lock()

    def check(self, key: str, limit: int, window_seconds: int) -> None:
        now = monotonic()
        cutoff = now - window_seconds
        with self.lock:
            events = self.events[key]
            while events and events[0] <= cutoff:
                events.popleft()
            if len(events) >= limit:
                raise HTTPException(status_code=429, detail="Research request rate limit exceeded. Please try again shortly.")
            events.append(now)


research_rate_limiter = InMemoryRateLimiter()


def enforce_research_rate_limit(request: Request) -> None:
    settings = get_settings()
    client = request.client.host if request.client else "unknown"
    research_rate_limiter.check(f"{client}:{request.url.path}", settings.rate_limit_max_requests, settings.rate_limit_window_seconds)
