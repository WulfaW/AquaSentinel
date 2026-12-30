"""Frames from a stream URL (http MJPEG, rtsp) for App Lab images that lack the generic Camera class.

A background thread reads the stream as fast as the camera sends it and keeps only the newest
frame, stamped with the moment it arrived. The app then always measures on a fresh picture with
its real arrival time, even when processing (about 15 FPS on the UNO Q) is slower than the camera
(DroidCam sends up to 30 FPS). Without the thread, OpenCV's FFmpeg reader queues the frames the
app has no time for, and every frame is measured later than it was taken, more so the longer it runs.

The thread reconnects on its own, waiting a little longer after each failed attempt (up to
max_backoff_s), and gives up a blocked read after read_timeout_s when the OpenCV build supports
it (4.6 and newer). The app never blocks on the network: capture() returns None when no new
frame came in time, and main.py's blind timeout closes the valve if that goes on.
"""

import json
import threading
import time
from collections import deque
from urllib.parse import urlsplit
from urllib.request import urlopen

import cv2
import numpy as np


def open_capture(url: str, open_timeout_s: float, read_timeout_s: float):
    """cv2.VideoCapture for a URL, with connect and read timeouts where OpenCV supports them."""
    params = []
    for name, seconds in (("CAP_PROP_OPEN_TIMEOUT_MSEC", open_timeout_s), ("CAP_PROP_READ_TIMEOUT_MSEC", read_timeout_s)):
        if hasattr(cv2, name):
            params += [getattr(cv2, name), int(seconds * 1000)]
    try:
        cap = cv2.VideoCapture(url, cv2.CAP_FFMPEG, params)
    except (TypeError, cv2.error):  # an OpenCV without the params argument
        cap = cv2.VideoCapture(url, cv2.CAP_FFMPEG)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # ignored by most backends; the reader thread is what keeps the delay small
    return cap


def configure_esp32cam(url, settings):
    """Restore settings after a power cycle. Repeating even the same xclk can crash the camera."""
    if not settings:
        return
    try:
        stream = urlsplit(url)
        if stream.scheme != "http" or stream.port != 81 or stream.path != "/stream" or not stream.hostname:
            return
        base = f"http://{stream.hostname}"
        with urlopen(f"{base}/status", timeout=3) as response:
            status = json.load(response)
        for name in ("xclk", "framesize", "hmirror"):
            if name not in settings or name not in status or status[name] == settings[name]:
                continue
            value = settings[name]
            path = f"/xclk?xclk={value}" if name == "xclk" else f"/control?var={name}&val={value}"
            with urlopen(base + path, timeout=3):
                pass
    except Exception:  # noqa: BLE001 - a failed settings request must never prevent opening the stream
        pass


