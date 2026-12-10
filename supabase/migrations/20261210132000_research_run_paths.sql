-- Applied to the sourcepilot-ai Supabase project.
-- Preserve the local report/artifact paths in the hosted history contract.

alter table public.research_runs
  add column if not exists report_path text,
  add column if not exists artifact_path text;
