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

const reading = (state, speed) => ({ ts: new Date().toISOString(), window_s: 10, fps: 18.2, n_detected: 12,
  n_tracks: 11, speed, unit: "mm", active_fraction: 0.8, mean_y: 0.5, temp_c: null, speed_baseline: 3.3,
  speed_sigma: 0.17, state, score: 0.4,
  reason: "", mcu_state: "NORMAL" });

const res = await db.query(`select public.ingest($1, $2, $3::jsonb, $4::jsonb) as n`,
  ["lab-1", "s3cret", JSON.stringify([reading("NORMAL", 3.2), reading("NORMAL", null)]),
   JSON.stringify([{ ts: new Date().toISOString(), type: "START", detail: "test" }])]);
ok(res.rows[0].n === 2, "ingest() with the right key inserts readings (incl. a null speed)");

const rows = await db.query(`select count(*)::int as n from public.readings`);
ok(rows.rows[0].n === 2, "anon can read readings");
const base = await db.query(`select speed_baseline, speed_sigma from public.readings limit 1`);
ok(Math.abs(base.rows[0].speed_baseline - 3.3) < 1e-6 && Math.abs(base.rows[0].speed_sigma - 0.17) < 1e-6,
   "ingest() stores the detector baseline (speed_baseline, speed_sigma)");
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

await db.exec("reset role");
console.log(failures ? `\n${failures} FAILED` : "\nall checks passed");
process.exit(failures ? 1 : 0);
