"""Initial HTTP entry point for the research agent backend."""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.schemas import (
    FollowUpRequest,
    ResearchHistoryItem,
    ResearchRequest,
    ResearchRunResponse,
)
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
from src.config import get_settings

app = FastAPI(title="Research Agent API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
def health() -> dict[str, str]:
    """Return a small health response for local development."""
    return {"status": "ok", "service": "research-agent-api"}


_search_client = CachedSearchClient(TavilySearchClient())
_history_store = ResearchHistoryStore()


def build_pipeline() -> ResearchPipeline:
    """Construct production services lazily so health checks need no API keys."""
    extractor = OpenAIEvidenceExtractor()
    return ResearchPipeline(
        discovery=ResearchDiscovery(OpenAIQueryPlanner(), _search_client, get_settings().max_sources),
        processor=SourceProcessor(),
        collector=EvidenceCollector(extractor),
        conflict_detector=OpenAIConflictDetector(),
        store=MarkdownReportStore(),
    )


@app.post("/api/research", response_model=ResearchRunResponse)
def create_research_run(request: ResearchRequest) -> ResearchRunResponse:
    """Run research synchronously and return its cited report."""
    try:
        if request.excluded_domains or request.preferred_domains:
            result = build_pipeline().run(
                request.question.strip(), set(request.excluded_domains), set(request.preferred_domains)
            )
        else:
            result = build_pipeline().run(request.question.strip())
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


@app.get("/api/history", response_model=list[ResearchHistoryItem])
def get_research_history(limit: int = 20) -> list[ResearchHistoryItem]:
    """Return recent local research runs for reopening and auditing."""
    if limit < 1 or limit > 100:
        raise HTTPException(status_code=422, detail="History limit must be between 1 and 100")
    return [ResearchHistoryItem(**item) for item in _history_store.list_recent(limit)]


@app.get("/api/history/{run_id}")
def get_saved_research_run(run_id: str) -> dict:
    """Return a saved report and its structured artifact."""
    item = _history_store.get(run_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Research run was not found")
    return item


@app.post("/api/research/follow-up", response_model=ResearchRunResponse)
def create_follow_up(request: FollowUpRequest) -> ResearchRunResponse:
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