class StreamCamera:
    def __init__(self, url, width=None, *, open_timeout_s=5.0, read_timeout_s=5.0, max_backoff_s=4.0,
                 wait_s=0.2, opener=None, clock=time.monotonic, esp32cam=None):
        self.url = url
        self.esp32cam = esp32cam
        self.width = width  # shrink frames to this width (same pixel scale as the settings)
        self.open_timeout_s, self.read_timeout_s = open_timeout_s, read_timeout_s
        self.max_backoff_s = max_backoff_s
        self.wait_s = wait_s  # how long capture() waits for a new frame
        self._open = opener or (lambda u: open_capture(u, self.open_timeout_s, self.read_timeout_s))
        self._clock = clock
        self._cond = threading.Condition()
        self._stop = threading.Event()
        self._thread = None
        self._frame, self._frame_t, self._seq, self._delivered_seq = None, None, 0, 0
        self._connected = False
        self._error = None
        self._intervals = deque(maxlen=300)  # seconds between arriving frames
        self._ages = deque(maxlen=300)  # seconds from arrival to capture()
        self._last_arrival = None
        self.received = 0  # frames read from the stream
        self.delivered = 0  # frames handed to the app
        self.overwritten = 0  # frames replaced by a newer one before the app asked
        self.connects = 0  # successful (re)connections
        self.frame_time = None  # clock time at which the frame last returned by capture() arrived

    # -- app side ------------------------------------------------------------------------------

    def start(self):
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, name="stream-reader", daemon=True)
        self._thread.start()

    def capture(self):
        """The newest frame (BGR) if one arrived since the last call, else None after waiting up to
        wait_s. Raises RuntimeError while the stream is down, so the app can log why."""
        if not (self._thread and self._thread.is_alive()):
            self.start()
        with self._cond:
            self._cond.wait_for(lambda: self._seq != self._delivered_seq or self._stop.is_set(), timeout=self.wait_s)
            if self._seq == self._delivered_seq:
                if not self._connected and self._error:
                    raise RuntimeError(f"no frame from {self.url}: {self._error}")
                return None
            frame, self.frame_time = self._frame, self._frame_t
            self._delivered_seq = self._seq
            self.delivered += 1
            self._ages.append(self._clock() - self._frame_t)
        if self.width and frame.shape[1] > self.width:
            frame = cv2.resize(frame, (self.width, round(frame.shape[0] * self.width / frame.shape[1])),
                               interpolation=cv2.INTER_AREA)
        return frame

    def stats(self) -> dict:
        """Stream health so far: frames received and used, the camera's real frame rate and gaps."""
        with self._cond:
            intervals, ages = list(self._intervals), list(self._ages)
            out = {"connected": self._connected, "error": self._error, "connects": self.connects,
                   "received": self.received, "delivered": self.delivered,
                   "skipped": self.overwritten}
        if intervals:
            out["source_fps"] = len(intervals) / sum(intervals) if sum(intervals) > 0 else float("inf")
            out["interval_p50_s"] = float(np.percentile(intervals, 50))
            out["interval_p95_s"] = float(np.percentile(intervals, 95))
            out["interval_max_s"] = max(intervals)
        if ages:
            out["age_p95_s"] = float(np.percentile(ages, 95))  # arrival → app; not camera-to-board latency
        return out

    def close(self):
        self._stop.set()
        with self._cond:
            self._cond.notify_all()
        if self._thread:
            self._thread.join(timeout=self.read_timeout_s + 1)

    # -- reader thread ---------------------------------------------------------------------------

    def _set_error(self, text):
        with self._cond:
            self._connected = False
            self._error = text

    def _run(self):
        first = min(0.5, self.max_backoff_s)
        backoff = first
        stable_s = 5.0  # a connection counts as recovered after this long without a failure
        while not self._stop.is_set():
            configure_esp32cam(self.url, self.esp32cam)
            try:
                cap = self._open(self.url)
            except Exception as err:  # noqa: BLE001 - any driver error means: try again later
                cap, error = None, f"open failed: {err}"
            else:
                error = None if cap.isOpened() else "could not open the stream"
            if error:
                self._set_error(error)
                if cap is not None:
                    cap.release()
                self._stop.wait(backoff)
                backoff = min(backoff * 2, self.max_backoff_s)
                continue
            connected_at = self._clock()
            with self._cond:
                self._connected, self._error = True, None
                self.connects += 1
                self._last_arrival = None  # a reconnect gap is not a frame interval
            try:
                while not self._stop.is_set():
                    ok, frame = cap.read()
                    now = self._clock()
                    if not ok or frame is None:
                        self._set_error("stream ended or read timed out")
                        break
                    if now - connected_at >= stable_s:  # a flapping stream keeps backing off
                        backoff = first
                    with self._cond:
                        if self._last_arrival is not None:
                            self._intervals.append(now - self._last_arrival)
                        self._last_arrival = now
                        if self._seq != self._delivered_seq:
                            self.overwritten += 1
                        self._frame, self._frame_t = frame, now
                        self._seq += 1
                        self.received += 1
                        self._cond.notify_all()
            except Exception as err:  # noqa: BLE001
                self._set_error(f"read failed: {err}")
            finally:
                cap.release()
            if not self._stop.is_set():
                self._stop.wait(backoff)
                backoff = min(backoff * 2, self.max_backoff_s)
        self._set_error("closed")
