"""Initial HTTP entry point for the research agent backend."""

from uuid import uuid4

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.schemas import ResearchRequest, ResearchRunAccepted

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


@app.post("/api/research", response_model=ResearchRunAccepted, status_code=202)
def create_research_run(request: ResearchRequest) -> ResearchRunAccepted:
    """Accept a validated question for the future research pipeline."""
    return ResearchRunAccepted(
        run_id=str(uuid4()),
        status="queued",
        question=request.question.strip(),
    )
