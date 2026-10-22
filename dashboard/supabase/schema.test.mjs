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

await db.exec("reset role");
console.log(failures ? `\n${failures} FAILED` : "\nall checks passed");
process.exit(failures ? 1 : 0);
