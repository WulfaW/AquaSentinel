"""Upload readings and events to Supabase without ever blocking the camera loop.

Records go into an in-memory queue; a background thread moves them into a
small SQLite buffer and uploads them in batches through the database's
ingest() function. When the network or Supabase is down, records stay in the
buffer and are sent later, oldest first, with exponential back-off. Detection
and valve control never depend on any of this.

Standard library only, so nothing needs installing in the App Lab container.
"""

import base64
import json
import math
import queue
import sqlite3
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BATCH = 200
COMMAND_POLL_S = 5.0  # how often the board asks for dashboard commands (alarm reset)
MAX_BACKOFF_S = 300.0


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


class Telemetry:
    def __init__(
        self,
        url: str,
        key: str,
        device_name: str,
        device_key: str,
        buffer_path: Path,
        interval_s: float = 10.0,
        log=print,
    ):
        self.endpoint = url.rstrip("/") + "/rest/v1/rpc/ingest"
        self.snapshot_endpoint = url.rstrip("/") + "/rest/v1/rpc/upload_snapshot"
        self.commands_endpoint = url.rstrip("/") + "/rest/v1/rpc/fetch_commands"
        self.headers = {"apikey": key, "Content-Type": "application/json"}
        if not key.startswith("sb_"):
            # Legacy anon keys are JWTs and also go in Authorization; new publishable keys must not.
            self.headers["Authorization"] = f"Bearer {key}"
        self.device = {"device_name": device_name, "device_key": device_key}
        self.buffer_path = buffer_path
        self.interval_s = interval_s
        self.log = log
        self.inbox: queue.Queue = queue.Queue()
        self.uploaded = 0
        self.last_error: str | None = None
        self.snapshots_sent = 0
        # Only the newest camera snapshot is kept, in memory: an old picture is worthless.
        self._snapshot: dict | None = None
        self._snapshot_lock = threading.Lock()
        self._commands: queue.Queue = queue.Queue()  # from the dashboard, for the camera loop
        self._command_error: str | None = None
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, name="telemetry", daemon=True)
        self._thread.start()

    # --- called from the camera loop: never blocks ---------------------------

    def reading(self, **fields) -> None:
        # JSON has no NaN: send "no value" instead.
        clean = {k: None if isinstance(v, float) and math.isnan(v) else v for k, v in fields.items()}
        self.inbox.put(("reading", {"ts": utc_now(), **clean}))

    def event(self, type_: str, detail: str = "", ts: str | None = None) -> None:
        self.inbox.put(("event", {"ts": ts or utc_now(), "type": type_, "detail": detail}))

    def snapshot(self, jpeg: bytes) -> None:
        """Queue a camera image; replaces any image not sent yet."""
        with self._snapshot_lock:
            self._snapshot = {"ts": utc_now(), "jpeg": base64.b64encode(jpeg).decode("ascii")}

    def commands(self) -> list[dict]:
        """Commands the dashboard sent (e.g. an alarm reset) since the last call; never blocks."""
        out = []
        while True:
            try:
                out.append(self._commands.get_nowait())
            except queue.Empty:
                return out

    def close(self, timeout: float = 5.0) -> None:
        """Try one last upload, then stop."""
        self._stop.set()
        self._thread.join(timeout)

    # --- background thread -----------------------------------------------------

    def _run(self) -> None:
        db = sqlite3.connect(self.buffer_path)
        db.execute("create table if not exists outbox (id integer primary key, kind text, payload text)")
        db.commit()
        backoff = self.interval_s
        next_try = 0.0
        next_poll = 0.0
        while True:
            stopping = self._stop.wait(0.5)
            self._drain_inbox(db)
            if time.monotonic() >= next_poll and not stopping:
                next_poll = time.monotonic() + COMMAND_POLL_S
                self._poll_commands()
            if time.monotonic() >= next_try or stopping:
                ok = self._upload_all(db) and self._upload_snapshot()
                if ok:
                    backoff = self.interval_s
                else:
                    backoff = min(backoff * 2, MAX_BACKOFF_S)
                next_try = time.monotonic() + backoff
            if stopping:
                break
        db.close()

    def _drain_inbox(self, db) -> None:
        rows = []
        while True:
            try:
                kind, payload = self.inbox.get_nowait()
            except queue.Empty:
                break
            rows.append((kind, json.dumps(payload)))
        if rows:
            db.executemany("insert into outbox (kind, payload) values (?, ?)", rows)
            db.commit()

    def _upload_all(self, db) -> bool:
        while True:
            batch = db.execute("select id, kind, payload from outbox order by id limit ?", (BATCH,)).fetchall()
            if not batch:
                return True
            body = {**self.device, "readings": [], "events": []}
            for _, kind, payload in batch:
                body["readings" if kind == "reading" else "events"].append(json.loads(payload))
            try:
                self._post(body)
            except urllib.error.HTTPError as err:
                message = self._describe(err)
                if err.code == 400:
                    # The data itself was rejected; retrying can never succeed and would
                    # block everything queued behind it.
                    db.execute("delete from outbox where id <= ?", (batch[-1][0],))
                    db.commit()
                    self.log(f"telemetry: dropped {len(batch)} records the server rejected: {message}")
                    continue
                return self._failed(db, message)
            except Exception as err:  # network down, Supabase paused, timeout, ...
                return self._failed(db, self._describe(err))
            db.execute("delete from outbox where id <= ?", (batch[-1][0],))
            db.commit()
            self.uploaded += len(batch)
            if self.last_error:
                self.log("telemetry: upload working again")
                self.last_error = None

    def _failed(self, db, message: str) -> bool:
        """Keep the records for a later attempt; log only when the error changes."""
        if message != self.last_error:
            self.log(f"telemetry: upload failed, keeping {self._pending(db)} records: {message}")
        self.last_error = message
        return False

    def _upload_snapshot(self) -> bool:
        with self._snapshot_lock:
            pending = self._snapshot
        if pending is None:
            return True
        try:
            self._post({**self.device, **pending}, self.snapshot_endpoint)
        except Exception as err:
            return self._failed_snapshot(self._describe(err))
        with self._snapshot_lock:
            if self._snapshot is pending:  # not replaced by a newer one meanwhile
                self._snapshot = None
        self.snapshots_sent += 1
        return True

    def _poll_commands(self) -> None:
        try:
            commands = self._post(self.device, self.commands_endpoint) or []
        except Exception as err:
            message = self._describe(err)
            if message != self._command_error:
                self.log(f"telemetry: could not fetch dashboard commands: {message}")
            self._command_error = message
            return
        self._command_error = None
        for command in commands:
            self._commands.put(command)

    def _failed_snapshot(self, message: str) -> bool:
        if message != self.last_error:
            self.log(f"telemetry: snapshot upload failed: {message}")
        self.last_error = message
        return False

    def _post(self, body: dict, endpoint: str | None = None):
        request = urllib.request.Request(
            endpoint or self.endpoint, data=json.dumps(body).encode(), headers=self.headers, method="POST")
        with urllib.request.urlopen(request, timeout=15) as response:
            raw = response.read()
        try:
            return json.loads(raw) if raw else None
        except ValueError:
            return None

    @staticmethod
    def _describe(err: Exception) -> str:
        if isinstance(err, urllib.error.HTTPError):
            try:
                detail = json.loads(err.read().decode()).get("message", "")
            except Exception:
                detail = ""
            return f"HTTP {err.code} {detail}".strip()
        return str(getattr(err, "reason", err))

    @staticmethod
    def _pending(db) -> int:
        return db.execute("select count(*) from outbox").fetchone()[0]
