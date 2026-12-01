-- AquaSentinel database: run once in Supabase → SQL Editor → New query → Run.
--
-- Security model
--   * Anyone with the public URL + publishable key can READ readings and events
--     (the dashboard is a public demo) and the device list without its key hash.
--   * Nobody can write tables directly. The board writes only through ingest(),
--     which checks a per-device secret. Only a SHA-256 hash of the secret is stored.
--   * Devices are registered by hand in the SQL Editor (see the end of this file).

create extension if not exists pgcrypto with schema extensions;

-- ---------------------------------------------------------------------------
-- Tables
-- ---------------------------------------------------------------------------

create table if not exists public.devices (
  id          uuid primary key default gen_random_uuid(),
  name        text not null unique,
  location    text,
  key_hash    text not null,  -- sha256(device secret), hex
  created_at  timestamptz not null default now(),
  last_seen   timestamptz
);

-- One row per metrics window (default every 10 s).
create table if not exists public.readings (
  id               bigint generated always as identity primary key,
  device_id        uuid not null references public.devices (id) on delete cascade,
  ts               timestamptz not null,  -- end of the window
  window_s         real,
  fps              real,
  n_detected       real,
  n_tracks         integer,
  speed            real,                  -- in `unit` per second
  unit             text not null default 'mm' check (unit in ('mm', 'px')),
  active_fraction  real,
  mean_y           real,
  temp_c           real,
  speed_baseline   real,                  -- detector's learned normal speed (median), null while learning
  speed_sigma      real,                  -- its robust standard deviation
  state            text not null check (state in ('LEARNING', 'NORMAL', 'WARNING', 'ALARM', 'NO_DATA')),
  score            real,
  reason           text,
  mcu_state        text
);
create index if not exists readings_device_ts on public.readings (device_id, ts desc);
-- Columns added after the first version; harmless on a fresh database.
alter table public.readings add column if not exists speed_baseline real;
alter table public.readings add column if not exists speed_sigma real;
-- Detector thresholds in use (config.json on the board), so the dashboard draws the right lines.
alter table public.readings add column if not exists h_warning real;
alter table public.readings add column if not exists h_alarm real;
-- When the server received the row. `ts` is the board's clock; readings buffered during an
-- outage arrive late, and this tells them apart from live ones (and shows board clock errors).
-- Older rows stay null (unknown): adding the column with a default would stamp them all with today.
alter table public.readings add column if not exists received_at timestamptz;
alter table public.readings alter column received_at set default now();

-- State changes and actions: detector state, MCU state, alarm sent, app start, ...
create table if not exists public.events (
  id         bigint generated always as identity primary key,
  device_id  uuid not null references public.devices (id) on delete cascade,
  ts         timestamptz not null,
  type       text not null,
  detail     text
);
create index if not exists events_device_ts on public.events (device_id, ts desc);

-- No duplicates when the board re-sends a batch: if the server stored it but the reply was lost
-- (timeout), the board keeps the batch and sends it again. ingest() skips rows it already has.
-- Exact copies already stored are removed first (keeping the oldest), so the index can be built.
delete from public.readings a using public.readings b
where a.device_id = b.device_id and a.ts = b.ts and a.id > b.id;
delete from public.events a using public.events b
where a.device_id = b.device_id and a.ts = b.ts and a.type = b.type and a.id > b.id;
create unique index if not exists readings_device_ts_unique on public.readings (device_id, ts);
create unique index if not exists events_device_ts_type_unique on public.events (device_id, ts, type);

-- ---------------------------------------------------------------------------
-- Access: public read, no direct writes
-- ---------------------------------------------------------------------------

alter table public.devices  enable row level security;
alter table public.readings enable row level security;
alter table public.events   enable row level security;

drop policy if exists "public read" on public.devices;
drop policy if exists "public read" on public.readings;
drop policy if exists "public read" on public.events;
create policy "public read" on public.devices  for select to anon, authenticated using (true);
create policy "public read" on public.readings for select to anon, authenticated using (true);
create policy "public read" on public.events   for select to anon, authenticated using (true);

-- Row security can't hide a column, so key_hash is hidden with column privileges.
revoke all on public.devices, public.readings, public.events from anon, authenticated;
grant select (id, name, location, created_at, last_seen) on public.devices to anon, authenticated;
grant select on public.readings, public.events to anon, authenticated;

-- ---------------------------------------------------------------------------
-- Ingest: the only way in
-- ---------------------------------------------------------------------------

