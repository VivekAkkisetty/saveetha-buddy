-- Saveetha Buddy — Phase 07 & 08 Supabase PostgreSQL Schema + Strict RLS
-- Apply via Supabase MCP (`apply_migration`) once project is active and approved.

create extension if not exists pgcrypto;

create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  role text not null default 'student' check (role in ('student', 'staff', 'admin')),
  display_name text,
  preferred_language text not null default 'Auto',
  created_at timestamptz not null default now()
);

create table if not exists public.conversations (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  title text not null,
  campus text not null default 'SIMATS Engineering',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.messages (
  id uuid primary key default gen_random_uuid(),
  conversation_id uuid not null references public.conversations(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  role text not null check (role in ('user', 'assistant')),
  content text not null,
  citations jsonb not null default '[]'::jsonb,
  created_at timestamptz not null default now()
);

create table if not exists public.support_tickets (
  ticket_id text primary key,
  user_id uuid not null references auth.users(id) on delete cascade,
  summary text not null,
  category text not null,
  department text not null default 'Demo Department',
  campus text not null default 'SIMATS Engineering',
  status text not null default 'Open' check (status in ('Open', 'In Progress', 'Resolved', 'Closed')),
  staff_response text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.feedback_events (
  id bigint generated always as identity primary key,
  user_id uuid references auth.users(id) on delete set null,
  query text not null,
  rating text not null check (rating in ('up', 'down')),
  language text not null default 'Auto',
  comment text,
  created_at timestamptz not null default now()
);

create table if not exists public.knowledge_audit_logs (
  id bigint generated always as identity primary key,
  actor_id uuid references auth.users(id) on delete set null,
  action text not null,
  target text not null,
  metadata jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);

-- Indexes for fast concurrent lookups
create index if not exists idx_conversations_user on public.conversations(user_id, updated_at desc);
create index if not exists idx_messages_convo on public.messages(conversation_id, created_at asc);
create index if not exists idx_tickets_user on public.support_tickets(user_id, created_at desc);
create index if not exists idx_tickets_status on public.support_tickets(status);

-- Strict Row Level Security (RLS)
alter table public.profiles enable row level security;
alter table public.conversations enable row level security;
alter table public.messages enable row level security;
alter table public.support_tickets enable row level security;
alter table public.feedback_events enable row level security;
alter table public.knowledge_audit_logs enable row level security;

create or replace function public.is_admin()
returns boolean language sql stable security definer as $$
  select exists (
    select 1 from public.profiles
    where id = auth.uid() and role in ('admin', 'staff')
  );
$$;

-- Users see/edit only their own profile, chats, messages & tickets
create policy "profiles_self_select" on public.profiles for select using (id = auth.uid() or public.is_admin());
create policy "profiles_self_update" on public.profiles for update using (id = auth.uid()) with check (id = auth.uid());

create policy "conversations_owner_all" on public.conversations for all using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy "messages_owner_all" on public.messages for all using (user_id = auth.uid()) with check (user_id = auth.uid());

create policy "tickets_owner_select" on public.support_tickets for select using (user_id = auth.uid() or public.is_admin());
create policy "tickets_owner_insert" on public.support_tickets for insert with check (user_id = auth.uid());
create policy "tickets_staff_update" on public.support_tickets for update using (public.is_admin()) with check (public.is_admin());

create policy "feedback_insert_auth" on public.feedback_events for insert with check (auth.uid() is null or user_id = auth.uid());
create policy "feedback_admin_read" on public.feedback_events for select using (public.is_admin());

create policy "audit_admin_only" on public.knowledge_audit_logs for all using (public.is_admin()) with check (public.is_admin());
