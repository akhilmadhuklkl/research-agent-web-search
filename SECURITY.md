# Security

## Local secrets

Keep API keys and Supabase credentials in the untracked `.env` file. The repository includes `.env.example` only as a placeholder template. Never commit a real API key, Supabase secret, service-role key, or access token.

The frontend may use only the Supabase publishable key. Backend-only secrets must never be placed in `frontend/.env.local` or bundled into the browser build.

## Automated checks

GitHub Actions runs Python and npm dependency audits plus a Gitleaks repository scan on pushes and pull requests. Dependabot is configured to propose weekly dependency updates.

If a credential is accidentally committed, revoke it immediately, remove it from the repository history, and replace it with a newly generated credential.
