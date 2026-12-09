"""Turn one research question into focused web-search queries."""

import json
from typing import Any

from openai import OpenAI
from pydantic import BaseModel, Field

from backend.services.llm_retry import call_with_retries
from src.config import Settings, get_settings


class QueryPlan(BaseModel):
    """Validated search plan returned by the model."""

    queries: list[str] = Field(min_length=1)


def build_query_planning_prompt(question: str, max_queries: int) -> str:
    """Build an explicit prompt for focused, diverse search queries."""
    return (
        "Create a web research search plan for this question:\n"
        f"{question.strip()}\n\n"
        f"Return between 3 and {max_queries} distinct search queries. "
        "Cover the core topic, authoritative evidence, recent information, "
        "and important limitations where relevant. Return JSON with exactly "
        "one key: queries, an array of strings. Do not answer the question."
    )


def parse_query_plan(payload: str | dict[str, Any], max_queries: int) -> QueryPlan:
    """Parse, clean, deduplicate, and limit model-produced queries."""
    data = json.loads(payload) if isinstance(payload, str) else payload
    plan = QueryPlan.model_validate(data)
    cleaned: list[str] = []
    seen: set[str] = set()
    for query in plan.queries:
        normalized = " ".join(query.split())
        key = normalized.casefold()
        if normalized and key not in seen:
            cleaned.append(normalized)
            seen.add(key)
    if len(cleaned) < 1:
        raise ValueError("Query plan did not contain a usable query")
    return QueryPlan(queries=cleaned[:max_queries])


class OpenAIQueryPlanner:
    """OpenAI-backed query planner with an injectable client for testing."""

    def __init__(self, settings: Settings | None = None, client: Any | None = None):
        self.settings = settings or get_settings()
        self.client = client or OpenAI(
            api_key=self.settings.require_openai_key(), base_url=self.settings.llm_base_url
        )

    def plan(self, question: str) -> QueryPlan:
        """Generate a validated query plan for a research question."""
        response = call_with_retries(lambda: self.client.chat.completions.create(
            model=self.settings.openai_model,
            temperature=0.2,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": "You create precise search plans for evidence-based research.",
                },
                {
                    "role": "user",
                    "content": build_query_planning_prompt(question, self.settings.max_search_queries),
                },
            ],
        ))
        content = response.choices[0].message.content
        if not content:
            raise ValueError("Model returned an empty query plan")
        return parse_query_plan(content, self.settings.max_search_queries)
