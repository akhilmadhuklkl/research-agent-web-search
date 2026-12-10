# Supabase optional integration

Deployment remains deferred. Supabase is prepared as the hosted authentication and research-history backend for a future local-authenticated mode.

The active project is `sourcepilot-ai` in `ap-northeast-1`. The `research_runs` table has been applied and verified with Row Level Security enabled. Authenticated users can only read, create, update, or delete rows where `user_id = auth.uid()`.

## Configure the frontend later

Add these values to `frontend/.env.local` when you are ready to enable the client:

```text
VITE_SUPABASE_URL=https://<project-ref>.supabase.co
VITE_SUPABASE_PUBLISHABLE_KEY=<publishable-key>
```

Never place a Supabase secret/service-role key in the frontend. The publishable key is intended for client use; RLS is the authorization boundary.

## Reproducible schema

The applied schema is recorded in [supabase/migrations/20261210125115_research_runs_with_rls.sql](supabase/migrations/20261210125115_research_runs_with_rls.sql). The hosted project currently has zero research rows.

## Current behavior

The application still uses local SQLite history by default. The Supabase table is additive preparation; authentication and repository switching will be implemented behind an explicit feature flag in the next integration task.

The frontend now includes an opt-in public Supabase client foundation. It only reads `VITE_SUPABASE_URL` and `VITE_SUPABASE_PUBLISHABLE_KEY`; when either value is missing, no Supabase client is created and the existing local mode remains active.

When those frontend values are present, the header displays sign-in, account creation, password reset, and session-aware sign-out controls. Authenticated REST requests and the async progress stream automatically receive the current Supabase access token without placing it in a URL. Supabase email confirmation and reset-email behavior must be configured in the Supabase Auth dashboard when using those flows.

The backend now has opt-in bearer-token verification through Supabase Auth. To enable it locally, set `SUPABASE_AUTH_ENABLED=true`, `SUPABASE_URL`, and `SUPABASE_PUBLISHABLE_KEY` in the backend `.env`. The backend sends the bearer token to Supabase's `/auth/v1/user` endpoint and uses the returned identity; it never trusts a user ID supplied by the browser. Synchronous and asynchronous runs now carry the verified identity into the history repository, and asynchronous run status/cancellation is owner-scoped.
