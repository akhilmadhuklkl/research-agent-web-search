-- Applied to the sourcepilot-ai Supabase project.
-- Keep this migration in sync with the hosted schema.

create table if not exists public.research_runs (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  question text not null check (char_length(question) between 12 and 500),
  status text not null default 'completed' check (status in ('queued', 'running', 'completed', 'failed', 'cancelled')),
  report_markdown text,
  artifact jsonb not null default '{}'::jsonb,
  metrics jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);

create index if not exists research_runs_user_created_idx
  on public.research_runs (user_id, created_at desc);

alter table public.research_runs enable row level security;

drop policy if exists "Users can view their own research runs" on public.research_runs;
create policy "Users can view their own research runs" on public.research_runs
  for select to authenticated using ((select auth.uid()) = user_id);

drop policy if exists "Users can create their own research runs" on public.research_runs;
create policy "Users can create their own research runs" on public.research_runs
  for insert to authenticated with check ((select auth.uid()) = user_id);

drop policy if exists "Users can update their own research runs" on public.research_runs;
create policy "Users can update their own research runs" on public.research_runs
  for update to authenticated
  using ((select auth.uid()) = user_id)
  with check ((select auth.uid()) = user_id);

drop policy if exists "Users can delete their own research runs" on public.research_runs;
create policy "Users can delete their own research runs" on public.research_runs
  for delete to authenticated using ((select auth.uid()) = user_id);
