"""aquasentinel.streamcam and streamhealth: the background stream reader and the window check.

The fake-capture tests pin down the reader's rules (newest frame only, arrival times, reconnect
after a drop, no blocking). The HTTP tests run OpenCV's real FFmpeg reader against a local MJPEG
server shaped like DroidCam's /video and the ESP32-CAM's :81/stream (multipart/x-mixed-replace),
so they cover the code path the board uses. They do NOT prove anything about the real phone or
ESP32-CAM: Wi-Fi drops, their real frame rate and their camera-to-board delay need the hardware.
"""

import http.server
import io
import socketserver
import sys
import threading
import time
from pathlib import Path

import cv2
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "app" / "python"))

from aquasentinel.streamcam import StreamCamera, configure_esp32cam  # noqa: E402
from aquasentinel.streamhealth import StreamHealth  # noqa: E402


def wait_until(condition, timeout=10.0):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if condition():
            return True
        time.sleep(0.01)
    return False


class FakeCapture:
    """Hands out the frames of a shared script one read at a time; None in the script = the stream ends."""

    def __init__(self, script, gate):
        self.script, self.gate, self.released = script, gate, False

    def isOpened(self):  # noqa: N802 - OpenCV's name
        return True

    def read(self):
        self.gate.acquire()  # the test decides when the next frame "arrives"
        item = self.script.pop(0) if self.script else None
        return (item is not None), item

    def release(self):
        self.released = True


def frame(value, w=64, h=48):
    return np.full((h, w, 3), value, np.uint8)


ESP_STREAM = "http://cam:81/stream"
ESP_SETTINGS = {"hmirror": 1, "framesize": 10, "xclk": 10}


def test_esp32cam_only_changes_differing_settings_clock_first(monkeypatch):
    calls = []

    def get(url, timeout):
        calls.append(url)
        return io.BytesIO(b'{"xclk":20,"framesize":10,"hmirror":0}')

    monkeypatch.setattr("aquasentinel.streamcam.urlopen", get)
    configure_esp32cam(ESP_STREAM, ESP_SETTINGS)
    assert calls == ["http://cam/status", "http://cam/xclk?xclk=10", "http://cam/control?var=hmirror&val=1"]

    calls.clear()
    configure_esp32cam(ESP_STREAM, {"xclk": 20, "framesize": 10, "hmirror": 0})
    assert calls == ["http://cam/status"]


def test_esp32cam_skips_other_streams_and_null(monkeypatch):
    calls = []
    monkeypatch.setattr("aquasentinel.streamcam.urlopen", lambda url, timeout: calls.append(url))
    for url in ("http://phone:8080/video", "rtsp://cam:81/stream", "https://cam:81/stream",
                "http://cam:81/video", "http://cam:80/stream"):
        configure_esp32cam(url, ESP_SETTINGS)
    configure_esp32cam(ESP_STREAM, None)
    assert calls == []


def test_esp32cam_opens_after_timeout_and_restores_settings_on_reconnect(monkeypatch):
    calls = []
    script, gate = [None, frame(1)], threading.Semaphore(2)

    def get(url, timeout):
        calls.append(url)
        if len(calls) == 1:
            raise TimeoutError
        return io.BytesIO(b'{"framesize":13}')

    def open_stream(url):
        calls.append(url)
        return FakeCapture(script, gate)

    monkeypatch.setattr("aquasentinel.streamcam.urlopen", get)
    camera = StreamCamera(ESP_STREAM, esp32cam={"framesize": 10}, opener=open_stream, max_backoff_s=0.01)
    camera.start()
    try:
        assert wait_until(lambda: camera.received == 1)
        assert calls == ["http://cam/status", ESP_STREAM, "http://cam/status",
                         "http://cam/control?var=framesize&val=10", ESP_STREAM]
    finally:
        gate.release()
        camera.close()


