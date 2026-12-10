"""Request correlation IDs and structured HTTP access logging."""

import json
import logging
from time import perf_counter
from uuid import uuid4

from fastapi import Request
from fastapi.responses import Response

logger = logging.getLogger("research_agent.http")


def request_id_from(request: Request) -> str:
    return request.headers.get("X-Request-ID", "").strip() or str(uuid4())


async def correlation_middleware(request: Request, call_next) -> Response:
    request_id = request_id_from(request)
    request.state.request_id = request_id
    started = perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        logger.exception(json.dumps({"event": "http_request", "request_id": request_id, "method": request.method, "path": request.url.path, "status": 500, "duration_ms": round((perf_counter() - started) * 1000, 2)}))
        raise
    response.headers["X-Request-ID"] = request_id
    logger.info(json.dumps({"event": "http_request", "request_id": request_id, "method": request.method, "path": request.url.path, "status": response.status_code, "duration_ms": round((perf_counter() - started) * 1000, 2)}))
    return response
