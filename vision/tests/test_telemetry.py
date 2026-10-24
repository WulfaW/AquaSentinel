"""Telemetry uploader against a local stand-in for Supabase's ingest() endpoint."""

import base64
import json
import math
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from aquasentinel.telemetry import Telemetry


class FakeSupabase:
    """Accepts POST /rest/v1/rpc/ingest. Can be switched to fail with a given status."""

    def __init__(self):
        self.bodies, self.headers, self.snapshots = [], [], []
        self.fail_with = None  # e.g. 503, or 400 (uploads only)
        self.failed = 0  # uploads answered with fail_with
        self.pending_commands = []  # served once by fetch_commands
        self.command_polls = []  # device credentials of each poll
        self.release_commands = lambda: True  # e.g. only after the MCU went into ALARM
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                if self.path == "/rest/v1/rpc/fetch_commands":
                    outer.command_polls.append(body)
                    served = []
                    if outer.pending_commands and outer.release_commands():
                        served, outer.pending_commands = outer.pending_commands, []
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(json.dumps(served).encode())
                    return
                if outer.fail_with:
                    outer.failed += 1
                    self.send_response(outer.fail_with)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(json.dumps({"message": "simulated failure"}).encode())
                    return
                if self.path == "/rest/v1/rpc/upload_snapshot":
                    outer.snapshots.append(body)
                else:
                    assert self.path == "/rest/v1/rpc/ingest"
                    outer.bodies.append(body)
                outer.headers.append(dict(self.headers))
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b"1")

            def log_message(self, *args):
                pass

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def readings(self):
        return [r for b in self.bodies for r in b["readings"]]

    def events(self):
        return [e for b in self.bodies for e in b["events"]]

    def close(self):
        self.server.shutdown()


def wait_for(condition, timeout=10.0):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if condition():
            return True
        time.sleep(0.05)
    return False


@pytest.fixture
def server():
    s = FakeSupabase()
    yield s
    s.close()


def make(server, tmp_path, key="sb_publishable_test", interval_s=0.2):
    return Telemetry(server.url, key, "lab-1", "secret", tmp_path / "outbox.db", interval_s=interval_s,
                     log=lambda m: None)


def test_uploads_readings_and_events_with_device_credentials(server, tmp_path):
    t = make(server, tmp_path)
    t.reading(speed=3.1, unit="mm", state="NORMAL", active_fraction=float("nan"))
    t.event("ALARM", "speed down")
    assert wait_for(lambda: len(server.readings()) == 1 and len(server.events()) == 1)
    t.close()

    body = server.bodies[0]
    assert body["device_name"] == "lab-1" and body["device_key"] == "secret"
    r = server.readings()[0]
    assert r["speed"] == 3.1 and r["state"] == "NORMAL" and "ts" in r
    assert r["active_fraction"] is None  # NaN must become null, JSON has no NaN
    assert server.events()[0]["type"] == "ALARM"


def test_publishable_key_goes_only_in_apikey_header(server, tmp_path):
    t = make(server, tmp_path)
    t.event("START")
    assert wait_for(lambda: server.headers)
    t.close()
    headers = {k.lower(): v for k, v in server.headers[0].items()}
    assert headers["apikey"] == "sb_publishable_test"
    assert "authorization" not in headers


def test_legacy_jwt_key_also_goes_in_authorization(server, tmp_path):
    t = make(server, tmp_path, key="eyJhbGciOiJIUzI1NiJ9.e30.x")
    t.event("START")
    assert wait_for(lambda: server.headers)
    t.close()
    headers = {k.lower(): v for k, v in server.headers[0].items()}
    assert headers["authorization"] == "Bearer eyJhbGciOiJIUzI1NiJ9.e30.x"


def test_keeps_records_while_offline_and_sends_them_later(server, tmp_path):
    server.fail_with = 503
    t = make(server, tmp_path, interval_s=0.1)
    for i in range(5):
        t.reading(speed=float(i), state="NORMAL")
    assert wait_for(lambda: server.failed >= 1)  # an upload was really attempted and refused
    assert server.readings() == []
    server.fail_with = None
    # Back-off doubles from 0.1 s, so the retry comes within a few seconds.
    assert wait_for(lambda: len(server.readings()) == 5)
    t.close()
    assert [r["speed"] for r in server.readings()] == [0.0, 1.0, 2.0, 3.0, 4.0]  # oldest first


def test_buffer_survives_a_restart(server, tmp_path):
    server.fail_with = 503
    t = make(server, tmp_path)
    t.reading(speed=1.0, state="NORMAL")
    assert wait_for(lambda: server.failed >= 1)
    t.close()
    server.fail_with = None
    t2 = make(server, tmp_path)  # same outbox.db, e.g. after a reboot
    assert wait_for(lambda: len(server.readings()) == 1)
    t2.close()


def test_rejected_data_is_dropped_so_it_cannot_block_the_queue(server, tmp_path):
    server.fail_with = 400
    t = make(server, tmp_path)
    t.reading(speed=1.0, state="BOGUS")
    # Wait for the rejection itself; a fixed sleep raced the upload thread on slower machines.
    assert wait_for(lambda: server.failed >= 1)
    server.fail_with = None
    t.reading(speed=2.0, state="NORMAL")
    assert wait_for(lambda: len(server.readings()) == 1)
    t.close()
    assert server.readings()[0]["speed"] == 2.0
    assert not math.isnan(server.readings()[0]["speed"])


def test_only_the_newest_snapshot_is_sent(server, tmp_path):
    server.fail_with = 503
    t = make(server, tmp_path, interval_s=0.1)
    for i in range(3):
        t.snapshot(f"image {i}".encode())
    assert wait_for(lambda: server.failed >= 1)
    server.fail_with = None
    assert wait_for(lambda: len(server.snapshots) == 1)
    t.close()
    body = server.snapshots[0]
    assert base64.b64decode(body["jpeg"]) == b"image 2"
    assert body["device_name"] == "lab-1" and body["device_key"] == "secret" and "ts" in body


def test_dashboard_commands_are_polled_and_delivered_once(server, tmp_path):
    server.pending_commands = [{"command_id": 7, "command_type": "RESET", "requested_by": "member@lab.org",
                                "requested_at": "2026-10-24T10:00:00Z"}]
    t = make(server, tmp_path)
    received = []
    assert wait_for(lambda: received.extend(t.commands()) or received)
    time.sleep(0.3)
    received.extend(t.commands())
    t.close()
    assert [c["command_type"] for c in received] == ["RESET"]
    assert received[0]["requested_by"] == "member@lab.org"
    assert server.command_polls[0] == {"device_name": "lab-1", "device_key": "secret"}
