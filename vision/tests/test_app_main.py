"""Runs the real app/python/main.py with stand-ins for the UNO Q's camera, Bridge and MCU.

Checks the glue between the pipeline, the anomaly detector and the MCU:
heartbeats flow, the alarm is sent once and only after the pollutant arrives,
every window is logged, a reset from the dashboard reaches the MCU, and the
valve closes when the animals can't be watched (camera lost, no animals visible).
"""

import base64
import csv
import json
import runpy
import sys
import time
import types
from pathlib import Path

import cv2
import numpy as np

import synthetic
from test_notify import FakeTelegram
from test_telemetry import FakeSupabase

MAIN = Path(__file__).resolve().parents[2] / "app" / "python" / "main.py"
SIZE, FPS, TOXIC_AT = (320, 240), 15.0, 120.0


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


class FakeMcu:
    """Mirrors the sketch: boots in FAILSAFE, a human reset makes it NORMAL, no heartbeat
    for 6 s means FAILSAFE, and an alarm stays latched through a fail-safe (app/sketch/safety.h)."""

    def __init__(self):
        self.state = 2
        self.heartbeats = 0
        self.heartbeat_times = []
        self.alarms, self.resets, self.failsafes = [], [], []
        self.latched = False
        self.pump = None
        self.clock = None

    def call(self, name, *args, timeout=10):
        fresh = bool(self.heartbeat_times) and self.clock.t - self.heartbeat_times[-1] < 6
        if self.state != 2 and self.heartbeat_times and not fresh:
            self.state = 2
            self.failsafes.append(self.clock.t)
        elif self.state == 2 and fresh and self.latched:
            self.state = 1
        if name == "heartbeat":
            self.heartbeats += 1
            self.heartbeat_times.append(self.clock.t)
            if self.heartbeats == 3:  # operator presses the reset button
                self.state = 0
        elif name == "get_state":
            return self.state
        elif name == "get_pump_quiet_ms":  # PumpQuiet = time since the pump pulse ended (safety.h)
            if self.state != 0:
                return 600000
            if not self.pump or self.pump[1] == 0:
                return 0
            phase = round((self.clock.t - 1000.0) * 1000) % self.pump[1]
            return 0 if phase < self.pump[0] else phase - self.pump[0]
        elif name == "get_temperature":
            # No reading for the first 10 s, then 20.5 °C, then the sensor drops out.
            if self.heartbeats <= 5 or self.heartbeats > 90:
                return float("nan")
            return 20.5
        elif name == "raise_alarm":
            self.alarms.append(self.clock.t)
            self.latched = True
            if self.heartbeat_times and self.clock.t - self.heartbeat_times[-1] < 6:
                self.state = 1
        elif name == "set_pump":
            on_ms, period_ms = args
            ok = period_ms == 0 or 0 < on_ms <= period_ms <= 600000
            if ok:
                self.pump = (on_ms, period_ms)
            return ok
        elif name == "request_reset":  # removed from the sketch: recorded only to prove it is never called
            self.resets.append(self.clock.t)
            raise ValueError("method not found: request_reset")
        return None

    def press_button(self):
        if self.heartbeat_times and self.clock.t - self.heartbeat_times[-1] < 6:
            self.state = 0
            self.latched = False

    def restart(self):
        """The MCU restarts (power glitch, flash): RAM cleared, boots in FAILSAFE."""
        self.state = 2
        self.latched = False


