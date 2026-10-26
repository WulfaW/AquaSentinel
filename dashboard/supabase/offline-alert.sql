-- AquaSentinel: Telegram alert when a device stops sending data.
--
-- The board sends its own Telegram alerts, but it can't report that it has lost
-- power or internet. This runs inside Supabase instead: every minute it checks
-- each device's last upload and messages the team chat when a device has been
-- silent for 5 minutes, and again when it's back.
--
-- Run this AFTER schema.sql, once the Telegram bot exists and two Vault secrets
-- are set (Project Settings -> Vault, or Integrations -> Vault):
--   telegram_bot_token   the bot token from @BotFather
--   telegram_chat_id     the team group's chat id (e.g. -100123...)
-- Without them the check still runs and keeps track of the state, but sends nothing.
-- Safe to run again after changes.

-- Last known state per device, so each change is reported once.
-- Not visible through the API (no grants, no policies).
create table if not exists public.device_watch (
  device_id   uuid primary key references public.devices (id) on delete cascade,
  offline       boolean not null,
  silent_since  timestamptz,  -- last upload before going offline
  changed_at    timestamptz not null default now()
);
alter table public.device_watch enable row level security;
revoke all on public.device_watch from anon, authenticated;

-- The message text, Turkish first (the team chat), then English. Times in Istanbul time.
create or replace function public.offline_message(
  device_name text, device_location text, offline boolean, last_seen timestamptz, silent_since timestamptz
)
returns text
language sql
immutable
set search_path = ''
as $$
  select case
    when offline then
      '📡 ' || device_name || coalesce(' (' || device_location || ')', '') || E'\n' ||
      'TR: Cihazdan ' || to_char(last_seen at time zone 'Europe/Istanbul', 'HH24:MI') ||
      ' (TSİ) beri veri gelmiyor. Gücü ve interneti kontrol edin. Güç kesildiyse vana kapalıdır; ' ||
      'yalnızca internet koptuysa cihaz suyu kendi başına korumaya devam eder.' || E'\n' ||
      'EN: No data from the device since ' || to_char(last_seen at time zone 'Europe/Istanbul', 'HH24:MI') ||
      ' (Istanbul time). Check power and internet. If it lost power, the valve is closed; ' ||
      'if only the internet is down, the device keeps protecting the water on its own.'
    else
      '✅ ' || device_name || coalesce(' (' || device_location || ')', '') || E'\n' ||
      'TR: Cihaz tekrar veri gönderiyor (' || greatest(1, round(extract(epoch from (last_seen - silent_since)) / 60))::int ||
      ' dk kesinti). Arada biriken ölçümler de yükleniyor.' || E'\n' ||
      'EN: The device is sending data again (' || greatest(1, round(extract(epoch from (last_seen - silent_since)) / 60))::int ||
      ' min gap). Readings buffered on the board are uploaded too.'
  end;
$$;
revoke all on function public.offline_message(text, text, boolean, timestamptz, timestamptz) from public, anon, authenticated;

-- Called every minute by pg_cron (below). Returns the number of messages sent.
create or replace function public.check_devices_offline(silence interval default interval '5 minutes')
returns integer
language plpgsql
security definer
set search_path = ''
as $$
declare
  d record;
  is_offline boolean;
  previous public.device_watch;
  token text;
  chat text;
  sent integer := 0;
begin
  select decrypted_secret into token from vault.decrypted_secrets where name = 'telegram_bot_token';
  select decrypted_secret into chat from vault.decrypted_secrets where name = 'telegram_chat_id';

  for d in select id, name, location, last_seen from public.devices where last_seen is not null loop
    is_offline := d.last_seen < now() - silence;

    select * into previous from public.device_watch where device_id = d.id;
    if not found then
      -- First time this device is checked: its current state is not news.
      insert into public.device_watch (device_id, offline, silent_since)
      values (d.id, is_offline, case when is_offline then d.last_seen end);
      continue;
    end if;
    if previous.offline = is_offline then
      continue;
    end if;

    update public.device_watch
    set offline = is_offline, silent_since = case when is_offline then d.last_seen end, changed_at = now()
    where device_id = d.id;
    if token is null or chat is null then
      raise notice 'device % is now %, but the Telegram secrets are not set', d.name,
        case when is_offline then 'offline' else 'online' end;
      continue;
    end if;
    perform net.http_post(
      url := 'https://api.telegram.org/bot' || token || '/sendMessage',
      body := jsonb_build_object(
        'chat_id', chat,
        'text', public.offline_message(d.name, d.location, is_offline, d.last_seen, previous.silent_since)
      )
    );
    sent := sent + 1;
  end loop;
  return sent;
end;
$$;
-- Only the scheduler (as postgres) runs it: from the API it could be used to spam the chat.
revoke all on function public.check_devices_offline(interval) from public, anon, authenticated;

-- ---------------------------------------------------------------------------
-- Schedule (Supabase only; the SQL checks stop before this line)
-- ---------------------------------------------------------------------------
create extension if not exists pg_cron with schema pg_catalog;
create extension if not exists pg_net with schema extensions;
-- Same job name again just updates the schedule.
select cron.schedule('aquasentinel-offline-check', '* * * * *', 'select public.check_devices_offline()');
