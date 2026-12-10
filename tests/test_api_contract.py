from fastapi.testclient import TestClient

from backend.main import app


def test_openapi_contract_exposes_frontend_routes() -> None:
    schema = TestClient(app).get("/openapi.json").json()
    expected = {
        "/health": {"get"},
        "/ready": {"get"},
        "/api/diagnostics": {"get"},
        "/api/research": {"post"},
        "/api/research/async": {"post"},
        "/api/research/async/{run_id}": {"get", "delete"},
        "/api/research/async/{run_id}/events": {"get"},
        "/api/history": {"get"},
        "/api/history/{run_id}": {"get"},
        "/api/evaluation/summary": {"get"},
        "/api/research/follow-up": {"post"},
    }
    for path, methods in expected.items():
        assert path in schema["paths"]
        assert methods <= set(schema["paths"][path])


def test_openapi_contract_keeps_request_and_response_shapes() -> None:
    schema = TestClient(app).get("/openapi.json").json()
    components = schema["components"]["schemas"]
    research_request = components["ResearchRequest"]
    assert set(research_request["required"]) == {"question"}
    assert set(components["ResearchRunResponse"]["required"]) >= {"run_id", "report_markdown", "source_urls", "metrics"}
    assert set(components["ResearchHistoryItem"]["required"]) >= {"run_id", "question", "created_at"}


def test_openapi_contract_documents_bearer_auth_and_sse() -> None:
    schema = TestClient(app).get("/openapi.json").json()
    assert "HTTPBearer" in schema["components"]["securitySchemes"]
    events = schema["paths"]["/api/research/async/{run_id}/events"]["get"]
    assert "text/event-stream" in events["responses"]["200"]["content"]
