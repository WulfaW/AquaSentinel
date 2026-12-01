// Runs schema.sql on an in-process Postgres (PGlite) set up
// like Supabase (anon/authenticated roles, extensions schema, realtime
// publication) and checks the security model and ingest().
import { readFileSync } from "node:fs";
import { PGlite } from "@electric-sql/pglite";
import { pgcrypto } from "@electric-sql/pglite/contrib/pgcrypto";

const schemaPath = new URL("./schema.sql", import.meta.url);
const db = new PGlite({ extensions: { pgcrypto } });
let failures = 0;
const ok = (cond, msg) => { console.log(`${cond ? "PASS" : "FAIL"}  ${msg}`); if (!cond) failures++; };
const expectError = async (sql, params, msg, pattern) => {
  try { await db.query(sql, params); ok(false, `${msg} (no error)`); }
  catch (e) { ok(!pattern || pattern.test(e.message), `${msg} -> ${e.message}`); }
};

// Supabase-like environment
await db.exec(`
  create role anon nologin; create role authenticated nologin;
  create schema extensions; grant usage on schema extensions to anon, authenticated;
  -- Supabase's auth.jwt(): the signed-in user's token claims (set per test below).
  create schema auth; grant usage on schema auth to anon, authenticated;
  create function auth.jwt() returns jsonb language sql stable as
    $$ select coalesce(nullif(current_setting('request.jwt.claims', true), ''), '{}')::jsonb $$;
  grant execute on function auth.jwt() to anon, authenticated;
  create publication supabase_realtime;
  grant usage on schema public to anon, authenticated;
  -- Supabase's default: everything in public is granted to the API roles.
  alter default privileges in schema public grant all on tables to anon, authenticated;
  alter default privileges in schema public grant all on functions to anon, authenticated;
`);

const schema = readFileSync(schemaPath, "utf8");
await db.exec(schema);
await db.exec(schema); // must be safe to run twice
ok(true, "schema runs twice without errors");

await db.query(`insert into public.devices (name, location, key_hash)
                values ('lab-1', 'Lab', encode(extensions.digest('s3cret', 'sha256'), 'hex'))`);

const pub = await db.query(`select tablename from pg_publication_tables where pubname='supabase_realtime' order by 1`);
ok(JSON.stringify(pub.rows.map(r => r.tablename)) === '["events","readings"]', "readings and events are in the realtime publication");

// --- act as the public API role ---
await db.exec("set role anon");

let tick = Date.now() - 3600e3;  // one reading per 10 s window, like the board
const reading = (state, speed) => ({ ts: new Date(tick += 10_000).toISOString(), window_s: 10, fps: 18.2, n_detected: 12,
  n_tracks: 11, speed, unit: "mm", active_fraction: 0.8, mean_y: 0.5, temp_c: null, speed_baseline: 3.3,
  speed_sigma: 0.17, h_warning: 13.7, h_alarm: 24, state, score: 0.4,
  reason: "", mcu_state: "NORMAL" });

const res = await db.query(`select public.ingest($1, $2, $3::jsonb, $4::jsonb) as n`,
  ["lab-1", "s3cret", JSON.stringify([reading("NORMAL", 3.2), reading("NORMAL", null)]),
   JSON.stringify([{ ts: new Date().toISOString(), type: "START", detail: "test" }])]);
ok(res.rows[0].n === 2, "ingest() with the right key inserts readings (incl. a null speed)");

// The board re-sends a batch when the reply was lost (timeout): nothing may be stored twice.
const sentReadings = (await db.query(`select ts from public.readings order by ts`)).rows.map(r => r.ts.toISOString());
const startTs = (await db.query(`select ts from public.events`)).rows[0].ts.toISOString();
const resend = await db.query(`select public.ingest($1, $2, $3::jsonb, $4::jsonb) as n`,
  ["lab-1", "s3cret",
   JSON.stringify(sentReadings.map((ts) => ({ ...reading("NORMAL", 3.2), ts }))),
   JSON.stringify([{ ts: startTs, type: "START", detail: "test" }])]);
const counts = (await db.query(`select (select count(*)::int from public.readings) r, (select count(*)::int from public.events) e`)).rows[0];
ok(resend.rows[0].n === 0 && counts.r === 2 && counts.e === 1, "a re-sent batch stores nothing twice (readings and events)");
const recv = await db.query(`select bool_and(received_at between now() - interval '1 minute' and now()) ok from public.readings`);
ok(recv.rows[0].ok === true, "readings get the server's receive time (received_at)");

