"""Telegram notifier against a local stand-in for the Telegram Bot API."""

import json
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from aquasentinel import notify
from aquasentinel.notify import TelegramNotifier

JPEG = bytes([0xFF, 0xD8, 0xFF, 0xE0]) + b"fake image"


class FakeTelegram:
    """Accepts POST /bot<token>/sendMessage and /sendPhoto; can fail the first N requests."""

    def __init__(self):
        self.calls = []  # (method, text or caption, raw body)
        self.fail_first = 0
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                raw = self.rfile.read(int(self.headers["Content-Length"]))
                if outer.fail_first > 0:
                    outer.fail_first -= 1
                    self.send_response(502)
                    self.end_headers()
                    return
                method = self.path.rsplit("/", 1)[-1]
                if method == "sendMessage":
                    body = json.loads(raw)
                    outer.calls.append((method, body["text"], raw))
                else:
                    caption = raw.split(b'name="caption"\r\n\r\n', 1)[1].split(b"\r\n--", 1)[0].decode()
                    outer.calls.append((method, caption, raw))
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"ok": true}')

            def log_message(self, *args):
                pass

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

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
def telegram():
    t = FakeTelegram()
    yield t
    t.close()


def make(telegram, **kw):
    return TelegramNotifier("TOKEN", "-100123", device="lab-1", api=telegram.url, log=lambda m: None, **kw)


def test_turkish_warning_text_names_reason_and_device(telegram):
    n = make(telegram, lang="tr")
    n.notify("WARNING", "speed down")
    assert wait_for(lambda: telegram.calls)
    n.close()
    method, text, raw = telegram.calls[0]
    assert method == "sendMessage"
    assert "Uyarı" in text and "yüzme hızı düştü" in text and "lab-1" in text
    assert json.loads(raw)["chat_id"] == "-100123"


def test_alarm_with_photo_uses_sendphoto(telegram):
    n = make(telegram, lang="en")
    n.notify("ALARM", "speed down", photo=JPEG)
    assert wait_for(lambda: telegram.calls)
    n.close()
    method, caption, raw = telegram.calls[0]
    assert method == "sendPhoto"
    assert "TOXICITY ALARM" in caption and "speed down" in caption
    assert JPEG in raw and b'name="chat_id"\r\n\r\n-100123' in raw


def test_repeated_warnings_are_throttled(telegram):
    n = make(telegram, warning_gap_s=600)
    for _ in range(3):
        n.notify("WARNING", "speed down")
    n.notify("ALARM", "speed down")  # alarms are never throttled
    assert wait_for(lambda: len(telegram.calls) == 2)
    time.sleep(0.3)
    n.close()
    assert len(telegram.calls) == 2


def test_failed_send_is_retried(telegram, monkeypatch):
    monkeypatch.setattr(notify, "RETRY_DELAYS_S", (0.1, 0.1, 0.1))
    telegram.fail_first = 2
    n = make(telegram)
    n.notify("FAILSAFE")
    assert wait_for(lambda: telegram.calls)
    n.close()
    assert n.sent == 1