def test_only_the_newest_frame_is_used_and_it_carries_its_arrival_time():
    script, gate = [frame(v) for v in (10, 20, 30)], threading.Semaphore(0)
    opened = []
    camera = StreamCamera("fake://", width=32, opener=lambda url: opened.append(1) or FakeCapture(script, gate))
    camera.start()
    sent = time.monotonic()
    gate.release(3)  # three frames arrive before the app looks
    assert wait_until(lambda: camera.received == 3)
    before = time.monotonic()
    got = camera.capture()
    assert got.shape == (24, 32, 3) and got[0, 0, 0] == 30  # the newest, shrunk with its aspect kept
    assert sent <= camera.frame_time <= before  # stamped when it arrived, not when the app took it
    assert camera.capture() is None  # nothing new: no repeat of the old frame
    stats = camera.stats()
    assert stats["received"] == 3 and stats["delivered"] == 1 and stats["skipped"] == 2
    assert stats["connected"] and stats["connects"] == 1 and "source_fps" in stats
    camera.close()


def test_a_dropped_stream_reconnects_and_reports_why_while_down():
    script, gate = [frame(1), None, frame(2)], threading.Semaphore(0)
    camera = StreamCamera("fake://", opener=lambda url: FakeCapture(script, gate), max_backoff_s=1.0, wait_s=0.01)
    camera.start()
    gate.release()
    assert wait_until(lambda: camera.received == 1)
    assert camera.capture()[0, 0, 0] == 1
    gate.release()  # the stream ends
    assert wait_until(lambda: not camera.stats()["connected"])
    with pytest.raises(RuntimeError, match="stream ended"):
        camera.capture()
    gate.release(5)  # the reader reconnects and the next frame comes
    assert wait_until(lambda: camera.received == 2)
    assert camera.capture()[0, 0, 0] == 2
    assert camera.stats()["connects"] == 2
    camera.close()


def test_a_camera_that_cannot_be_reached_never_blocks_the_app():
    attempts = []

    def unreachable(url):
        attempts.append(time.monotonic())
        raise OSError("connection refused")

    camera = StreamCamera("fake://", opener=unreachable, max_backoff_s=2.0, wait_s=0.05)
    camera.start()
    assert wait_until(lambda: len(attempts) >= 3)
    t = time.monotonic()
    with pytest.raises(RuntimeError, match="connection refused"):
        camera.capture()
    assert time.monotonic() - t < 0.5  # the app keeps its heartbeat and its blind timer running
    gaps = np.diff(attempts)
    assert gaps[1] > gaps[0] * 1.5  # waits longer after each failed attempt
    camera.close()


def test_a_video_file_still_works(tmp_path):
    path = tmp_path / "clip.avi"
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 10, (64, 48))
    for _ in range(3):
        writer.write(np.full((48, 64, 3), 128, np.uint8))
    writer.release()
    camera = StreamCamera(str(path), width=32, wait_s=2.0)
    assert camera.capture().shape == (24, 32, 3)
    camera.close()


# -- a real MJPEG server ---------------------------------------------------------------------------

class MjpegServer:
    """multipart/x-mixed-replace JPEG stream like DroidCam's /video. mode: "run", "stall" (keeps the
    connection, sends nothing), "drop" (closes connections, refuses new ones)."""

    def __init__(self, fps=20.0):
        self.fps, self.mode, self.sent = fps, "run", 0
        self.connections = 0
        server = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):  # noqa: N802
                if server.mode == "drop":
                    self.send_error(503)
                    return
                server.connections += 1
                self.send_response(200)
                self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=frame")
                self.end_headers()
                n = 0
                try:
                    while server.mode != "drop" and not server.closing:
                        if server.mode == "stall":
                            time.sleep(0.05)
                            continue
                        img = np.full((48, 64, 3), (n * 7) % 255, np.uint8)
                        jpg = cv2.imencode(".jpg", img)[1].tobytes()
                        self.wfile.write(b"--frame\r\nContent-Type: image/jpeg\r\nContent-Length: "
                                         + str(len(jpg)).encode() + b"\r\n\r\n" + jpg + b"\r\n")
                        self.wfile.flush()
                        n += 1
                        server.sent += 1
                        time.sleep(1 / server.fps)
                except (BrokenPipeError, ConnectionResetError):
                    pass

        class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
            daemon_threads = True

        self.closing = False
        self.httpd = Server(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.httpd.server_address[1]}/video"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def close(self):
        self.closing = True
        self.httpd.shutdown()
        self.httpd.server_close()


