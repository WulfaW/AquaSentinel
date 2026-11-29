# Dashboard

Live web dashboard for AquaSentinel: detector state, valve controller state, swimming speed, activity and evidence score over time, and an event log. Next.js + Supabase. It's public and read-only by design, so the jury can open it. Team members can sign in to reset an alarm.

Without Supabase settings it runs in **demo mode** with simulated data.

| English (light) | Türkçe (dark) |
|---|---|
| ![Dashboard in demo mode, English](screenshot-demo.jpg) | ![Dashboard in demo mode, Turkish](screenshot-demo-tr.jpg) |

**Alerts:** the 🔔 button turns on browser notifications for new warnings, alarms and fail-safe events while the page is open. For alerts when nobody has the page open, the board sends Telegram messages (see [app/README.md](../app/README.md#telegram-alerts)), and Supabase sends one if the board goes silent ([offline alert](#5-offline-alert-after-the-telegram-bot)).

**Language:** Turkish or English, from the TR/EN switch (remembered per browser), a link with `?lang=tr` or `?lang=en` (handy for the jury), or else the browser's language. All texts are in [`lib/i18n.tsx`](lib/i18n.tsx), English and Turkish side by side; add a string to both.

## How data flows

```mermaid
flowchart LR
    APP["UNO Q app (main.py)"] -->|"ingest() every 10 s,<br/>buffered when offline"| DB[(Supabase Postgres)]
    DB -->|"select + realtime"| WEB[Next.js dashboard]
```

- The board calls the database function `ingest(device_name, device_key, readings, events)` with the project's **publishable** key and a **per-device secret**. Only a SHA-256 hash of the secret is stored.
- The dashboard reads `readings`, `events` and `devices` with the publishable key, and gets new rows live through Supabase Realtime.
- No one can write tables directly; the publishable key can only read, plus call `ingest()`, `upload_snapshot()` and `fetch_commands()` (all three check the device secret).
- **Alarm reset:** a signed-in team member calls `request_reset(device)`; the board picks it up with `fetch_commands()` (see [Team login](#team-login-alarm-reset)).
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
5. **Keep the database small.** In a new SQL query, paste all of [`supabase/retention.sql`](supabase/retention.sql) and **Run**.
   - Every night at 03:30 (Istanbul time) it thins out readings older than 30 days to one per 10 minutes.
   - WARNING and ALARM readings are always kept, and events are never deleted.
   - Without it, a reading every 10 s adds 2–3 MB a day, so the free plan's 500 MB would last about half a year.
   - To check the size: `select pg_size_pretty(pg_database_size(current_database()));`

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

### 4. Team login (alarm reset)

The **🔑 Team login** button lets team members leave a reset request on the dashboard, e.g. after changing the sample; the valve itself opens only with the reset button on the device. Visitors don't need an account and never see the reset button.

1. **Authentication → Sign In / Providers**: keep **Email** on. Turn **off "Allow new users to sign up"**, so only accounts you create exist.
2. **Authentication → Users → Add user → Create new user** for each team member: e-mail, a password, and tick **Auto Confirm User**.
3. **SQL Editor**, once per member:

   ```sql
   insert into public.team_members (email) values (lower('member@example.com'));
   ```

How it's protected:
- `request_reset()` checks the signed-in user's e-mail against `team_members` in the database. Hiding the button is only for clarity; a visitor or a signed-in stranger is refused by the database.
- The team list itself can't be read through the API.
- Repeated clicks don't queue more resets. A reset the board didn't pick up within 10 minutes expires.
- A dashboard reset never opens the valve. The board logs who asked (`REMOTE_RESET`) and acknowledges it (`REMOTE_RESET_ACK`); the valve reopens only when someone presses the reset button on the device (the MCU then goes `NORMAL`).
- Passwords are handled by Supabase Auth; the dashboard never sees more than the login session in the browser.

### 5. Offline alert (after the Telegram bot)

The board sends its own Telegram alerts, but if it loses power or internet it can't say so. [`supabase/offline-alert.sql`](supabase/offline-alert.sql) checks every minute, inside Supabase, when each device last uploaded. After **5 minutes of silence** it messages the team chat, and once more when data comes back, with the length of the gap. Each message is in Turkish and English.

1. Create the Telegram bot and get the group's chat id ([app/README.md](../app/README.md#telegram-alerts), steps 1–3).
2. **Project Settings → Vault** (or **Integrations → Vault**) → **Add new secret**, twice:
   - name `telegram_bot_token`, value: the bot token
   - name `telegram_chat_id`, value: the chat id, e.g. `-100…`

   Type them in yourself. Don't put them into a SQL query, and don't paste them into chat.
3. **SQL Editor**: paste all of [`supabase/offline-alert.sql`](supabase/offline-alert.sql) and **Run**. It turns on the `pg_cron` and `pg_net` extensions and schedules the check every minute. It's safe to run again.

Notes:
- The first check after setup reports nothing. A device that's already offline then is only announced when it comes back.
- Only the scheduler can run the check. Visitors can't trigger it through the API (that could spam the chat), and they can't see its state.
- To pause it: `select cron.unschedule('aquasentinel-offline-check');`. Running the file again turns it back on.

### 6. Publish (later)

Deploy to Vercel (free): import the GitHub repo, set **Root Directory** to `dashboard`, and add the two `NEXT_PUBLIC_…` variables. The repo is owned by WulfaW, so that account has to authorise Vercel's GitHub app, or the deploy can be done from the CLI (`npx vercel`).

> **Free-tier note:** Supabase pauses projects after about a week with no activity. While the board uploads, that's not an issue. Keep it active through the evaluation period (30 Dec – Jan).

## Checks

```bash
npm run test:sql
```

Runs `schema.sql`, `offline-alert.sql` and `retention.sql` on PGlite (Postgres in Node) set up like Supabase and checks the security model, the offline alert and the clean-up (55 checks):
- the public key can read readings, events and devices, but not the key hash, and can't insert, update or delete
- `ingest()` accepts the right key and rejects a wrong key, an unknown device, invalid data and oversized batches
- only a signed-in team member can request a reset; visitors and strangers can't, and can't read the team list or the commands
- the board fetches a reset only with its key, only once, and not after 10 minutes
- the offline alert fires once after 5 minutes of silence and once when data is back, says nothing about the state at setup or without the Telegram secrets, and can't be triggered or read through the API (Vault and `pg_net` are replaced by stand-ins that record the message)
- the clean-up keeps the last 30 days whole and one older reading per 10 minutes per device, keeps every old ALARM reading, removes nothing on a second run, and can't be run through the API
- the tables are in the realtime publication
- the schema can be run twice

```bash
npm run build
```

Type check and production build.

## Not yet

- Temperature is shown once the MCU reads the DS18B20.