class FakeCamera:
    blank = None  # (from_s, to_s): no image at all, like an unplugged camera
    empty = None  # (from_s, to_s): images of the cell without any animals (e.g. light or cell problem)
    frozen = None  # (from_s, to_s): the stream keeps sending its last picture

    source = None  # what main.py passed as the camera source

    def __init__(self, resolution, fps, source=None):
        assert tuple(resolution) == SIZE
        FakeCamera.source = source
        self.frames = synthetic.render(n_moving=10, n_still=0, speed_px_s=40.0, fps=FPS, seconds=210, size=SIZE,
                                       speed_jitter=0.2, toxic_at_s=TOXIC_AT, toxic_ramp_s=40.0, seed=7)
        self.t = 0.0
        self.empty_frame = cv2.cvtColor(synthetic.background_frame(SIZE), cv2.COLOR_GRAY2BGR)
        self.last_frame = None
        self.rng = np.random.default_rng(3)

    def start(self):
        pass

    def capture(self):
        FakeCamera.clock.t += 1 / FPS
        self.t += 1 / FPS
        frame = next(self.frames)[0]  # the video keeps running underneath
        if self.blank and self.blank[0] <= self.t < self.blank[1]:
            return None
        if self.frozen and self.frozen[0] <= self.t < self.frozen[1] and self.last_frame is not None:
            return self.last_frame.copy()
        if self.empty and self.empty[0] <= self.t < self.empty[1]:
            noise = self.rng.integers(-2, 3, self.empty_frame.shape)  # a real sensor is never noise-free
            frame = np.clip(self.empty_frame + noise, 0, 255).astype(np.uint8)
        self.last_frame = frame
        return frame


class FakeApp:
    @staticmethod
    def run(user_loop):
        try:
            while True:
                user_loop()
        except StopIteration:  # synthetic video finished
            pass


def run_main(tmp_path, monkeypatch, mcu, supabase, telegram, extra=None):
    """Runs main.py on the synthetic video until it ends; returns when all uploads are done."""
    (tmp_path / "config.json").write_text(json.dumps({**(extra or {}), **{
        "resolution": list(SIZE), "fps": FPS, "mm_per_px": 0.05, "window_s": 5.0, "learn_windows": 10,
        "supabase_url": supabase.url, "supabase_key": "sb_publishable_test",
        "device_name": "lab-1", "device_key": "secret",
        "telegram_bot_token": "TOKEN", "telegram_chat_id": "-100123", "notify_lang": "en",
        "telegram_api": telegram.url,
    }, **(extra or {})}))
    cv2.imwrite(str(tmp_path / "background.png"), synthetic.background_frame(SIZE))
    monkeypatch.setenv("AQUASENTINEL_DATA", str(tmp_path))

    clock = Clock()
    mcu.clock = FakeCamera.clock = clock
    monkeypatch.setattr(time, "monotonic", clock)
    monkeypatch.setattr(time, "sleep", lambda s: None)

    arduino = types.ModuleType("arduino")
    utils = types.ModuleType("arduino.app_utils")
    utils.App, utils.Bridge = FakeApp, mcu
    peripherals = types.ModuleType("arduino.app_peripherals")
    camera = types.ModuleType("arduino.app_peripherals.camera")
    camera.Camera = FakeCamera
    for name, module in {"arduino": arduino, "arduino.app_utils": utils,
                         "arduino.app_peripherals": peripherals, "arduino.app_peripherals.camera": camera}.items():
        monkeypatch.setitem(sys.modules, name, module)
    monkeypatch.syspath_prepend(str(MAIN.parent))

    app = runpy.run_path(str(MAIN), run_name="__main__")
    app["monitor"].telemetry.close()
    app["monitor"].notifier.close()
    supabase.close()
    telegram.close()