const rows = await db.query(`select count(*)::int as n from public.readings`);
ok(rows.rows[0].n === 2, "anon can read readings");
const base = await db.query(`select speed_baseline, speed_sigma from public.readings limit 1`);
ok(Math.abs(base.rows[0].speed_baseline - 3.3) < 1e-6 && Math.abs(base.rows[0].speed_sigma - 0.17) < 1e-6,
   "ingest() stores the detector baseline (speed_baseline, speed_sigma)");
const limits = await db.query(`select h_warning, h_alarm from public.readings limit 1`);
ok(Math.abs(limits.rows[0].h_warning - 13.7) < 1e-4 && limits.rows[0].h_alarm === 24,
   "ingest() stores the detector thresholds in use (h_warning, h_alarm)");
const ev = await db.query(`select type from public.events`);
ok(ev.rows.length === 1 && ev.rows[0].type === "START", "anon can read events");
const dev = await db.query(`select id, name, last_seen from public.devices`);
ok(dev.rows.length === 1 && dev.rows[0].last_seen !== null, "anon can list devices; ingest updated last_seen");

await expectError(`select key_hash from public.devices`, [], "anon cannot read key_hash", /permission denied/);
await expectError(`select * from public.devices`, [], "anon cannot select * from devices (key_hash hidden)", /permission denied/);
await expectError(`insert into public.readings (device_id, ts, state) select id, now(), 'NORMAL' from public.devices`,
  [], "anon cannot insert readings directly", /permission denied/);
await expectError(`delete from public.readings`, [], "anon cannot delete readings", /permission denied/);
await expectError(`update public.devices set name = 'x'`, [], "anon cannot update devices", /permission denied/);
await expectError(`select public.ingest('lab-1', 'wrong', '[]'::jsonb, '[]'::jsonb)`, [], "wrong device key is rejected", /wrong key/);
await expectError(`select public.ingest('nope', 's3cret', '[]'::jsonb, '[]'::jsonb)`, [], "unknown device is rejected", /unknown device/);
await expectError(`select public.ingest($1, $2, $3::jsonb, '[]'::jsonb)`,
  ["lab-1", "s3cret", JSON.stringify([reading("BOGUS", 1)])], "invalid state is rejected", /check constraint/);
const big = JSON.stringify(Array.from({ length: 501 }, () => reading("NORMAL", 1)));
await expectError(`select public.ingest($1, $2, $3::jsonb, '[]'::jsonb)`, ["lab-1", "s3cret", big],
  "batches over 500 are rejected", /batch too large/);
const after = await db.query(`select count(*)::int as n from public.readings`);
ok(after.rows[0].n === 2, "rejected calls inserted nothing");

// --- camera snapshot ---
const jpeg = Buffer.from("fake jpeg bytes").toString("base64");
await db.query(`select public.upload_snapshot('lab-1', 's3cret', $1)`, [jpeg]);
await db.query(`select public.upload_snapshot('lab-1', 's3cret', $1)`, [jpeg + "QQ=="]);
const snap = await db.query(`select jpeg from public.snapshots`);
ok(snap.rows.length === 1 && snap.rows[0].jpeg === jpeg + "QQ==", "upload_snapshot() keeps only the latest image per device");
await expectError(`select public.upload_snapshot('lab-1', 'wrong', 'AAAA')`, [], "snapshot with a wrong key is rejected", /wrong key/);
await expectError(`select public.upload_snapshot('lab-1', 's3cret', $1)`, ["A".repeat(400001)],
  "oversized snapshot is rejected", /too large/);
await expectError(`insert into public.snapshots (device_id, ts, jpeg) select id, now(), 'x' from public.devices`, [],
  "anon cannot write snapshots directly", /permission denied/);

// --- remote reset ---
await db.exec("reset role");
await db.query(`insert into public.team_members (email) values ('member@lab.org')`);
const devId = (await db.query(`select id from public.devices where name = 'lab-1'`)).rows[0].id;
const asUser = async (role, email) => {
  await db.exec("reset role");
  await db.query(`select set_config('request.jwt.claims', $1, false)`, [email ? JSON.stringify({ email }) : ""]);
  await db.exec(`set role ${role}`);
};

await asUser("anon", null);
await expectError(`select public.request_reset($1)`, [devId], "anon cannot request a reset", /permission denied/);
ok((await db.query(`select public.is_team_member() as m`)).rows[0].m === false, "anon is not a team member");

await asUser("authenticated", "stranger@example.com");
await expectError(`select public.request_reset($1)`, [devId], "a signed-in non-member cannot reset", /only team members/);
await expectError(`select * from public.team_members`, [], "the team list is not readable", /permission denied/);

