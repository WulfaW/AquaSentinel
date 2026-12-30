"""AquaSentinel — Linux side of the App Lab app.

camera → detection and tracking → behaviour metrics per window → anomaly
detector → MCU. Also keeps the MCU watchdog fed, logs every window to
data/metrics.csv, and (when configured) uploads readings and events to
Supabase for the dashboard.

Settings come from data/config.json (created with defaults on first start).
"""

import csv
import json
import math
import os
import time
from pathlib import Path

import cv2
import numpy as np
from arduino.app_utils import App, Bridge

try:
    from arduino.app_peripherals.camera import Camera
except ImportError:  # the 0.5.0 base image only has USBCamera, no stream URLs
    from arduino.app_peripherals.usb_camera import USBCamera

    def Camera(resolution, fps, source=None):  # noqa: N802
        return StreamCamera(source) if source else USBCamera(resolution=resolution, fps=fps)


from aquasentinel import AnomalyConfig, AnomalyDetector, Pipeline, PipelineConfig, State, median_background
from aquasentinel.notify import TelegramNotifier
from aquasentinel.snapshot import annotate, encode_jpeg
from aquasentinel.streamcam import StreamCamera
from aquasentinel.streamhealth import StreamHealth
from aquasentinel.telemetry import Telemetry

DATA = Path(os.environ.get("AQUASENTINEL_DATA", Path(__file__).resolve().parent.parent / "data"))
CONFIG_PATH = DATA / "config.json"
BACKGROUND_PATH = DATA / "background.png"
METRICS_PATH = DATA / "metrics.csv"
OUTBOX_PATH = DATA / "outbox.db"
SNAPSHOT_PATH = DATA / "snapshot.jpg"

DEFAULTS = {
    "resolution": [640, 480],
    "fps": 30,
    # null = the first USB camera. A stream URL (http/https/rtsp, e.g. a phone's IP-camera app
    # "http://192.168.x.x:8080/video") is passed to App Lab's Camera. AQUASENTINEL_CAMERA overrides it.
    "camera_source": None,
    "esp32cam": {"xclk": 10, "framesize": 10, "hmirror": 1},
    "mm_per_px": None,  # measure with vision/calibrate.py at this resolution
    "window_s": 10.0,
    "learn_windows": 30,
    # Temperature compensation of speed: set q10 from vision/baseline_report.py; null = off.
    "q10": None,
    "ref_temp_c": 20.0,
    "threshold": 40,
    # What counts as an animal: grey levels off the background, and its size in pixels at this resolution.
    "min_area_px": 15,
    "max_area_px": 5000,
    "polarity": "dark",  # "light" if the animals are lighter than the background (front light, no backlight); "color" for orange/brown animals on a grey tank (threshold = colour levels, ~18)
    "roi": None,  # [x0, y0, x1, y1] as fractions of the frame: leave out tank rims and the like
    "active_threshold": None,  # speed (mm/s, or px/s uncalibrated) above which an animal counts as active; null = 1 mm/s or 20 px/s
    # Detector thresholds on the evidence score (CUSUM). Set them from vision/baseline_report.py
    # after the clean-water run; the dashboard draws whatever the board uses.
    "h_warning": 4.0,
    "h_alarm": 7.0,
    # Pump in pulses: on for pump_on_s out of every pump_period_s. null = continuous. The full
    # pump flow (~80 ml/min) is far too strong for the animals; see docs/ekip/06-temel-olcumler.md.
    "pump_on_s": None,
    "pump_period_s": 60,
    # true: rebuild data/background.png from the camera at start. The cell must be EMPTY.
    "capture_background": False,
    "background_frames": 60,
    # Fail closed when the animals can't be watched: no camera image for this long, or too few
    # animals visible for this long, stops the heartbeat so the MCU closes the valve.
    "blind_timeout_s": 10,
    "no_animals_timeout_s": 30,
    # A pulsed pump stirs the water: windows that end less than window_s + pump_settle_s after a
    # pulse are not judged (the animals are carried along, not swimming).
    "pump_settle_s": 8,
    # Video good enough to judge a window by: at least stream_min_fps processed frames per second and
    # no gap between two frames longer than stream_max_gap_s. Worse windows are not judged; if the
    # stream stays bad for stream_bad_timeout_s, monitoring counts as lost (valve closes). Loose
    # defaults: the board ran at 9-17 FPS; set them from vision/stream_probe.py for the chosen camera.
    "stream_min_fps": 5.0,
    "stream_max_gap_s": 1.0,
    "stream_bad_timeout_s": 30,
    # Annotated camera image: saved to data/snapshot.jpg and sent to the dashboard. 0 = off.
    "snapshot_period_s": 30,
    # Telegram alerts to the team (both needed; see app/README.md). Never commit the token.
    "telegram_bot_token": "",
    "telegram_chat_id": "",
    "notify_lang": "tr",
    "telegram_api": "https://api.telegram.org",
    # Dashboard upload (all four needed; leave empty to run offline). Never commit these.
    "supabase_url": "",
    "supabase_key": "",  # the project's publishable (anon) key, NOT the secret key
    "device_name": "",
    "device_key": "",  # the secret registered for this device in the database
}
HEARTBEAT_PERIOD_S = 2.0
MCU_STATES = {0: "NORMAL", 1: "ALARM", 2: "FAILSAFE"}


