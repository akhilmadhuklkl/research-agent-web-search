"""Initial HTTP entry point for the research agent backend."""

import json
import os
import time
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from backend.auth import AuthenticatedUser, require_user
from backend.observability import correlation_middleware
from backend.rate_limit import enforce_research_rate_limit
from backend.schemas import (
    FollowUpRequest,
    ResearchHistoryItem,
    ResearchRequest,
    ResearchRunResponse,
)
from backend.security import security_headers_middleware
from backend.services.async_runs import AsyncRunManager
from backend.services.conflict_detector import OpenAIConflictDetector
from backend.services.evidence_collection import EvidenceCollector
from backend.services.evidence_extractor import OpenAIEvidenceExtractor
from backend.services.history_store import ResearchHistoryStore
from backend.services.query_planner import OpenAIQueryPlanner
from backend.services.report_store import MarkdownReportStore
from backend.services.research_discovery import ResearchDiscovery
from backend.services.research_pipeline import ResearchPipeline
from backend.services.search_cache import CachedSearchClient
from backend.services.search_client import TavilySearchClient
from backend.services.source_processing import SourceProcessor
from backend.services.supabase_history_store import (
    SupabaseHistoryError,
    SupabaseHistoryStore,
)
from evaluation.metrics import aggregate_metrics, evaluate_artifact
from src.config import get_settings

auth_dependency = Depends(require_user)
rate_limit_dependency = Depends(enforce_research_rate_limit)

app = FastAPI(
    title="Research Agent API",
    version="0.1.0",
    description="A local, evidence-first research pipeline that returns source-linked reports and auditable run artifacts.",
    contact={"name": "Research Agent Project"},
)
REPORT_VERSION = "0.1.0"
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_allowed_origins,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
)
app.middleware("http")(correlation_middleware)
app.middleware("http")(security_headers_middleware)


@app.get("/health")
def health() -> dict[str, str]:
    """Return a small health response for local development."""
    return {"status": "ok", "service": "research-agent-api"}


@app.get("/ready")
def readiness() -> dict[str, Any]:
    """Report whether local storage and configured providers can serve research."""
    settings = get_settings()
    reports_ready = settings.reports_path.exists() and settings.reports_path.is_dir() and os.access(settings.reports_path, os.W_OK)
    providers_ready = bool(settings.openai_api_key and settings.tavily_api_key)
    auth_ready = not settings.supabase_auth_enabled or bool(settings.supabase_url and settings.supabase_publishable_key)
    ready = reports_ready and providers_ready and auth_ready
    payload = {"status": "ready" if ready else "not_ready", "checks": {"storage": reports_ready, "providers": providers_ready, "authentication": auth_ready}}
    if not ready:
        raise HTTPException(status_code=503, detail=payload)
    return payload


@app.get("/api/diagnostics")
def get_diagnostics() -> dict[str, Any]:
    """Return non-secret configuration and local storage diagnostics."""
    settings = get_settings()
    reports_path = settings.reports_path
    reports_ready = reports_path.exists() and reports_path.is_dir() and os.access(reports_path, os.W_OK)
    return {
        "version": REPORT_VERSION,
        "backend": {"status": "ok"},
        "providers": {"gemini": {"configured": bool(settings.openai_api_key)}, "tavily": {"configured": bool(settings.tavily_api_key)}},
        "configuration": {"model": settings.openai_model, "max_search_queries": settings.max_search_queries, "max_sources": settings.max_sources, "max_page_chars": settings.max_page_chars, "llm_base_url": settings.llm_base_url},
        "storage": {"reports_directory": str(reports_path), "ready": reports_ready},
        "authentication": {"supabase_enabled": getattr(settings, "supabase_auth_enabled", False)},
        "supabase_history": {
            "configured": bool(getattr(settings, "supabase_url", None) and getattr(settings, "supabase_publishable_key", None)),
            "mode": "authenticated-users" if getattr(settings, "supabase_auth_enabled", False) else "local-sqlite",
        },
    }


_search_client = CachedSearchClient(TavilySearchClient())
_history_store = ResearchHistoryStore()


