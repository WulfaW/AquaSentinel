-- AquaSentinel: keep the database small by thinning out old readings.
--
-- The board uploads a reading every 10 s (about 8,600 a day, roughly 2-3 MB).
-- Supabase's free plan has 500 MB. Once a night this keeps:
--   - every reading from the last 30 days (the dashboard shows up to 24 h; recent
--     lab tests need full detail),
--   - older than that: one reading per 10 minutes, plus every WARNING and ALARM
--     reading, so the evidence around an alarm is never thinned.
-- Events are never deleted (small, and they are the record). Reset commands older
-- than 30 days are removed.
--
-- Run this AFTER schema.sql. Safe to run again after changes.
-- Check the database size any time with:
--   select pg_size_pretty(pg_database_size(current_database()));

create or replace function public.thin_old_readings(
  keep_all interval default interval '30 days',
  bucket interval default interval '10 minutes'
)
returns integer
language plpgsql
security definer
set search_path = ''
as $$
declare
  removed integer;
begin
  with ranked as (
    select id, row_number() over (
      partition by device_id, date_bin(bucket, ts, timestamptz '2000-01-01 00:00:00+00')
      order by ts
    ) as n
    from public.readings
    where ts < now() - keep_all and state not in ('WARNING', 'ALARM')
  )
  delete from public.readings r using ranked
  where r.id = ranked.id and ranked.n > 1;
  get diagnostics removed = row_count;

  delete from public.commands where created_at < now() - keep_all;
  return removed;
end;
$$;
-- Only the scheduler (as postgres) runs it, never the API.
revoke all on function public.thin_old_readings(interval, interval) from public, anon, authenticated;

-- ---------------------------------------------------------------------------
-- Schedule (Supabase only; the SQL checks stop before this line)
-- ---------------------------------------------------------------------------
create extension if not exists pg_cron with schema pg_catalog;
-- Every night at 03:30 Istanbul time (00:30 UTC). Same job name again just updates it.
select cron.schedule('aquasentinel-thin-readings', '30 0 * * *', 'select public.thin_old_readings()');