await asUser("authenticated", "Member@Lab.org");
ok((await db.query(`select public.is_team_member() as m`)).rows[0].m === true, "team member recognised (case-insensitive)");
const first = (await db.query(`select public.request_reset($1) as id`, [devId])).rows[0].id;
const again = (await db.query(`select public.request_reset($1) as id`, [devId])).rows[0].id;
ok(first === again, "repeated clicks don't queue a second reset");
const seen = await db.query(`select requested_by from public.commands`);
ok(seen.rows.length === 1 && seen.rows[0].requested_by === "member@lab.org", "team member sees commands; requester recorded");

await asUser("anon", null);
await expectError(`select * from public.commands`, [], "anon cannot read commands", /permission denied/);
await expectError(`select * from public.fetch_commands('lab-1', 'wrong')`, [], "fetch with a wrong key is rejected", /wrong key/);
const got = await db.query(`select * from public.fetch_commands('lab-1', 's3cret')`);
ok(got.rows.length === 1 && got.rows[0].command_type === "RESET", "the device fetches the reset");
const twice = await db.query(`select * from public.fetch_commands('lab-1', 's3cret')`);
ok(twice.rows.length === 0, "a command is delivered only once");

await db.exec("reset role");
await db.query(`insert into public.commands (device_id, type, requested_by, created_at)
                values ($1, 'RESET', 'member@lab.org', now() - interval '11 minutes')`, [devId]);
await db.exec("set role anon");
const stale = await db.query(`select * from public.fetch_commands('lab-1', 's3cret')`);
ok(stale.rows.length === 0, "commands older than 10 minutes expire");

// --- offline alert (offline-alert.sql, up to its Supabase-only schedule section) ---
await db.exec("reset role");
await db.exec(`
  -- Stand-ins: Supabase Vault's decrypted view and pg_net's http_post (records instead of sending).
  create schema vault; create table vault.decrypted_secrets (name text primary key, decrypted_secret text);
  create schema net; create table net.calls (url text, body jsonb);
  create function net.http_post(url text, body jsonb) returns bigint language sql as
    $$ insert into net.calls values (url, body); select 1::bigint $$;
`);
const alertSql = readFileSync(new URL("./offline-alert.sql", import.meta.url), "utf8").split("-- Schedule (Supabase only")[0];
await db.exec(alertSql);
await db.exec(alertSql);
ok(true, "offline-alert.sql runs twice without errors");

const check = async () => (await db.query(`select public.check_devices_offline() as n`)).rows[0].n;
const calls = async () => (await db.query(`select url, body from net.calls`)).rows;
const seenAgo = (name, minutes) =>
  db.query(`update public.devices set last_seen = now() - make_interval(mins => $2) where name = $1`, [name, minutes]);
await db.query(`insert into public.devices (name, location, key_hash, last_seen)
                values ('lab-2', null, 'x', now() - interval '3 hours'), ('never', null, 'y', null)`);

await seenAgo("lab-1", 1);
ok(await check() === 0, "first check reports nothing (lab-1 online, lab-2 already offline: not news)");
await seenAgo("lab-1", 7);
ok(await check() === 0 && (await calls()).length === 0, "without the Telegram secrets nothing is sent");
await seenAgo("lab-1", 1);
await check(); // back online, still unsent
await db.query(`insert into vault.decrypted_secrets values ('telegram_bot_token', 'TOKEN'), ('telegram_chat_id', '-100123')`);

await seenAgo("lab-1", 4);
ok(await check() === 0, "4 minutes of silence is not offline yet");
await seenAgo("lab-1", 6);
ok(await check() === 1, "6 minutes of silence sends one alert");
let sent = await calls();
ok(sent[0].url === "https://api.telegram.org/botTOKEN/sendMessage" && sent[0].body.chat_id === "-100123",
   "alert goes to the bot's sendMessage with the team chat id");
ok(/^📡 lab-1 \(Lab\)\nTR: .*veri gelmiyor.*\nEN: No data/s.test(sent[0].body.text), "offline text names the device, Turkish then English");
ok(await check() === 0, "still offline: no repeat");
await seenAgo("lab-1", 0);
ok(await check() === 1, "data again: one back-online message");
sent = await calls();
ok(/^✅ lab-1 .*\(6 dk kesinti\).*\(6 min gap\)/s.test(sent[1].body.text), "back-online text gives the gap from the last data");
await seenAgo("lab-2", 0);
ok(await check() === 1 && /^✅ lab-2\n/.test((await calls())[2].body.text), "a device offline since the first check also reports its return");