def test_main_sends_alarm_once_after_pollutant(tmp_path, monkeypatch):
    mcu, supabase, telegram = FakeMcu(), FakeSupabase(), FakeTelegram()
    run_main(tmp_path, monkeypatch, mcu, supabase, telegram)

    start = 1000.0
    assert mcu.heartbeats >= 100  # every 2 s over 210 s
    assert len(mcu.alarms) == 1
    assert TOXIC_AT < mcu.alarms[0] - start <= TOXIC_AT + 40
    assert mcu.state == 1  # MCU went NORMAL -> ALARM

    with open(tmp_path / "metrics.csv") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) >= 40
    assert "speed_mm_s" in rows[0]
    temps = [r["temp_c"] for r in rows]
    assert temps[0] == "" and "20.50" in temps and temps[-1] == ""  # NaN from the MCU is logged as empty
    states = [r["state"] for r in rows]
    assert states[0] == "LEARNING" and "ALARM" in states
    assert all(s in ("LEARNING", "NORMAL") for r, s in zip(rows, states) if float(r["t_end_s"]) <= TOXIC_AT)

    # Dashboard upload: every window and the key events reached "Supabase".
    assert len(supabase.readings()) == len(rows)
    assert {r["state"] for r in supabase.readings()} >= {"LEARNING", "NORMAL", "ALARM"}
    # Annotated camera snapshots: saved on the board and sent to the dashboard.
    jpeg_magic = bytes([0xFF, 0xD8])
    assert (tmp_path / "snapshot.jpg").read_bytes()[:2] == jpeg_magic
    assert supabase.snapshots and base64.b64decode(supabase.snapshots[-1]["jpeg"])[:2] == jpeg_magic
    learned = [r for r in supabase.readings() if r["state"] != "LEARNING"]
    assert all(r["speed_baseline"] > 0 and r["speed_sigma"] > 0 for r in learned)
    assert all(r["speed_baseline"] is None for r in supabase.readings() if r["state"] == "LEARNING")
    uploaded = [r["temp_c"] for r in supabase.readings()]
    assert 20.5 in uploaded and uploaded[0] is None and uploaded[-1] is None
    event_types = [e["type"] for e in supabase.events()]
    assert event_types[0] == "START"
    for expected in ("MCU_FAILSAFE", "MCU_NORMAL", "TEMP_SENSOR_OK", "ALARM", "ALARM_SENT", "MCU_ALARM",
                     "TEMP_SENSOR_LOST"):
        assert expected in event_types, expected

    # Telegram: start message, then the alarm with the annotated photo. The fail-safe state the
    # MCU boots in is not reported (only a fail-safe while running is).
    kinds = [(method, text.split(":")[0]) for method, text, _ in telegram.calls]
    assert kinds[0] == ("sendMessage", "AquaSentinel started")
    alarm = [c for c in telegram.calls if "TOXICITY ALARM" in c[1]]
    assert len(alarm) == 1 and alarm[0][0] == "sendPhoto" and jpeg_magic in alarm[0][2]
    assert not any("Fail-safe" in text for _, text, _ in telegram.calls)


def test_camera_source_comes_from_the_environment_or_the_settings(tmp_path, monkeypatch):
    import aquasentinel.streamcam as streamcam

    run_main(tmp_path, monkeypatch, FakeMcu(), FakeSupabase(), FakeTelegram())
    assert FakeCamera.source is None  # default: App Lab picks the USB camera

    # An http(s) URL goes to the plain OpenCV stream camera: App Lab's IPCamera HEAD-checks it first.
    settings = []

    def stream_camera(url, width, esp32cam):
        settings.append(esp32cam)
        return FakeCamera(SIZE, FPS, source="stream:" + url)

    monkeypatch.setattr(streamcam, "StreamCamera", stream_camera)
    config = {"camera_source": "http://192.168.0.50:8080/video"}
    run_main(tmp_path, monkeypatch, FakeMcu(), FakeSupabase(), FakeTelegram(), extra=config)
    assert FakeCamera.source == "stream:http://192.168.0.50:8080/video"
    assert settings == [{"xclk": 10, "framesize": 10, "hmirror": 1}]  # older config.json
    for wanted in ({"framesize": 8}, None):
        run_main(tmp_path, monkeypatch, FakeMcu(), FakeSupabase(), FakeTelegram(), extra={**config, "esp32cam": wanted})
        assert settings[-1] == wanted

    monkeypatch.setenv("AQUASENTINEL_CAMERA", "rtsp://phone/stream")  # the environment wins, other schemes use App Lab's Camera
    run_main(tmp_path, monkeypatch, FakeMcu(), FakeSupabase(), FakeTelegram(), extra=config)
    assert FakeCamera.source == "rtsp://phone/stream"