def build_pipeline(history_store: ResearchHistoryStore | SupabaseHistoryStore | None = None) -> ResearchPipeline:
    """Construct production services lazily so health checks need no API keys."""
    extractor = OpenAIEvidenceExtractor()
    return ResearchPipeline(
        discovery=ResearchDiscovery(OpenAIQueryPlanner(), _search_client, get_settings().max_sources),
        processor=SourceProcessor(),
        collector=EvidenceCollector(extractor),
        conflict_detector=OpenAIConflictDetector(),
        store=MarkdownReportStore(),
        history_store=history_store,
    )


def get_history_store(request: Request | None, user: AuthenticatedUser | None) -> ResearchHistoryStore | SupabaseHistoryStore:
    """Choose hosted history only for an authenticated Supabase request."""
    settings = get_settings()
    if user and settings.supabase_url and settings.supabase_publishable_key:
        authorization = request.headers.get("authorization", "") if request else ""
        token = authorization.removeprefix("Bearer ").strip()
        return SupabaseHistoryStore(settings.supabase_url, settings.supabase_publishable_key, token, user.id)
    return _history_store


_async_runs = AsyncRunManager(build_pipeline)


@app.post("/api/research", response_model=ResearchRunResponse)
def create_research_run(request: ResearchRequest, http_request: Request = None, _user: AuthenticatedUser | None = auth_dependency, _rate_limit: None = rate_limit_dependency) -> ResearchRunResponse:
    """Run research synchronously and return its cited report."""
    try:
        history_store = get_history_store(http_request, _user)
        pipeline = build_pipeline()
        pipeline.history_store = history_store
        if request.excluded_domains or request.preferred_domains:
            result = pipeline.run(
                request.question.strip(), set(request.excluded_domains), set(request.preferred_domains)
            )
        else:
            result = pipeline.run(request.question.strip())
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="The research providers could not complete this request. Please try again.",
        ) from exc
    return ResearchRunResponse(
        run_id=result.history_id,
        status="completed",
        question=request.question.strip(),
        report_markdown=result.markdown,
        report_path=str(result.report_path),
        artifact_path=str(result.artifact_path),
        source_urls=[item.url for item in result.discovery.sources],
        conflicts=[item.model_dump() for item in result.conflicts],
        source_failures=[item.__dict__ for item in result.processing.failures],
        evidence_failures=[item.__dict__ for item in result.collection.failures],
        stages=result.stages,
        metrics=result.metrics,
    )


@app.post("/api/research/async")
def create_async_research_run(request: ResearchRequest, http_request: Request = None, _user: AuthenticatedUser | None = auth_dependency, _rate_limit: None = rate_limit_dependency) -> dict[str, str]:
    """Queue a local background research run and return its polling ID."""
    history_store = get_history_store(http_request, _user) if _user else None
    if _user:
        run_id = _async_runs.submit(request.question.strip(), set(request.excluded_domains), set(request.preferred_domains), history_store, _user.id)
    else:
        run_id = _async_runs.submit(request.question.strip(), set(request.excluded_domains), set(request.preferred_domains))
    return {"run_id": run_id, "status": "queued"}


