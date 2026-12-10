# Frontend

This directory contains the React, TypeScript, and Vite application for the research agent interface.

It will communicate with the FastAPI backend and present research progress, sources, evidence, citations, warnings, and reports.

The current shell includes a validated research-question input, accessible validation feedback, a visual preview of the research pipeline stages, and report/source output sections. Backend submission and live data updates will be connected after the API workflow is implemented.

The question form now submits to the local FastAPI endpoint. Set `VITE_API_BASE_URL` in `.env` when the backend is not running at `http://localhost:8010`.

Supabase authentication is currently opt-in. Copy the values documented in the repository's `SUPABASE_SETUP.md` into `.env.local` to initialize the public Supabase client; leaving them unset keeps the local-first experience unchanged.

## Run locally

```powershell
npm install
npm run dev
```

If the local machine blocks Vite's native bundler, use the WebAssembly fallback:

```powershell
npm run dev:wasm
```

## Build locally

```powershell
npm run build
```

TypeScript verification can also be run independently:

```powershell
npx tsc -b
```
