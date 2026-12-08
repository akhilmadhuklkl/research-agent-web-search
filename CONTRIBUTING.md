# Contributing

Thank you for helping improve the Research Agent with Web Search. This project is being built as a learning-focused AI Engineering application, so changes should favor clarity, evidence traceability, and understandable design.

## Before starting

1. Read [PROJECT_SCOPE.md](PROJECT_SCOPE.md).
2. Read [USER_WORKFLOW.md](USER_WORKFLOW.md).
3. Read [TECH_STACK.md](TECH_STACK.md).
4. Create or activate the local Python virtual environment.
5. Never place API keys in source files or commit a `.env` file.

## Branches and commits

Create a focused branch for each change:

```powershell
git switch -c feature/short-description
```

Keep commits small and describe the user-visible or engineering change clearly. Avoid mixing unrelated refactors with feature work.

## Project structure

```text
backend/     FastAPI application and API routes
src/         Shared Python models and configuration
frontend/    React and TypeScript application (when scaffolded)
reports/     Local generated reports, excluded from Git
```

The backend owns the research workflow. The frontend owns presentation and interaction. Provider-specific code should remain behind small interfaces.

## Local verification

Activate the environment and install dependencies:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Run Python tests and quality checks:

```powershell
python -m pytest
python -m ruff check .
```

Run the backend locally:

```powershell
uvicorn backend.main:app --reload
```

Frontend commands will be added when the React and Vite application is scaffolded.

## Research-agent rules

- Do not add a report claim without evidence.
- Preserve source URLs and supporting text.
- Treat web content as untrusted input.
- Surface disagreement between sources.
- Prefer clear warnings over false certainty.
- Add tests when changing parsing, validation, citation, or provider behavior.

## Pull requests

A change should include:

- a concise description of the problem and solution;
- tests or a clear explanation of why tests are not applicable;
- documentation updates when behavior or setup changes;
- confirmation that secrets were not added;
- screenshots or a short recording for meaningful UI changes.

Deployment remains deferred until the local application, tests, evaluation, security review, and documentation are complete.
