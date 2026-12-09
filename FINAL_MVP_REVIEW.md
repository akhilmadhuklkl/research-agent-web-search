# Final local MVP review

Review date: 2026-12-09

## Ready locally

- React and TypeScript frontend with custom research workspace UI.
- FastAPI backend connected to the end-to-end research pipeline.
- Query planning, Tavily search, source ranking, caching, page fetching, cleaning, evidence extraction, validation, conflict detection, report writing, and local persistence.
- Markdown reports and structured JSON audit artifacts.
- API and end-to-end tests using provider-free fakes.
- Evaluation dataset and automated baseline metrics.
- SSRF-aware outbound fetching and documented security boundaries.
- Local demonstration instructions in `DEMO_RUNBOOK.md`.
- Real free-tier evaluation completed for five representative questions, with quality findings recorded in `EVALUATION_REVIEW.md`.

## Verification completed

- Python test suite: 38 passed.
- Ruff: all checks passed.
- Documentation scan: no stale Streamlit references.
- Ranked rerun: all five representative questions completed; manual citation review marked source correctness as partial where secondary sources were used.
- Final safeguarded rerun: all five representative questions completed with four ranked sources per run and concise evidence output.
- Git branch: `main` synchronized with `origin/main`.

## Known local limitations

- A real provider-backed run requires `OPENAI_API_KEY` and `TAVILY_API_KEY` in an uncommitted `.env` file.
- The machine's Application Control policy blocks Vite's native Rollup binary; `npm run dev:wasm` is the documented local fallback.
- The current API runs one research request synchronously; background jobs and streaming progress are future improvements.

## Deployment boundary

Deployment, authentication, rate limiting, production secret management, hosted storage, monitoring, and production egress controls remain intentionally deferred.
