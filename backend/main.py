"""Initial HTTP entry point for the research agent backend."""

from fastapi import FastAPI


app = FastAPI(title="Research Agent API", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    """Return a small health response for local development."""
    return {"status": "ok", "service": "research-agent-api"}