create or replace function public.ingest(
  device_name text,
  device_key  text,
  readings    jsonb default '[]'::jsonb,
  events      jsonb default '[]'::jsonb
) returns integer
language plpgsql
security definer
set search_path = ''
as $$
declare
  dev uuid;
  n   integer;
begin
  if jsonb_array_length(readings) > 500 or jsonb_array_length(events) > 500 then
    raise exception 'batch too large (max 500 readings and 500 events)';
  end if;

  select id into dev
  from public.devices
  where name = device_name
    and key_hash = encode(extensions.digest(device_key, 'sha256'), 'hex');
  if dev is null then
    raise exception 'unknown device or wrong key' using errcode = '28000';
  end if;

  insert into public.readings (device_id, ts, window_s, fps, n_detected, n_tracks, speed, unit,
                               active_fraction, mean_y, temp_c, speed_baseline, speed_sigma,
                               h_warning, h_alarm, state, score, reason, mcu_state)
  select dev, r.ts, r.window_s, r.fps, r.n_detected, r.n_tracks, r.speed, coalesce(r.unit, 'mm'),
         r.active_fraction, r.mean_y, r.temp_c, r.speed_baseline, r.speed_sigma,
         r.h_warning, r.h_alarm, r.state, r.score, r.reason, r.mcu_state
  from jsonb_to_recordset(readings) as r (
    ts timestamptz, window_s real, fps real, n_detected real, n_tracks integer, speed real, unit text,
    active_fraction real, mean_y real, temp_c real, speed_baseline real, speed_sigma real,
    h_warning real, h_alarm real, state text, score real, reason text, mcu_state text
  )
  on conflict (device_id, ts) do nothing;  -- a re-sent batch
  get diagnostics n = row_count;

  insert into public.events (device_id, ts, type, detail)
  select dev, e.ts, e.type, e.detail
  from jsonb_to_recordset(events) as e (ts timestamptz, type text, detail text)
  on conflict (device_id, ts, type) do nothing;

  update public.devices set last_seen = now() where id = dev;
  return n;
end;
$$;

revoke all on function public.ingest(text, text, jsonb, jsonb) from public, anon, authenticated;
grant execute on function public.ingest(text, text, jsonb, jsonb) to anon, authenticated;

-- ---------------------------------------------------------------------------
-- Camera snapshot: only the latest image per device, written through a checked function
-- ---------------------------------------------------------------------------

create table if not exists public.snapshots (
  device_id  uuid primary key references public.devices (id) on delete cascade,
  ts         timestamptz not null,
  jpeg       text not null  -- base64-encoded JPEG, small (~40 KB)
);

alter table public.snapshots enable row level security;
drop policy if exists "public read" on public.snapshots;
create policy "public read" on public.snapshots for select to anon, authenticated using (true);
revoke all on public.snapshots from anon, authenticated;
grant select on public.snapshots to anon, authenticated;

create or replace function public.upload_snapshot(
  device_name text,
  device_key  text,
  jpeg        text,
  ts          timestamptz default now()
) returns void
language plpgsql
security definer
set search_path = ''
as $$
declare
  dev uuid;
begin
  if length(jpeg) > 400000 then
    raise exception 'snapshot too large (max 400000 base64 characters)';
  end if;
  select id into dev
  from public.devices
  where name = device_name
    and key_hash = encode(extensions.digest(device_key, 'sha256'), 'hex');
  if dev is null then
    raise exception 'unknown device or wrong key' using errcode = '28000';
  end if;
  insert into public.snapshots (device_id, ts, jpeg) values (dev, upload_snapshot.ts, upload_snapshot.jpeg)
  on conflict (device_id) do update set ts = excluded.ts, jpeg = excluded.jpeg;
end;
$$;

revoke all on function public.upload_snapshot(text, text, text, timestamptz) from public, anon, authenticated;
grant execute on function public.upload_snapshot(text, text, text, timestamptz) to anon, authenticated;

-- ---------------------------------------------------------------------------
-- Remote alarm reset: team members only
-- ---------------------------------------------------------------------------
--
-- A signed-in team member asks for a reset with request_reset(); the board picks it
-- up with fetch_commands() (device secret), logs and acknowledges it. It does NOT open
-- the valve: only the physical reset button on the device does. Commands expire after 10 minutes.

