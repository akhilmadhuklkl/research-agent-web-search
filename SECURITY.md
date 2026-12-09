# Security review

The local MVP applies these safeguards:

- Secrets are loaded from `.env`, which is ignored and never committed.
- Page fetching accepts only HTTP(S) URLs without embedded credentials.
- Resolved private, loopback, link-local, and reserved IP addresses are rejected to reduce SSRF risk.
- Page text is bounded by `MAX_PAGE_CHARS`.
- Provider errors are translated into safe API messages without exposing exception details to clients.
- Reports and artifacts use generated safe filenames below the configured reports directory.

Before deployment, add authentication, rate limiting, stricter outbound egress controls, prompt-injection defenses, dependency scanning, and a production secret manager.