def test_dashboard_reset_never_reopens_the_valve(tmp_path, monkeypatch):
    mcu, supabase, telegram = FakeMcu(), FakeSupabase(), FakeTelegram()
    # A team member presses "Reset" on the dashboard once the alarm is on.
    supabase.pending_commands = [{"command_id": 1, "command_type": "RESET", "requested_by": "member@lab.org",
                                  "requested_at": "2026-10-24T10:00:00Z"}]
    supabase.release_commands = lambda: mcu.state == 1
    run_main(tmp_path, monkeypatch, mcu, supabase, telegram)

    assert len(mcu.alarms) >= 1
    assert mcu.resets == []  # the board never asks the MCU to reopen on a remote request
    assert mcu.state == 1  # still ALARM: only the button on the device reopens the valve
    events = [(e["type"], e.get("detail")) for e in supabase.events()]
    event_types = [t for t, _ in events]
    assert ("REMOTE_RESET", "requested by member@lab.org") in events
    assert "REMOTE_RESET_ACK" in event_types
    after = event_types[event_types.index("REMOTE_RESET"):]
    assert "MCU_NORMAL" not in after and "RESET" not in after  # evidence is kept until a human resets


def test_button_after_a_dashboard_request_reopens_the_valve(tmp_path, monkeypatch):
    mcu, supabase, telegram = FakeMcu(), FakeSupabase(), FakeTelegram()
    supabase.pending_commands = [{"command_id": 1, "command_type": "RESET", "requested_by": "member@lab.org",
                                  "requested_at": "2026-10-24T10:00:00Z"}]
    supabase.release_commands = lambda: mcu.state == 1
    real_call = mcu.call

    def call_with_button(name, *args, timeout=10):
        out = real_call(name, *args, timeout=timeout)
        # The operator walks to the device and presses the button after the acknowledgement.
        if name == "heartbeat" and mcu.state == 1 and any(e["type"] == "REMOTE_RESET_ACK" for e in supabase.events()):
            mcu.press_button()
        return out

    mcu.call = call_with_button
    run_main(tmp_path, monkeypatch, mcu, supabase, telegram)
    event_types = [e["type"] for e in supabase.events()]
    after = event_types[event_types.index("REMOTE_RESET_ACK"):]
    assert "MCU_NORMAL" in after and "RESET" in after  # valve open again, detector evidence cleared
    assert any("Back to normal" in text for _, text, _ in telegram.calls)


def test_alarm_is_repeated_after_an_mcu_restart(tmp_path, monkeypatch):
    """The MCU restarts during an alarm (power glitch): it boots in FAILSAFE without the alarm.
    main.py repeats the alarm, so the board shows ALARM again and a press of the button is a
    decision about an alarm, not about a plain fail-safe."""
    mcu, supabase, telegram = FakeMcu(), FakeSupabase(), FakeTelegram()
    real_call = mcu.call
    restarted = []

    def call_with_restart(name, *args, timeout=10):
        if name == "heartbeat" and mcu.state == 1 and not restarted:
            restarted.append(mcu.clock.t)
            mcu.restart()
        return real_call(name, *args, timeout=timeout)

    mcu.call = call_with_restart
    run_main(tmp_path, monkeypatch, mcu, supabase, telegram)
    assert restarted
    assert len(mcu.alarms) >= 2 and mcu.alarms[-1] >= restarted[0]  # sent again after the restart
    assert mcu.latched and mcu.state == 1  # ALARM again, valve closed
    assert mcu.resets == []
    event_types = [e["type"] for e in supabase.events()]
    after = event_types[event_types.index("ALARM_SENT"):]
    assert "MCU_FAILSAFE" in after and "MCU_ALARM" in after[after.index("MCU_FAILSAFE"):]
    assert "RESET" not in after  # detector evidence kept: nobody pressed the button


def test_lost_camera_closes_the_valve(tmp_path, monkeypatch):
    monkeypatch.setattr(FakeCamera, "blank", (60.0, 105.0))
    mcu, supabase, telegram = FakeMcu(), FakeSupabase(), FakeTelegram()
    run_main(tmp_path, monkeypatch, mcu, supabase, telegram)
    start = 1000.0

    events = [(e["type"], e.get("detail") or "") for e in supabase.events()]
    types_ = [t for t, _ in events]
    lost = types_.index("MONITOR_LOST")
    assert "no camera image" in events[lost][1]
    assert "MCU_FAILSAFE" in types_[lost:] and "MONITOR_OK" in types_[lost:]
    # Monitoring is lost 10 s into the gap and heartbeats stop; the MCU's watchdog closes the valve
    # within 6 s (6 s after the last heartbeat, which was sent up to 2 s earlier).
    assert len(mcu.failsafes) == 1 and 60 + 10 < mcu.failsafes[0] - start <= 60 + 10 + 6
    silent = [t - start for t in mcu.heartbeat_times if 72 <= t - start <= 104]
    assert silent == []
    assert mcu.state == (1 if mcu.latched else 2)  # images came back, but the valve stays closed until a human resets (ALARM if one was latched)
    texts = [text for _, text, _ in telegram.calls]
    assert sum("Monitoring lost" in t for t in texts) == 1 and any("Monitoring is back" in t for t in texts)
    assert not any("Fail-safe" in t for t in texts)  # the monitoring message already explains it


