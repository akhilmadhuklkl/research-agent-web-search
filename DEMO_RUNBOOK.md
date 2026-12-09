# Local demonstration runbook

This runbook demonstrates the local MVP without deployment.

## Prerequisites

1. Create the environment with `python -m venv .venv`.
2. Install Python packages with `pip install -r requirements.txt`.
3. From `frontend/`, install JavaScript packages with `npm install`.
4. Copy `.env.example` to `.env` and add a Gemini API key plus a Tavily free-tier key for a real provider-backed run.

## Start the application

Backend terminal:

```powershell
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8010
```

Frontend terminal:

```powershell
cd frontend
npm run dev:wasm
```

Open `http://localhost:5174` and submit questions from `evaluation/questions.json`, such as the RAG, passkeys, and database-selection examples.

## Verify each run

Confirm that the interface shows the completed stages, run metrics, cited Markdown report, source links, warnings, and a Markdown download button. Confirm that the `reports/` directory contains both a `.md` report and a `.json` structured artifact.

Provider rate limits, PDF-only pages, and pages with no readable text appear as run warnings. They are intentionally preserved in the JSON artifact instead of being hidden.

LLM requests retry transient rate-limit and provider errors with a capped exponential backoff. If the provider remains unavailable after the retry limit, the run returns a safe error instead of looping indefinitely.

For free-tier evaluation, the example configuration uses three search queries and four sources per query to control quota usage. Increase these limits only when the provider quota allows it.

## Current verification status

The codebase has been verified with the provider-free automated suite. A live provider-backed demonstration requires local API keys in `.env`; secrets must never be committed.
