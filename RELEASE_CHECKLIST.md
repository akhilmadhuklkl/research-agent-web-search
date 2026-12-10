# Local release-readiness checklist

This project is complete as a local MVP. Deployment is intentionally deferred.

## Configuration

- [ ] Copy `.env.example` to `.env`.
- [ ] Add a free Gemini API key as `GEMINI_API_KEY`.
- [ ] Add a Tavily API key as `TAVILY_API_KEY`.
- [ ] Confirm the diagnostics panel shows both providers as configured.
- [ ] Confirm `.env` is ignored by Git and no secret values appear in logs.
- [ ] If using Supabase locally, confirm `SUPABASE_AUTH_ENABLED`, `SUPABASE_URL`, and `SUPABASE_PUBLISHABLE_KEY` are configured only in backend `.env`, while the frontend uses only the publishable client values.

## Backend verification

From the project root:

```powershell
& .venv\Scripts\python.exe -m pytest tests -q --cov=backend --cov=src --cov-fail-under=80
& .venv\Scripts\python.exe -m ruff check backend src tests evaluation
& .venv\Scripts\python.exe -m ruff check backend src tests evaluation scripts
& .venv\Scripts\python.exe scripts\check_frontend_contract.py
```

Expected result: all backend tests pass, coverage remains at or above 80%, linting passes, and every frontend API path exists in the FastAPI OpenAPI contract.

## Frontend verification

From `frontend/`:

```powershell
npm ci
npm test -- --run
npm run test:coverage
npx tsc -b
npm run build
```

Expected result: all component tests pass, coverage thresholds pass, TypeScript compiles, and the production bundle builds.

## Local smoke run

Start the backend on port 8010:

```powershell
& .venv\Scripts\python.exe -m uvicorn backend.main:app --reload --port 8010
```

Start the custom frontend on port 5174 in a second terminal:

```powershell
cd frontend
npm run dev -- --port 5174
```

Then verify:

- [ ] Submit a question with at least 12 characters.
- [ ] Watch the discovery, processing, extraction, validation, conflicts, and report phases update.
- [ ] Confirm the report includes numbered citations and source links.
- [ ] Confirm the quality, observability, evaluation, audit timeline, comparison, and diagnostics panels render.
- [ ] Download the Markdown report and JSON audit artifact.
- [ ] Copy the report and test browser sharing if supported.
- [ ] Open the saved run from local history.
- [ ] Filter history by status and compare one or two saved runs.
- [ ] Try cancellation during a longer run.
- [ ] Try a follow-up question.
- [ ] Test `/` focus, `Ctrl/Cmd+Enter` submit, and `Escape` focus recovery.
- [ ] Resize the browser to a mobile width and verify controls remain usable.
- [ ] Disconnect the browser and confirm the offline recovery banner appears.

## Repository and CI

- [ ] `git status` is clean.
- [ ] GitHub Actions CI is green.
- [ ] Dependency security checks are green.
- [ ] Secret scanning is green.
- [ ] `/health` returns `status: ok` and `/ready` reports the expected local configuration.
- [ ] Security headers and expected CORS behavior are present.
- [ ] Coverage artifacts are available from CI.
- [ ] No deployment workflow or hosting credentials are configured.

## Completion definition

The local MVP is ready when the automated checks pass, the smoke run produces a cited report and audit artifact, and the user can inspect source quality, conflicts, failures, and run history from the custom UI.
