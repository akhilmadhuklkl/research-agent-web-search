# Research Agent with Web Search

An AI research assistant that searches the web, extracts evidence, and writes a concise report with source-linked citations.

## Planned workflow

1. Turn a question into focused search queries.
2. Search the web and collect candidate sources.
3. Fetch and clean page content.
4. Extract claims with supporting evidence and source URLs.
5. Validate coverage, unsupported claims, and source conflicts.
6. Write and save a Markdown report.

## Project status

Tasks 1–2 complete: project scope and success criteria are documented in [PROJECT_SCOPE.md](PROJECT_SCOPE.md), and the end-to-end user workflow is documented in [USER_WORKFLOW.md](USER_WORKFLOW.md). Implementation will be built incrementally as part of Project 12, with deployment deferred.

## Proposed stack

- Python
- OpenAI or Claude API
- Tavily or SerpAPI
- BeautifulSoup
- Streamlit

## Local setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Design principles

- No source, no claim.
- Preserve the source URL for every extracted fact.
- Report disagreement instead of hiding it.
- Prefer authoritative and recent sources.
- Cache repeated searches to reduce cost.
