import pytest

from backend.services.llm_retry import call_with_retries


class TemporaryProviderError(Exception):
    status_code = 429


def test_retry_succeeds_after_transient_failure() -> None:
    calls = 0
    delays: list[float] = []

    def operation() -> str:
        nonlocal calls
        calls += 1
        if calls < 3:
            raise TemporaryProviderError("rate limited")
        return "ok"

    assert call_with_retries(operation, sleeper=delays.append) == "ok"
    assert calls == 3
    assert delays == [1.0, 2.0]


def test_non_transient_error_is_not_retried() -> None:
    calls = 0

    def operation() -> None:
        nonlocal calls
        calls += 1
        raise ValueError("bad request")

    with pytest.raises(ValueError):
        call_with_retries(operation, sleeper=lambda _: None)
    assert calls == 1