def test_no_animals_visible_closes_the_valve(tmp_path, monkeypatch):
    monkeypatch.setattr(FakeCamera, "empty", (60.0, 150.0))
    mcu, supabase, telegram = FakeMcu(), FakeSupabase(), FakeTelegram()
    run_main(tmp_path, monkeypatch, mcu, supabase, telegram)
    start = 1000.0

    events = [(e["type"], e.get("detail") or "") for e in supabase.events()]
    types_ = [t for t, _ in events]
    lost = types_.index("MONITOR_LOST")
    assert "too few animals visible" in events[lost][1]
    assert "NO_DATA" in types_[:lost]
    assert len(mcu.failsafes) == 1 and 60 + 30 <= mcu.failsafes[0] - start <= 60 + 30 + 20
    assert "MONITOR_OK" in types_[lost:]  # animals visible again after 150 s
    assert mcu.state == (1 if mcu.latched else 2)  # closed; ALARM if one was latched


def test_thresholds_and_pump_pulses_from_config(tmp_path, monkeypatch):
    mcu, supabase, telegram = FakeMcu(), FakeSupabase(), FakeTelegram()
    run_main(tmp_path, monkeypatch, mcu, supabase, telegram,
             extra={"h_warning": 5.0, "h_alarm": 9.5, "pump_on_s": 3, "pump_period_s": 60})
    assert mcu.pump == (3000, 60000)  # sent to the MCU as milliseconds
    readings = supabase.readings()
    assert readings and all(r["h_warning"] == 5.0 and r["h_alarm"] == 9.5 for r in readings)
    assert len(mcu.alarms) == 1  # the pollutant still raises the alarm with the higher threshold


def test_bad_thresholds_stop_the_app(tmp_path, monkeypatch):
    import pytest

    mcu, supabase, telegram = FakeMcu(), FakeSupabase(), FakeTelegram()
    with pytest.raises(SystemExit, match="h_warning < h_alarm"):
        run_main(tmp_path, monkeypatch, mcu, supabase, telegram, extra={"h_warning": 8, "h_alarm": 7})
    supabase.close()
    telegram.close()


def test_frozen_camera_closes_the_valve(tmp_path, monkeypatch):
    monkeypatch.setattr(FakeCamera, "frozen", (60.0, 105.0))  # frames arrive, but all the same picture
    mcu, supabase, telegram = FakeMcu(), FakeSupabase(), FakeTelegram()
    run_main(tmp_path, monkeypatch, mcu, supabase, telegram)
    start = 1000.0

    events = [(e["type"], e.get("detail") or "") for e in supabase.events()]
    types_ = [t for t, _ in events]
    lost = types_.index("MONITOR_LOST")
    assert "camera image frozen" in events[lost][1]
    assert len(mcu.failsafes) == 1 and 60 + 10 < mcu.failsafes[0] - start <= 60 + 10 + 6
    assert mcu.state == (1 if mcu.latched else 2)  # the picture moves again, but the valve stays closed until a human resets it (ALARM if one was latched)


def test_windows_after_a_pump_pulse_are_not_judged(tmp_path, monkeypatch):
    mcu, supabase, telegram = FakeMcu(), FakeSupabase(), FakeTelegram()
    run_main(tmp_path, monkeypatch, mcu, supabase, telegram,
             extra={"pump_on_s": 3, "pump_period_s": 60, "pump_settle_s": 8})
    with open(tmp_path / "metrics.csv") as f:
        rows = list(csv.DictReader(f))
    # While the valve is open the pump pulses. A window is kept only when its end is at least
    # window (5 s) + settle (8 s) + pulse (3 s) into the minute. After the alarm the pump is off for good.
    ends = [float(r["t_end_s"]) for r in rows if r["mcu_state"] == "NORMAL"]
    assert ends and all(e % 60 >= 16 - 0.5 for e in ends), [e % 60 for e in ends]
    assert len(ends) < TOXIC_AT / 5 * 0.8  # a fifth or more of the windows before the alarm were skipped


