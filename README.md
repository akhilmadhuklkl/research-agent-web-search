# Research Agent with Web Search

[![CI](https://github.com/akhilmadhuklkl/research-agent-web-search/actions/workflows/ci.yml/badge.svg)](https://github.com/akhilmadhuklkl/research-agent-web-search/actions/workflows/ci.yml)
![Deployment deferred](https://img.shields.io/badge/deployment-deferred-lightgrey)
![Security checks](https://img.shields.io/badge/security-pip--audit%20%7C%20npm%20audit-blue)

An AI research assistant that searches the web, extracts evidence, and writes a concise report with source-linked citations.

## Planned workflow

1. Turn a question into focused search queries.
2. Search the web and collect candidate sources.
3. Fetch and clean page content.
4. Extract claims with supporting evidence and source URLs.
5. Validate coverage, unsupported claims, and source conflicts.
6. Write and save a Markdown report.

## Project status

Project 12 is in active local MVP development. Scope and success criteria are documented in [PROJECT_SCOPE.md](PROJECT_SCOPE.md), the end-to-end user workflow is documented in [USER_WORKFLOW.md](USER_WORKFLOW.md), the finalized technology choices are documented in [TECH_STACK.md](TECH_STACK.md), local environment, dependency, and secret configuration are documented in [DEVELOPMENT_SETUP.md](DEVELOPMENT_SETUP.md), security boundaries are documented in [SECURITY.md](SECURITY.md), and collaboration rules are documented in [CONTRIBUTING.md](CONTRIBUTING.md). Deployment remains intentionally deferred.

## Contributing

Please read [CONTRIBUTING.md](CONTRIBUTING.md) before making changes.

## Technology stack

- Python
- OpenAI API
- Tavily Search API
- BeautifulSoup
- Requests
- FastAPI and Uvicorn
- React, TypeScript, and Vite
- pytest and Ruff

## Local setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

In a second terminal, run the frontend with `npm install` and `npm run dev` from `frontend/`.

The backend currently exposes:

- `GET /health` for service checks
- `POST /api/research` for running the validated research pipeline and returning a cited Markdown report

See [API.md](API.md) for local curl examples and links to the interactive Swagger and ReDoc documentation.

The query-planning service, Tavily search client with bounded caching, explainable source ranker, SSRF-aware bounded page fetcher, HTML page cleaner, resilient source processor, source-bound evidence extractor, evidence collector, evidence validator, conflict detector, evidence report writer, Markdown report store, structured run artifact store, stage tracking, run metrics, API integration tests, and end-to-end workflow tests are implemented and connected through the research endpoint.

The initial representative evaluation dataset is documented in [evaluation/README.md](evaluation/README.md) and stored in [evaluation/questions.json](evaluation/questions.json).

Automated baseline evaluation metrics are available in [evaluation/metrics.py](evaluation/metrics.py).

The current security review and deferred production hardening items are documented in [SECURITY.md](SECURITY.md).

The reproducible local demonstration steps are documented in [DEMO_RUNBOOK.md](DEMO_RUNBOOK.md).

The final local MVP readiness review is documented in [FINAL_MVP_REVIEW.md](FINAL_MVP_REVIEW.md).

Completed local runs are indexed in SQLite at `reports/research_history.db` for future history and reopen functionality.

Recent history is available through `GET /api/history` and appears in the frontend local archive panel.

Saved runs can be reopened through `GET /api/history/{run_id}` without spending provider quota.

The frontend also supports follow-up research from a saved run through `POST /api/research/follow-up`.

New runs accept optional preferred and excluded domain lists, giving users control over source selection without changing the safety validation pipeline.

Background runs are available through `/api/research/async`, status polling, and Server-Sent Events at `/api/research/async/{run_id}/events`.

The frontend now uses the asynchronous endpoint for new research runs and loads the saved report when the stream completes.

Active asynchronous runs can be cancelled from the frontend; cancellation is cooperative and takes effect between pipeline stages.

Completed runs also include an observability summary in the UI with timing, counts, conflicts, and recorded issues.

The report view also shows a quality panel with citation coverage and a cautious trust indicator derived from the saved evidence artifact.

Reports render grouped findings, highlighted citation markers, and validated source links for easier reading.

Saved runs can be exported as both a Markdown report and a structured JSON audit artifact.

The evaluation dashboard compares recent saved runs using evidence coverage, evidence volume, conflicts, failures, and duration averages.

The local setup panel reports backend reachability, provider-key presence, active limits, model selection, and report-folder readiness without exposing secrets.

The local archive supports searching saved research questions and clearly reports when no entries match.

The interface includes keyboard focus indicators, screen-reader progress announcements, semantic pipeline labels, and reduced-motion support.

Frontend component tests run with Vitest and Testing Library. The project uses Rollup’s WebAssembly implementation so `npm test` also works on managed Windows environments where native Rollup binaries are blocked.

The component suite covers validation, history search, diagnostics, async progress, cancellation, and completed report loading.

The API-client suite covers request payloads, resource loading, HTTP failures, cancellation, and SSE parsing; frontend line coverage is currently 68.57%.

The UI also has a global error boundary and a retry action for interrupted research requests, so recoverable local failures do not leave a blank screen.

Use [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md) for the final local verification workflow. Deployment remains intentionally deferred.

Frontend coverage is enforced in Vitest and CI with minimum thresholds of 70% lines, 65% statements, 60% functions, and 65% branches.

See [CHANGELOG.md](CHANGELOG.md) for project milestones. GitHub release notes are generated only for intentionally pushed `v*` tags; deployment remains deferred.

Supabase preparation is documented in [SUPABASE_SETUP.md](SUPABASE_SETUP.md); local SQLite remains the default until authentication is explicitly enabled.

Backend smoke tests also exercise the asynchronous lifecycle through all pipeline stages, saved-result metadata, and provider-failure reporting without external API calls.

FastAPI HTTP contract tests cover health, diagnostics, validation errors, asynchronous status, cancellation, missing-run handling, and SSE responses.

The generated OpenAPI schema is checked in tests so the documented core routes remain aligned with the live API.

GitHub Actions runs the backend and frontend checks on every push and pull request through [.github/workflows/ci.yml](.github/workflows/ci.yml); it does not deploy the application.

The same workflow audits Python and frontend dependencies for high-severity known vulnerabilities.

CI also publishes backend and frontend coverage reports as workflow artifacts for review.

SQLite history access uses explicit connection cleanup so local test runs stay warning-free.

The real-run quality findings and source-ranking improvements are documented in [EVALUATION_REVIEW.md](EVALUATION_REVIEW.md).

Optional local UX improvements are being added after MVP completion; deployment remains a separate future phase.

Completed runs expose both the Markdown report path and the structured JSON audit-artifact path.

## Project structure

```text
backend/       FastAPI application, routes, and research services
frontend/      React and TypeScript user interface
src/           Shared Python models and configuration
tests/         Automated tests
reports/       Local generated Markdown reports
```

## Design principles

- No source, no claim.
- Preserve the source URL for every extracted fact.
- Report disagreement instead of hiding it.
- Prefer authoritative and recent sources.
- Cache repeated searches to reduce cost.