def log(text):
    print(text, flush=True)


def load_config() -> dict:
    DATA.mkdir(parents=True, exist_ok=True)
    if not CONFIG_PATH.exists():
        CONFIG_PATH.write_text(json.dumps(DEFAULTS, indent=2))
        log(f"wrote default settings to {CONFIG_PATH}")
    return {**DEFAULTS, **json.loads(CONFIG_PATH.read_text())}


_camera_error = None


def grab(camera) -> np.ndarray | None:
    """The next frame, or None. A camera error must not stop the app: going without frames
    for blind_timeout_s is handled like a lost camera (valve closes)."""
    global _camera_error
    try:
        frame = camera.capture()
    except StopIteration:  # a recorded video has ended (tests, vision/laptop_board.py): stop the app
        raise
    except Exception as err:  # noqa: BLE001 - any driver error means: no image
        if str(err) != _camera_error:
            log(f"camera error: {err}")
        _camera_error = str(err)
        return None
    _camera_error = None
    return None if frame is None else np.asarray(frame)


def load_background(camera, config) -> np.ndarray:
    if BACKGROUND_PATH.exists() and not config["capture_background"]:
        return cv2.imread(str(BACKGROUND_PATH), cv2.IMREAD_GRAYSCALE)
    n = config["background_frames"]
    log(f"capturing background from {n} frames: the cell should be EMPTY "
        "(animals that don't move would otherwise be missed)")
    frames = []
    while len(frames) < n:
        frame = grab(camera)
        if frame is not None:
            frames.append(frame)
        time.sleep(0.5)
    background = median_background(frames)
    cv2.imwrite(str(BACKGROUND_PATH), background)
    log(f"saved {BACKGROUND_PATH}; set capture_background to false to keep it")
    return background