@app.get("/api/research/async/{run_id}")
def get_async_research_run(run_id: str, _user: AuthenticatedUser | None = auth_dependency) -> dict[str, Any]:
    """Return the current state of a background research run."""
    run = _async_runs.get(run_id, _user.id) if _user else _async_runs.get(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Async research run was not found")
    if run.get("status") == "completed":
        result = run["result"]
        run["history_id"] = result.history_id
        run["report_path"] = str(result.report_path)
        run["artifact_path"] = str(result.artifact_path)
        run["metrics"] = result.metrics
    run.pop("result", None)
    return run


@app.delete("/api/research/async/{run_id}")
def cancel_async_research_run(run_id: str, _user: AuthenticatedUser | None = auth_dependency) -> dict[str, str]:
    """Request cancellation of a queued or running background research run."""
    owner_id = _user.id if _user else None
    cancelled = _async_runs.cancel(run_id, owner_id) if _user else _async_runs.cancel(run_id)
    if not cancelled:
        existing = _async_runs.get(run_id, owner_id) if _user else _async_runs.get(run_id)
        if existing is None:
            raise HTTPException(status_code=404, detail="Async research run was not found")
        raise HTTPException(status_code=409, detail="Research run is already finished")
    return {"run_id": run_id, "status": "cancelled"}


@app.get("/api/research/async/{run_id}/events", responses={200: {"content": {"text/event-stream": {}}}})
def stream_async_research_events(run_id: str, _user: AuthenticatedUser | None = auth_dependency) -> StreamingResponse:
    """Stream background run state as Server-Sent Events."""
    owner_id = _user.id if _user else None
    existing = _async_runs.get(run_id, owner_id) if _user else _async_runs.get(run_id)
    if existing is None:
        raise HTTPException(status_code=404, detail="Async research run was not found")

    def events():
        while True:
            state = _async_runs.get(run_id, owner_id) if _user else _async_runs.get(run_id)
            if state is None:
                break
            state.pop("result", None)
            yield f"data: {json.dumps(state)}\n\n"
            if state["status"] in {"completed", "failed"}:
                break
            time.sleep(0.5)

    return StreamingResponse(events(), media_type="text/event-stream")


@app.get("/api/history", response_model=list[ResearchHistoryItem])
def get_research_history(limit: int = 20, request: Request = None, _user: AuthenticatedUser | None = auth_dependency) -> list[ResearchHistoryItem]:
    """Return recent local research runs for reopening and auditing."""
    if limit < 1 or limit > 100:
        raise HTTPException(status_code=422, detail="History limit must be between 1 and 100")
    try:
        return [ResearchHistoryItem(**item) for item in get_history_store(request, _user).list_recent(limit)]
    except SupabaseHistoryError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/api/history/{run_id}")
def get_saved_research_run(run_id: str, request: Request = None, _user: AuthenticatedUser | None = auth_dependency) -> dict:
    """Return a saved report and its structured artifact."""
    try:
        item = get_history_store(request, _user).get(run_id)
    except SupabaseHistoryError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    if item is None:
        raise HTTPException(status_code=404, detail="Research run was not found")
    return item


@app.get("/api/evaluation/summary")
def get_evaluation_summary(limit: int = 20, _user: AuthenticatedUser | None = auth_dependency) -> dict[str, Any]:
    """Evaluate recent saved artifacts for cross-run quality comparison."""
    if limit < 1 or limit > 100:
        raise HTTPException(status_code=422, detail="Evaluation limit must be between 1 and 100")
    runs: list[dict[str, Any]] = []
    for item in _history_store.list_recent(limit):
        saved = _history_store.get(item["run_id"])
        if saved is None:
            continue
        quality = evaluate_artifact(saved["artifact"])
        runs.append({"run_id": item["run_id"], "question": item["question"], "created_at": item["created_at"], "quality": quality})
    return {"total_runs": len(runs), "averages": aggregate_metrics([run["quality"] for run in runs]), "runs": runs}


@app.post("/api/research/follow-up", response_model=ResearchRunResponse)
def create_follow_up(request: FollowUpRequest, _user: AuthenticatedUser | None = auth_dependency, _rate_limit: None = rate_limit_dependency) -> ResearchRunResponse:
    """Run a new cited report using a saved question as context."""
    saved = _history_store.get(request.run_id)
    if saved is None:
        raise HTTPException(status_code=404, detail="Research run was not found")
    combined_question = f"Original research question: {saved['question']}\nFollow-up question: {request.question.strip()}"
    try:
        result = build_pipeline().run(combined_question)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="The research providers could not complete this request.") from exc
    return ResearchRunResponse(
        run_id=result.history_id, status="completed", question=request.question.strip(),
        report_markdown=result.markdown, report_path=str(result.report_path), artifact_path=str(result.artifact_path),
        source_urls=[item.url for item in result.discovery.sources],
        conflicts=[item.model_dump() for item in result.conflicts],
        source_failures=[item.__dict__ for item in result.processing.failures],
        evidence_failures=[item.__dict__ for item in result.collection.failures],
        stages=result.stages, metrics=result.metrics,
    )
