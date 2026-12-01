-- =========================================================
-- Delivery Insights Dashboard - database schema
-- Run in Supabase: SQL Editor > New query > paste > Run
-- =========================================================

-- Remove the table from v1 (sales demo), if it exists
drop table if exists public.ventas;

-- ---------------------------------------------------------
-- Business requirements (source of the traceability matrix)
-- ---------------------------------------------------------
create table if not exists public.requirements (
    id          bigint generated always as identity primary key,
    user_id     uuid not null default auth.uid() references auth.users (id) on delete cascade,
    req_id      text not null,                       -- e.g. REQ-012
    project     text not null,
    epic        text not null,
    title       text not null,
    moscow      text not null check (moscow in ('Must', 'Should', 'Could', 'Won''t')),
    created_at  timestamptz not null default now(),
    unique (user_id, req_id)
);

-- ---------------------------------------------------------
-- Work items exported from the tracker (Jira-like)
-- ---------------------------------------------------------
create table if not exists public.issues (
    id                       bigint generated always as identity primary key,
    user_id                  uuid not null default auth.uid() references auth.users (id) on delete cascade,
    issue_key                text not null,          -- e.g. CP-104
    project                  text not null,
    epic                     text not null,
    requirement_id           text,                   -- links to requirements.req_id
    summary                  text not null,
    issue_type               text not null check (issue_type in ('Story', 'Bug', 'Task', 'Spike')),
    priority                 text not null check (priority in ('Highest', 'High', 'Medium', 'Low')),
    status                   text not null check (status in ('Backlog', 'Ready', 'In Progress', 'In Review', 'UAT', 'Done')),
    story_points             integer check (story_points >= 0),
    sprint                   integer check (sprint > 0),   -- null = not committed to a sprint
    assignee                 text,
    has_acceptance_criteria  boolean not null default false,
    uat_first_pass           boolean,                -- null = has not gone through UAT
    created_date             date not null,
    start_date               date,
    done_date                date,
    created_at               timestamptz not null default now(),
    unique (user_id, issue_key)
);

create index if not exists issues_user_sprint_idx on public.issues (user_id, sprint);

-- ---------------------------------------------------------
-- Row Level Security: every user only sees their own data
-- ---------------------------------------------------------
alter table public.requirements enable row level security;
alter table public.issues enable row level security;

drop policy if exists "read own requirements" on public.requirements;
create policy "read own requirements" on public.requirements
    for select to authenticated using ((select auth.uid()) = user_id);

drop policy if exists "insert own requirements" on public.requirements;
create policy "insert own requirements" on public.requirements
    for insert to authenticated with check ((select auth.uid()) = user_id);

drop policy if exists "read own issues" on public.issues;
create policy "read own issues" on public.issues
    for select to authenticated using ((select auth.uid()) = user_id);

drop policy if exists "insert own issues" on public.issues;
create policy "insert own issues" on public.issues
    for insert to authenticated with check ((select auth.uid()) = user_id);

drop policy if exists "delete own issues" on public.issues;
create policy "delete own issues" on public.issues
    for delete to authenticated using ((select auth.uid()) = user_id);