await db.exec("set role anon");
await expectError(`select public.check_devices_offline()`, [], "the API can't trigger the check", /permission denied/);
await expectError(`select * from public.device_watch`, [], "the API can't read the watch state", /permission denied/);

// --- retention (retention.sql, up to its Supabase-only schedule section) ---
await db.exec("reset role");
const retentionSql = readFileSync(new URL("./retention.sql", import.meta.url), "utf8").split("-- Schedule (Supabase only")[0];
await db.exec(retentionSql);
await db.exec(retentionSql);
ok(true, "retention.sql runs twice without errors");

await db.exec(`delete from public.readings; delete from public.commands;`);
// 40 days ago: 20 minutes of readings every 10 s (two 10-minute buckets), two of them ALARM.
// 1 day ago: 10 minutes every 10 s. lab-2 has an old bucket of its own.
await db.query(`
  insert into public.readings (device_id, ts, state)
  select d.id, date_bin('10 minutes', now() - interval '40 days', timestamptz '2000-01-01 00:00:00+00')
               + make_interval(secs => 10 * i),
         case when i in (30, 31) then 'ALARM' else 'NORMAL' end
  from generate_series(0, 119) i, public.devices d where d.name = 'lab-1'
  union all
  select d.id, now() - interval '1 day' + make_interval(secs => 10 * i), 'NORMAL'
  from generate_series(0, 59) i, public.devices d where d.name = 'lab-1'
  union all
  select d.id, date_bin('10 minutes', now() - interval '40 days', timestamptz '2000-01-01 00:00:00+00')
               + make_interval(secs => 10 * i), 'NORMAL'
  from generate_series(0, 59) i, public.devices d where d.name = 'lab-2'`);
await db.query(`insert into public.commands (device_id, type, requested_by, created_at) values
                ($1, 'RESET', 'member@lab.org', now() - interval '40 days'),
                ($1, 'RESET', 'member@lab.org', now() - interval '1 day')`, [devId]);

const thinned = (await db.query(`select public.thin_old_readings() as n`)).rows[0].n;
const count = async (where) =>
  (await db.query(`select count(*)::int as n from public.readings r join public.devices d on d.id = r.device_id where ${where}`)).rows[0].n;
ok(thinned === (120 - 2 - 2) + (60 - 1), `old readings thinned (${thinned} removed)`);
ok(await count(`d.name = 'lab-1' and ts < now() - interval '30 days' and state = 'NORMAL'`) === 2,
   "one old reading kept per 10 minutes");
ok(await count(`d.name = 'lab-1' and state = 'ALARM'`) === 2, "old ALARM readings are all kept");
ok(await count(`d.name = 'lab-1' and ts > now() - interval '30 days'`) === 60, "the last 30 days are untouched");
ok(await count(`d.name = 'lab-2'`) === 1, "each device keeps its own readings");
ok((await db.query(`select public.thin_old_readings() as n`)).rows[0].n === 0, "running it again removes nothing");
ok((await db.query(`select count(*)::int as n from public.commands`)).rows[0].n === 1, "reset commands older than 30 days removed");

await db.exec("set role anon");
await expectError(`select public.thin_old_readings()`, [], "the API can't run the cleanup", /permission denied/);

await db.exec("reset role");

// Upgrading a database from before the unique indexes: exact copies already stored are removed.
await db.exec(`drop index public.readings_device_ts_unique; drop index public.events_device_ts_type_unique;`);
await db.exec(`insert into public.readings (device_id, ts, state)
               select device_id, ts, state from public.readings where state = 'ALARM';
               insert into public.events (device_id, ts, type)
               select device_id, ts, type from public.events limit 1;`);
await db.exec(schema);
const left = (await db.query(`select (select count(*)::int from (select 1 from public.readings group by device_id, ts having count(*) > 1) x) r,
                                     (select count(*)::int from (select 1 from public.events group by device_id, ts, type having count(*) > 1) x) e`)).rows[0];
const idx = await db.query(`select indexname from pg_indexes where schemaname = 'public' and indexdef like 'CREATE UNIQUE INDEX%'
                             and indexname in ('readings_device_ts_unique', 'events_device_ts_type_unique')`);
ok(left.r === 0 && left.e === 0 && idx.rows.length === 2, "re-running schema.sql removes old duplicates and restores the unique indexes");

console.log(failures ? `\n${failures} FAILED` : "\nall checks passed");
process.exit(failures ? 1 : 0);
