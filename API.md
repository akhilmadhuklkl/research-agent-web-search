# Local API guide

The FastAPI server runs locally at `http://localhost:8010`.

Interactive documentation is available at:

- Swagger UI: `http://localhost:8010/docs`
- ReDoc: `http://localhost:8010/redoc`

## Service and setup

```powershell
curl http://localhost:8010/health
curl http://localhost:8010/api/diagnostics
```

Diagnostics return configuration status only; provider key values are never returned.

## Start a synchronous run

```powershell
curl -X POST http://localhost:8010/api/research `
  -H "Content-Type: application/json" `
  -d '{"question":"How does retrieval augmented generation work?"}'
```

## Start and monitor an asynchronous run

```powershell
$run = curl -X POST http://localhost:8010/api/research/async `
  -H "Content-Type: application/json" `
  -d '{"question":"How does retrieval augmented generation work?"}' | ConvertFrom-Json

curl "http://localhost:8010/api/research/async/$($run.run_id)"
curl "http://localhost:8010/api/research/async/$($run.run_id)/events"
```

The events endpoint uses Server-Sent Events and emits queued, running, completed, failed, or cancelled states.

Cancel a queued or running run with:

```powershell
curl -X DELETE "http://localhost:8010/api/research/async/$($run.run_id)"
```

## History and evaluation

```powershell
curl http://localhost:8010/api/history
curl http://localhost:8010/api/history/{run_id}
curl http://localhost:8010/api/evaluation/summary
```

Each saved run includes a Markdown report and a structured JSON audit artifact. See the OpenAPI documentation for complete response fields and validation rules.
