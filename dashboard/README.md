# Dashboard

Live web dashboard for AquaSentinel: detector state, valve controller state, swimming speed, activity and evidence score over time, and an event log. Next.js + Supabase. It's read-only and public by design, so the jury can open it.

Without Supabase settings it runs in **demo mode** with simulated data.

| English (light) | Türkçe (dark) |
|---|---|
| ![Dashboard in demo mode, English](screenshot-demo.jpg) | ![Dashboard in demo mode, Turkish](screenshot-demo-tr.jpg) |

**Alerts:** the 🔔 button turns on browser notifications for new warnings, alarms and fail-safe events while the page is open. For alerts when nobody has the page open, the board sends Telegram messages (see [app/README.md](../app/README.md#telegram-alerts)).

**Language:** Turkish or English, from the TR/EN switch (remembered per browser), a link with `?lang=tr` or `?lang=en` (handy for the jury), or else the browser's language. All texts are in [`lib/i18n.tsx`](lib/i18n.tsx), English and Turkish side by side; add a string to both.

## How data flows

```mermaid
flowchart LR
    APP["UNO Q app (main.py)"] -->|"ingest() every 10 s,<br/>buffered when offline"| DB[(Supabase Postgres)]
    DB -->|"select + realtime"| WEB[Next.js dashboard]
```

- The board calls the database function `ingest(device_name, device_key, readings, events)` with the project's **publishable** key and a **per-device secret**. Only a SHA-256 hash of the secret is stored.
- The dashboard reads `readings`, `events` and `devices` with the publishable key, and gets new rows live through Supabase Realtime.
- No one can write tables directly; the publishable key can only read, plus call `ingest()` and `upload_snapshot()`.
- **Camera:** every 30 s the board sends a small annotated JPEG (~15–40 KB) through `upload_snapshot()`, which checks the same device secret. Only the newest image per device is kept (`snapshots` table), so storage doesn't grow. The dashboard polls it every 20 s.

Schema, security rules and realtime setup: [`supabase/schema.sql`](supabase/schema.sql).

## One-time setup

### 1. Supabase project

1. Create a free project at [supabase.com](https://supabase.com) (region **Frankfurt / eu-central-1**).
2. **SQL Editor → New query**: paste all of [`supabase/schema.sql`](supabase/schema.sql) and **Run**. It's safe to run again after changes.
3. **Register the board.** Generate a long random secret:

   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

   Then in a new SQL query (replace the secret):

   ```sql
   insert into public.devices (name, location, key_hash)
   values ('lab-1', 'Lab, Istanbul',
           encode(extensions.digest('PASTE-THE-SECRET-HERE', 'sha256'), 'hex'));
   ```

4. From **Project Settings → API** note the **Project URL** and the **publishable key** (`sb_publishable_…`, or the legacy `anon` key). **Never use the secret / service_role key anywhere in this project.**

### 2. Board

In the app's `data/config.json` on the UNO Q (created on first start; see [app/README.md](../app/README.md)):

```json
"supabase_url": "https://YOUR-PROJECT-REF.supabase.co",
"supabase_key": "sb_publishable_…",
"device_name": "lab-1",
"device_key": "THE-SECRET-FROM-STEP-3"
```

Restart the app. The log should say `uploading to … as lab-1`. Upload problems are logged once and the data waits in `data/outbox.db` until it can be sent.

### 3. Dashboard

```bash
cd dashboard
```

```bash
npm install
```

Copy `.env.example` to `.env.local` and fill in the Project URL and publishable key, then:

```bash
npm run dev
```

Open http://localhost:3000.

### 4. Publish (later)

Deploy to Vercel (free): import the GitHub repo, set **Root Directory** to `dashboard`, and add the two `NEXT_PUBLIC_…` variables. The repo is owned by WulfaW, so that account has to authorise Vercel's GitHub app, or the deploy can be done from the CLI (`npx vercel`).

> **Free-tier note:** Supabase pauses projects after about a week with no activity. While the board uploads, that's not an issue. Keep it active through the evaluation period (30 Dec – Jan).

## Checks

```bash
npm run test:sql
```

Runs `schema.sql` on PGlite (Postgres in Node) set up like Supabase and checks the security model (16 checks):
- the public key can read readings, events and devices, but not the key hash, and can't insert, update or delete
- `ingest()` accepts the right key and rejects a wrong key, an unknown device, invalid data and oversized batches
- the tables are in the realtime publication
- the schema can be run twice

```bash
npm run build
```

Type check and production build.

## Not yet

- **Remote reset button.** Resetting the alarm from the dashboard needs a team login, so the public page can't reopen a valve. Planned next; until then, use the button on the device.
- Temperature is shown once the MCU reads the DS18B20.