@pytest.fixture
def server():
    s = MjpegServer()
    yield s
    s.close()


def test_mjpeg_stream_frame_rate_and_reconnect(server):
    camera = StreamCamera(server.url, open_timeout_s=2, read_timeout_s=1, max_backoff_s=0.5)
    camera.start()
    assert wait_until(lambda: camera.received >= 30), camera.stats()
    stats = camera.stats()
    assert 10 < stats["source_fps"] < 30  # the server sends 20 FPS (within loopback scheduling noise)
    assert camera.capture() is not None

    server.mode = "drop"  # camera switched off / Wi-Fi gone
    assert wait_until(lambda: not camera.stats()["connected"]), camera.stats()
    received = camera.received
    server.mode = "run"
    assert wait_until(lambda: camera.received > received + 10), camera.stats()
    assert camera.stats()["connects"] >= 2
    camera.close()


@pytest.mark.skipif(not hasattr(cv2, "CAP_PROP_READ_TIMEOUT_MSEC"), reason="OpenCV without read timeouts")
def test_a_stalled_stream_times_out_and_reconnects(server):
    camera = StreamCamera(server.url, open_timeout_s=2, read_timeout_s=1, max_backoff_s=0.5)
    camera.start()
    assert wait_until(lambda: camera.received >= 5)
    server.mode = "stall"  # connection stays open, no more frames (frozen phone app)
    assert wait_until(lambda: not camera.stats()["connected"], timeout=8), camera.stats()
    server.mode = "run"
    received = camera.received
    assert wait_until(lambda: camera.received > received + 5, timeout=8), camera.stats()
    camera.close()


# -- window check ----------------------------------------------------------------------------------

def test_stream_health_judges_frame_rate_and_gaps():
    health = StreamHealth(min_fps=5.0, max_gap_s=1.0)
    for i in range(150):  # 15 FPS for 10 s
        health.add(i / 15)
    ok = health.check(0.0, 149 / 15)
    assert ok.ok and ok.fps > 14 and ok.max_gap_s < 0.1

    for i in range(30):  # 3 FPS
        health.add(10 + i / 3)
    slow = health.check(10.0, 10 + 29 / 3)
    assert not slow.ok and "FPS" in slow.reason

    times = [20 + i / 15 for i in range(60)] + [26 + i / 15 for i in range(60)]  # a 2 s hole in the middle
    for t in times:
        health.add(t)
    holed = health.check(times[0], times[-1])
    assert not holed.ok and "gap" in holed.reason and holed.max_gap_s > 1.9


def test_a_gap_just_before_a_window_counts():
    """The tracker links the first frame of a window to the last one before it."""
    health = StreamHealth(min_fps=5.0, max_gap_s=1.0)
    for i in range(150):
        health.add(i / 15)
    assert health.check(0.0, 149 / 15).ok
    for i in range(150):  # starts 3 s after the previous window ended
        health.add(13 + i / 15)
    verdict = health.check(13.0, 13 + 149 / 15)
    assert not verdict.ok and verdict.max_gap_s > 2.9


def test_stream_probe_reports_the_real_frame_rate(server, tmp_path):
    import stream_probe

    lines = []
    rows, total = stream_probe.probe(server.url, seconds=3, report_s=1, csv_path=tmp_path / "p.csv", out=lines.append)
    assert len(rows) >= 2 and (tmp_path / "p.csv").read_text().startswith("t_s,connected,source_fps")
    assert 10 < rows[-1]["source_fps"] < 30 and rows[-1]["connected"]
    assert total["received"] > 30 and "FPS" in lines[-1]