class Monitor:
    def __init__(self):
        config = load_config()
        width, height = config["resolution"]
        source = os.environ.get("AQUASENTINEL_CAMERA") or config["camera_source"]
        if source and source.startswith(("http://", "https://")):
            # App Lab's IPCamera HEAD-checks the URL first and DroidCam-style apps answer that with 404.
            self.camera = StreamCamera(source, width, esp32cam=config["esp32cam"])
        else:
            self.camera = Camera(resolution=(width, height), fps=config["fps"], **({"source": source} if source else {}))
        self.camera.start()
        background = load_background(self.camera, config)
        self.pipeline = Pipeline(background, PipelineConfig(
            mm_per_px=config["mm_per_px"], window_s=config["window_s"], threshold=config["threshold"],
            min_area_px=config["min_area_px"], max_area_px=config["max_area_px"],
            polarity=config["polarity"], roi=config["roi"], active_threshold=config["active_threshold"]))
        if not (config["stream_min_fps"] > 0 and config["stream_max_gap_s"] > 0 and config["stream_bad_timeout_s"] > 0):
            raise SystemExit("config.json: stream_min_fps, stream_max_gap_s and stream_bad_timeout_s must be > 0")
        if not 0 < config["h_warning"] < config["h_alarm"]:
            raise SystemExit(f"config.json: need 0 < h_warning < h_alarm, got {config['h_warning']} and {config['h_alarm']}")
        self.detector = AnomalyDetector(AnomalyConfig(
            learn_windows=config["learn_windows"], q10=config["q10"], ref_temp_c=config["ref_temp_c"],
            h_warning=config["h_warning"], h_alarm=config["h_alarm"]))
        log(f"detector thresholds: warning {config['h_warning']:g}, alarm {config['h_alarm']:g}")
        self.pump = None  # (on_ms, period_ms) for the MCU, or None for continuous
        if config["pump_on_s"]:
            on, period = config["pump_on_s"], config["pump_period_s"]
            if not 0 < on <= period <= 600:
                raise SystemExit(f"config.json: need 0 < pump_on_s <= pump_period_s <= 600, got {on} and {period}")
            self.pump = (round(on * 1000), round(period * 1000))
            self.pump_settle_s = config["pump_settle_s"]
            clean = 2 * config["window_s"] + self.pump_settle_s  # a whole window plus the settling time must fit,
            if period - on < clean:  # wherever the window edges fall between two pulses
                raise SystemExit(f"config.json: the pump rests {period - on:g} s between pulses, but a clean window "
                                 f"needs at least 2 * window_s + pump_settle_s = {clean:g} s")
            log(f"pump: {on:g} s every {period:g} s, windows skipped for {self.pump_settle_s:g} s after a pulse")
        self.pump_error = None
        if config["q10"]:
            log(f"temperature compensation on: Q10 {config['q10']}, speeds normalised to {config['ref_temp_c']} °C")
        if not config["mm_per_px"]:
            log("mm_per_px not set: speeds are in px/s")
        self.window_s = config["window_s"]
        self.telemetry = None
        upload = [config[k] for k in ("supabase_url", "supabase_key", "device_name", "device_key")]
        if all(upload):
            self.telemetry = Telemetry(*upload, buffer_path=OUTBOX_PATH, log=log)
            self.telemetry.event("START", f"{width}x{height}, window {self.window_s:g} s")
            log(f"uploading to {config['supabase_url']} as {config['device_name']}")
        else:
            log("dashboard upload not configured: running offline")
        self.notifier = None
        if config["telegram_bot_token"] and config["telegram_chat_id"]:
            self.notifier = TelegramNotifier(
                config["telegram_bot_token"], config["telegram_chat_id"], lang=config["notify_lang"],
                device=config["device_name"] or "AquaSentinel", api=config["telegram_api"], log=log)
            self.notifier.notify("START", f"{width}x{height}")
            log("Telegram alerts on")

        self.t0 = time.monotonic()
        self.last_heartbeat = -HEARTBEAT_PERIOD_S
        self.mcu_state = None
        self.temp_c = None  # water temperature from the MCU's DS18B20, None if unavailable
        self.alarm_sent = False
        self.frames = 0
        self.state = None
        self.last_frame = None
        self.snapshot_period_s = config["snapshot_period_s"]
        self.last_snapshot = -math.inf
        self.blind_timeout_s = config["blind_timeout_s"]
        self.no_animals_timeout_s = config["no_animals_timeout_s"]
        self.last_frame_t = 0.0  # last NEW picture
        self.last_arrival_t = 0.0  # last frame of any kind
        self.last_stamp = None
        self.quiet_supported = False  # the MCU answered get_pump_quiet_ms at least once
        self.no_data_since = None  # start of the current run of NO_DATA windows
        self.stream_health = StreamHealth(config["stream_min_fps"], config["stream_max_gap_s"])
        self.stream_bad_timeout_s = config["stream_bad_timeout_s"]
        self.stream_bad_since = None  # start of the current run of windows with unusable video
        self.stream_problem = None
        self.monitor_lost = None  # why the animals can't be watched, while that lasts
        self._open_log()

    def _open_log(self):
        new = not METRICS_PATH.exists()
        self.log_file = open(METRICS_PATH, "a", newline="")
        self.csv = csv.writer(self.log_file)
        if new:
            self.csv.writerow(["wall_time", "t_end_s", "fps", "n_detected", "n_tracks",
                               f"speed_{self.pipeline.unit}_s", "active_fraction", "mean_y",
                               "temp_c", "speed_baseline", "speed_sigma", "state", "score", "reason", "mcu_state"])

    def heartbeat(self, t):
        if t - self.last_heartbeat < HEARTBEAT_PERIOD_S:
            return
        self.last_heartbeat = t
        try:
            if not self.monitor_lost:  # no heartbeat while blind: the MCU closes the valve itself
                Bridge.call("heartbeat", timeout=2)
            self.send_pump()
            mcu_state = MCU_STATES.get(Bridge.call("get_state", timeout=2), "UNKNOWN")
            self.update_temperature(Bridge.call("get_temperature", timeout=2))
        except (TimeoutError, ValueError) as err:
            log(f"MCU link error: {err}")
            return
        # The MCU keeps an alarm through a fail-safe, but not through its own restart (RAM is
        # cleared, it boots in FAILSAFE). While our detector still holds the alarm, repeat it, so
        # the board shows ALARM again and nobody reopens the valve without knowing. Harmless when
        # the MCU still has it. A human reset shows as NORMAL and is handled below.
        if mcu_state == "FAILSAFE" and self.alarm_sent and self.detector.latched:
            try:
                Bridge.call("raise_alarm", timeout=2)
            except (TimeoutError, ValueError) as err:
                log(f"could not repeat ALARM to MCU: {err}")
        if mcu_state != self.mcu_state:
            log(f"MCU state: {mcu_state}")
            self.send_event(f"MCU_{mcu_state}")
            # Fail-safe while running (not the normal one at power-on) means Linux went quiet.
            if mcu_state == "FAILSAFE" and self.mcu_state in ("NORMAL", "ALARM") and not self.monitor_lost:
                self.alert("FAILSAFE")
            self.mcu_state = mcu_state
        # A human pressed the button on the device: start collecting evidence afresh. Also when the
        # alarm was raised and reset between two polls (the state never looked like ALARM to us).
        if mcu_state == "NORMAL" and self.detector.latched and self.alarm_sent:
            self.detector.reset()
            self.alarm_sent = False
            log("detector reset after MCU reset")
            self.send_event("RESET", "detector evidence cleared after MCU reset")
            self.alert("NORMAL")
        self.handle_commands()

    def send_pump(self):
        """Pump pulses to the MCU with every heartbeat, so a restarted MCU has them within 2 s."""
        if not self.pump:
            return
        try:
            accepted = Bridge.call("set_pump", *self.pump, timeout=2)
            problem = None if accepted else f"MCU refused pump setting {self.pump}"
        except (TimeoutError, ValueError) as err:  # e.g. an older sketch without set_pump
            problem = f"could not set the pump: {err}"
        if problem and problem != self.pump_error:
            log(problem)
        self.pump_error = problem

    def handle_commands(self):
        """Alarm reset requested by a team member on the dashboard. A request is only recorded and
        acknowledged: it never reopens the valve. Nothing on the network can tell whether the water
        is safe again, so the valve opens only when someone presses the reset button on the device
        (the MCU then goes NORMAL and the detector evidence is cleared above)."""
        if not self.telemetry or self.monitor_lost:  # blind: a reset waits (it expires after 10 min)
            return
        for command in self.telemetry.commands():
            if command.get("command_type") != "RESET":
                continue
            who = command.get("requested_by") or "?"
            log(f"remote reset requested by {who}: noted, the valve opens only with the button on the device")
            self.send_event("REMOTE_RESET", f"requested by {who}")
            self.send_event("REMOTE_RESET_ACK", "the valve stays closed until someone presses the reset button on the device")

    def flow_disturbed(self, metrics):
        """True when the pulsed pump's flow moved the animals during this window or just before it.
        An MCU that never answered get_pump_quiet_ms (older sketch) is judged as before; one that
        stops answering is not trusted, the window is skipped."""
        if not self.pump:
            return False
        try:
            quiet_ms = Bridge.call("get_pump_quiet_ms", timeout=2)
            self.quiet_supported = True
        except (TimeoutError, ValueError):
            return self.quiet_supported
        window_s = metrics.t_end_s - metrics.t_start_s  # the real length, not the configured one
        return quiet_ms < (window_s + self.pump_settle_s) * 1000

    def stream_unusable(self, metrics):
        """True when the video of this window was too sparse to measure speeds (see streamhealth.py).
        Such a window is not judged; a long run of them counts as lost monitoring."""
        verdict = self.stream_health.check(metrics.t_start_s, metrics.t_end_s)
        if verdict.ok:
            if self.stream_problem:
                log(f"camera stream usable again ({verdict.fps:.1f} FPS)")
                self.send_event("STREAM_OK", f"{verdict.fps:.1f} FPS")
            self.stream_bad_since = self.stream_problem = None
            return False
        if self.stream_bad_since is None:  # counted from when it is known, so the window that spans
            self.stream_bad_since = metrics.t_end_s  # a camera outage doesn't report that outage again
        if not self.stream_problem:
            stats = getattr(self.camera, "stats", None)
            extra = f"; stream {stats()}" if callable(stats) else ""
            log(f"camera stream unusable, window not judged: {verdict.reason}{extra}")
            self.send_event("STREAM_UNUSABLE", verdict.reason)
        self.stream_problem = verdict.reason
        self.frames = 0
        return True

    def on_window(self, metrics, t):
        if self.stream_unusable(metrics):
            return
        if self.flow_disturbed(metrics):
            # The speeds are not reliable in stirred water, but "no animals visible" is: keep watching that.
            if metrics.n_tracks < self.detector.config.min_tracks or math.isnan(metrics.speed):
                if self.no_data_since is None:
                    self.no_data_since = metrics.t_start_s
            else:
                self.no_data_since = None
            self.frames = 0
            return
        # The normal range this window is judged against (read before the update), for the
        # dashboard's baseline band. None while the detector is still learning.
        base, sigma = self.detector.baseline("speed") if self.detector.learned else (None, None)
        verdict = self.detector.update(metrics, self.temp_c)
        if verdict.state == State.NO_DATA:
            if self.no_data_since is None:
                self.no_data_since = metrics.t_start_s
        else:
            self.no_data_since = None
        if base is not None:
            # With temperature compensation the baseline is at the reference temperature;
            # convert it to this window's temperature so the band lines up with the raw speed.
            factor = self.detector.temperature_factor()
            base, sigma = base / factor, sigma / factor
        fps = self.frames / max(metrics.t_end_s - metrics.t_start_s, 1e-6)
        self.frames = 0
        self.csv.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), f"{metrics.t_end_s:.1f}", f"{fps:.1f}",
                           metrics.n_detected, metrics.n_tracks, f"{metrics.speed:.3f}",
                           f"{metrics.active_fraction:.3f}", f"{metrics.mean_y:.3f}",
                           "" if self.temp_c is None else f"{self.temp_c:.2f}",
                           "" if base is None else f"{base:.3f}", "" if sigma is None else f"{sigma:.3f}",
                           verdict.state.value, f"{verdict.score:.2f}", verdict.reason, self.mcu_state])
        self.log_file.flush()
        if self.telemetry:
            self.telemetry.reading(
                window_s=self.window_s, fps=round(fps, 1), n_detected=metrics.n_detected,
                n_tracks=metrics.n_tracks, speed=metrics.speed, unit=self.pipeline.unit,
                active_fraction=metrics.active_fraction, mean_y=metrics.mean_y, temp_c=self.temp_c,
                speed_baseline=None if base is None else round(base, 3),
                speed_sigma=None if sigma is None else round(sigma, 3),
                h_warning=self.detector.config.h_warning, h_alarm=self.detector.config.h_alarm,
                state=verdict.state.value, score=round(verdict.score, 2), reason=verdict.reason,
                mcu_state=self.mcu_state)
        if verdict.state != self.state:
            self.send_event(verdict.state.value, verdict.reason)
            if verdict.state == State.WARNING:
                self.alert("WARNING", verdict.reason)
            elif verdict.state == State.ALARM:
                self.alert("ALARM", verdict.reason, photo=self.make_snapshot(self.last_frame, "ALARM"))
            log(f"detector: {verdict.state.value}" + (f" ({verdict.reason}, score {verdict.score:.1f})"
                                                       if verdict.reason else "") + f" at {fps:.1f} FPS")
            self.state = verdict.state
        if verdict.state == State.ALARM and not self.alarm_sent:
            try:
                Bridge.call("raise_alarm", timeout=2)
                self.alarm_sent = True
                log("ALARM sent to MCU: valve closing")
                self.send_event("ALARM_SENT", f"valve closing ({verdict.reason})")
            except (TimeoutError, ValueError) as err:
                log(f"could not send ALARM to MCU, will retry: {err}")

    def update_temperature(self, value):
        """Store the MCU's latest reading; log once when the sensor appears or disappears."""
        valid = isinstance(value, (int, float)) and not math.isnan(value)
        if valid and self.temp_c is None:
            log(f"temperature sensor OK: {value:.2f} °C")
            self.send_event("TEMP_SENSOR_OK", f"{value:.2f} °C")
        elif not valid and self.temp_c is not None:
            log("temperature sensor lost (no valid DS18B20 reading)")
            self.send_event("TEMP_SENSOR_LOST")
            self.alert("TEMP_SENSOR_LOST")
        self.temp_c = round(float(value), 2) if valid else None

    def send_event(self, type_, detail=""):
        if self.telemetry:
            self.telemetry.event(type_, detail)

    def alert(self, kind, detail="", photo=None):
        if self.notifier:
            self.notifier.notify(kind, detail, photo)

    def is_new_picture(self, frame):
        """False for a repeat of the previous image: a frozen camera or stream keeps sending its
        last frame. Real sensors always differ a little from one frame to the next."""
        stamp = hash(frame[::4, ::4].tobytes())
        new = stamp != self.last_stamp
        self.last_stamp = stamp
        return new

    def check_monitoring(self, t):
        """Fail closed when the animals can't be watched; report when they can again."""
        reason = None
        if t - self.last_frame_t >= self.blind_timeout_s:
            frozen = t - self.last_arrival_t < self.blind_timeout_s  # frames still come, but all alike
            reason = (f"camera image frozen ({t - self.last_frame_t:.0f} s)" if frozen
                      else f"no camera image ({t - self.last_frame_t:.0f} s)")
        elif self.no_data_since is not None and t - self.no_data_since >= self.no_animals_timeout_s:
            reason = f"too few animals visible ({t - self.no_data_since:.0f} s)"
        elif self.stream_bad_since is not None and t - self.stream_bad_since >= self.stream_bad_timeout_s:
            reason = f"camera stream unusable ({self.stream_problem}; {t - self.stream_bad_since:.0f} s)"
        if reason and not self.monitor_lost:
            self.monitor_lost = reason
            log(f"monitoring lost: {reason}; stopping the heartbeat so the valve closes")
            self.send_event("MONITOR_LOST", reason)
            self.alert("MONITOR_LOST", reason, photo=self.make_snapshot(self.last_frame))
        elif not reason and self.monitor_lost:
            self.monitor_lost = None
            log("monitoring back; the valve stays closed until someone resets it")
            self.send_event("MONITOR_OK", "valve stays closed until reset")
            self.alert("MONITOR_OK")

    def step(self):
        t = time.monotonic() - self.t0
        frame = grab(self.camera)
        # A stream camera stamps each frame when it arrived; measure with that, not with "now", and
        # don't let a frame that waited in the reader make the camera look alive for longer.
        arrived = getattr(self.camera, "frame_time", None)
        t_frame = arrived - self.t0 if isinstance(arrived, (int, float)) and not isinstance(arrived, bool) else t
        if frame is not None:
            self.last_arrival_t = t_frame
            if self.is_new_picture(frame):
                self.last_frame_t = t_frame
        self.check_monitoring(t)
        self.heartbeat(t)
        if frame is None:
            time.sleep(0.01)
            return
        self.frames += 1
        self.last_frame = frame
        self.stream_health.add(t_frame)
        metrics = self.pipeline.process(t_frame, frame)
        if metrics:
            self.on_window(metrics, t)
        if self.snapshot_period_s and t - self.last_snapshot >= self.snapshot_period_s:
            self.last_snapshot = t
            self.take_snapshot(frame)

    def make_snapshot(self, frame, state=None):
        """Annotated JPEG of a frame, or None if that fails (it must never stop monitoring)."""
        if frame is None:
            return None
        state = state or (self.state.value if self.state else "LEARNING")
        label = "" if self.temp_c is None else f"{self.temp_c:.1f} C"
        try:
            return encode_jpeg(annotate(frame, self.pipeline.detections, state, label))
        except Exception as err:
            log(f"snapshot failed: {err}")
            return None

    def take_snapshot(self, frame):
        jpeg = self.make_snapshot(frame)
        if jpeg is None:
            return
        SNAPSHOT_PATH.write_bytes(jpeg)
        if self.telemetry:
            self.telemetry.snapshot(jpeg)


monitor = Monitor()
App.run(user_loop=monitor.step)