def test_pump_pulses_too_close_for_a_clean_window_stop_the_app(tmp_path, monkeypatch):
    import pytest

    mcu, supabase, telegram = FakeMcu(), FakeSupabase(), FakeTelegram()
    with pytest.raises(SystemExit, match="pump_settle_s"):
        run_main(tmp_path, monkeypatch, mcu, supabase, telegram,
                 extra={"pump_on_s": 3, "pump_period_s": 10, "pump_settle_s": 8})
    supabase.close()
    telegram.close()


def test_a_sparse_stream_is_not_judged_and_then_closes_the_valve(tmp_path, monkeypatch):
    """Frames keep coming (no blind timeout), but only 3 per second: too few to measure speeds."""
    real_capture = FakeCamera.capture

    def sparse(self):
        out = real_capture(self)
        if 60.0 <= self.t < 150.0 and round(self.t * FPS) % 5:
            return None
        return out

    monkeypatch.setattr(FakeCamera, "capture", sparse)
    mcu, supabase, telegram = FakeMcu(), FakeSupabase(), FakeTelegram()
    run_main(tmp_path, monkeypatch, mcu, supabase, telegram)
    start = 1000.0

    events = [(e["type"], e.get("detail") or "") for e in supabase.events()]
    types_ = [t for t, _ in events]
    bad = types_.index("STREAM_UNUSABLE")
    assert "FPS" in events[bad][1]
    lost = types_.index("MONITOR_LOST")
    assert lost > bad and "camera stream unusable" in events[lost][1]
    assert len(mcu.failsafes) == 1 and 60 + 30 <= mcu.failsafes[0] - start <= 60 + 5 + 30 + 20
    assert "STREAM_OK" in types_[lost:] and "MONITOR_OK" in types_[lost:]
    assert mcu.state == (1 if mcu.latched else 2)  # the stream recovered, but the valve stays closed until a human resets it (ALARM if one was latched)
    with open(tmp_path / "metrics.csv") as f:
        ends = [float(r["t_end_s"]) for r in csv.DictReader(f)]
    assert not [e for e in ends if 66 <= e <= 149]  # none of the sparse windows reached the detector


def test_frames_are_measured_at_their_arrival_time(tmp_path, monkeypatch):
    """A stream camera stamps each frame when it arrived; the pipeline must use that time."""
    from aquasentinel import pipeline

    seen = []
    real_process = pipeline.Pipeline.process
    monkeypatch.setattr(pipeline.Pipeline, "process",
                        lambda self, t_s, frame: seen.append(t_s) or real_process(self, t_s, frame))
    real_capture = FakeCamera.capture

    def stamped(self):
        out = real_capture(self)
        self.lag = 0.05 if getattr(self, "lag", 0.02) == 0.02 else 0.02  # arrived 20 or 50 ms before the app took it
        self.frame_time = FakeCamera.clock.t - self.lag
        stamps.append(self.frame_time - 1000.0)
        return out

    stamps = []
    monkeypatch.setattr(FakeCamera, "capture", stamped)
    run_main(tmp_path, monkeypatch, FakeMcu(), FakeSupabase(), FakeTelegram())
    assert len(seen) > 100
    assert np.allclose(seen, stamps[:len(seen)])  # exactly the supplied stamps, varying lag and all


def test_bad_stream_limits_stop_the_app(tmp_path, monkeypatch):
    import pytest

    mcu, supabase, telegram = FakeMcu(), FakeSupabase(), FakeTelegram()
    with pytest.raises(SystemExit, match="stream_min_fps"):
        run_main(tmp_path, monkeypatch, mcu, supabase, telegram, extra={"stream_min_fps": 0})
    supabase.close()
    telegram.close()
