from fastapi import Request

from backend.observability import request_id_from


def test_request_id_is_reused_when_present() -> None:
    scope = {"type": "http", "headers": [(b"x-request-id", b"trace-1")], "method": "GET", "path": "/health", "query_string": b"", "server": ("test", 80), "client": ("test", 1), "scheme": "http"}
    assert request_id_from(Request(scope)) == "trace-1"