-- Who may reset: e-mail addresses of team members' Supabase Auth accounts.
-- Not visible through the API at all (no grants, no policies).
create table if not exists public.team_members (
  email text primary key check (email = lower(email))
);
alter table public.team_members enable row level security;
revoke all on public.team_members from anon, authenticated;

create or replace function public.is_team_member()
returns boolean
language sql
stable
security definer
set search_path = ''
as $$
  select exists (
    select 1 from public.team_members
    where email = lower(coalesce(auth.jwt() ->> 'email', ''))
  );
$$;
revoke all on function public.is_team_member() from public, anon, authenticated;
grant execute on function public.is_team_member() to anon, authenticated;

create table if not exists public.commands (
  id            bigint generated always as identity primary key,
  device_id     uuid not null references public.devices (id) on delete cascade,
  type          text not null check (type in ('RESET')),
  requested_by  text not null,
  created_at    timestamptz not null default now(),
  consumed_at   timestamptz
);
alter table public.commands enable row level security;
revoke all on public.commands from anon, authenticated;
drop policy if exists "team read" on public.commands;
create policy "team read" on public.commands for select to authenticated using (public.is_team_member());
grant select on public.commands to authenticated;

create or replace function public.request_reset(device uuid)
returns bigint
language plpgsql
security definer
set search_path = ''
as $$
declare
  new_id bigint;
begin
  if not public.is_team_member() then
    raise exception 'only team members can reset the alarm' using errcode = '42501';
  end if;
  if not exists (select 1 from public.devices where id = device) then
    raise exception 'unknown device';
  end if;
  -- One pending reset per device is enough: repeated clicks don't queue more.
  select id into new_id from public.commands
  where device_id = device and type = 'RESET' and consumed_at is null
    and created_at > now() - interval '10 minutes';
  if new_id is not null then
    return new_id;
  end if;
  insert into public.commands (device_id, type, requested_by)
  values (device, 'RESET', lower(auth.jwt() ->> 'email'))
  returning id into new_id;
  return new_id;
end;
$$;
revoke all on function public.request_reset(uuid) from public, anon, authenticated;
grant execute on function public.request_reset(uuid) to authenticated;

create or replace function public.fetch_commands(device_name text, device_key text)
returns table (command_id bigint, command_type text, requested_by text, requested_at timestamptz)
language plpgsql
security definer
set search_path = ''
as $$
declare
  dev uuid;
begin
  select d.id into dev
  from public.devices d
  where d.name = device_name
    and d.key_hash = encode(extensions.digest(device_key, 'sha256'), 'hex');
  if dev is null then
    raise exception 'unknown device or wrong key' using errcode = '28000';
  end if;
  return query
    update public.commands c
    set consumed_at = now()
    where c.device_id = dev
      and c.consumed_at is null
      and c.created_at > now() - interval '10 minutes'
    returning c.id, c.type, c.requested_by, c.created_at;
end;
$$;
revoke all on function public.fetch_commands(text, text) from public, anon, authenticated;
grant execute on function public.fetch_commands(text, text) to anon, authenticated;

-- ---------------------------------------------------------------------------
-- Live updates for the dashboard
-- ---------------------------------------------------------------------------

do $$
begin
  if exists (select 1 from pg_publication where pubname = 'supabase_realtime') then
    if not exists (select 1 from pg_publication_tables
                   where pubname = 'supabase_realtime' and tablename = 'readings') then
      alter publication supabase_realtime add table public.readings;
    end if;
    if not exists (select 1 from pg_publication_tables
                   where pubname = 'supabase_realtime' and tablename = 'events') then
      alter publication supabase_realtime add table public.events;
    end if;
  end if;
end;
$$;

-- ---------------------------------------------------------------------------
-- Register a device (run separately, once per board, with your own secret)
-- ---------------------------------------------------------------------------
--
--   insert into public.devices (name, location, key_hash)
--   values ('lab-1', 'Lab, Istanbul',
--           encode(extensions.digest('PASTE-A-LONG-RANDOM-SECRET-HERE', 'sha256'), 'hex'));
--
-- Then put the same name and secret into the board's data/config.json
-- ("device_name", "device_key"). Never commit the secret.
--
-- ---------------------------------------------------------------------------
-- Let a team member reset alarms from the dashboard
-- ---------------------------------------------------------------------------
--
-- 1. Authentication -> Users -> Add user (e-mail + password, "Auto Confirm User").
-- 2. Then:
--
--   insert into public.team_members (email) values (lower('member@example.com'));
