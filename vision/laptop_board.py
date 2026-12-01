"""Run the real board app (app/python/main.py) on this laptop, before the UNO Q exists.

Stand-ins replace the three things only the board has:
  - the microcontroller: same rules as app/sketch/safety.h (boots in fail-safe, 6 s
    heartbeat watchdog, alarm latched, reset only while Linux is alive),
  - the camera: a synthetic video with a pollutant, a recorded video, or the webcam,
    played in real time,
  - App Lab's App.run loop.

Everything else is the real thing: the pipeline, the detector, the uploads to Supabase
(as a separate test device), Telegram, reset requests from the dashboard.

    python vision/laptop_board.py --register                 # once: test device secret + SQL
    python vision/laptop_board.py --synthetic                # pollutant arrives after 10 min
    python vision/laptop_board.py --video lab.mp4 --background empty.mp4 --mm-per-px 0.021
    python vision/laptop_board.py --webcam 0 --offline

While it runs, type a letter and Enter:
    r  press the reset button on the "board"
    s  Linux freezes for 15 s (no heartbeats): the valve controller goes to fail-safe
    q  quit

Data (settings, metrics.csv, snapshot.jpg, outbox) goes to ~/.aquasentinel/laptop-board/<device>/,
outside the repo. The test device's secret is ~/.aquasentinel/<device>-device-key.txt.
"""

import argparse
import hashlib
import json
import math
import os
import random
import runpy
import secrets
import sys
import threading
import time
import types
from pathlib import Path

import cv2

import synthetic
from replay import sample_frames

ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT / "app" / "python" / "main.py"
ENV_LOCAL = ROOT / "dashboard" / ".env.local"
HOME = Path.home() / ".aquasentinel"
HEARTBEAT_TIMEOUT_S = 6.0  # app/sketch/safety.h: HEARTBEAT_TIMEOUT_MS
STATE_NAMES = {0: "NORMAL (valve open)", 1: "ALARM (valve closed)", 2: "FAILSAFE (valve closed)"}


def say(text):
    print(f"[laptop board] {text}", flush=True)


class FakeMcu:
    """The microcontroller's rules (app/sketch/safety.h) as main.py sees them over Bridge."""

    def __init__(self, clock, temp_c=20.5, auto_reset=True):
        self.clock = clock
        self.temp_c = temp_c
        self.auto_reset = auto_reset  # the operator presses reset once Linux is up
        self.state = 2
        self.latched = False  # alarm kept through a fail-safe, like safety.h
        self.last_heartbeat = None
        self.silent_until = -math.inf
        self.lock = threading.Lock()

    def fresh(self):
        return self.last_heartbeat is not None and self.clock() - self.last_heartbeat < HEARTBEAT_TIMEOUT_S

    def _set(self, state, why):
        if state != self.state:
            self.state = state
            say(f"MCU -> {STATE_NAMES[state]}: {why}")

    def _tick(self):
        if not self.fresh():
            if self.state != 2:
                self._set(2, "no heartbeat for 6 s")
        elif self.state == 2 and self.latched:
            self._set(1, "Linux back, alarm still latched")

    def press_button(self):
        with self.lock:
            self._tick()
            if self.fresh():
                self.latched = False
                self._set(0, "reset accepted")
            else:
                say("reset refused: no fresh heartbeat from Linux")

    def freeze(self, seconds=15.0):
        with self.lock:
            self.silent_until = self.clock() + seconds
        say(f"Linux frozen for {seconds:g} s: heartbeats are dropped")

    def call(self, name, *args, timeout=10):
        with self.lock:
            self._tick()
            if name == "heartbeat":
                if self.clock() < self.silent_until:
                    return None
                self.last_heartbeat = self.clock()
                if self.auto_reset:
                    self.auto_reset = False
                    self._set(0, "reset button pressed at start-up")
            elif name == "get_state":
                return self.state
            elif name == "get_temperature":
                return self.temp_c + random.gauss(0, 0.02) if self.temp_c is not None else float("nan")
            elif name == "raise_alarm":
                self.latched = True
                if self.fresh():
                    self._set(1, "alarm from the detector")
            elif name == "set_pump":
                return True  # no pump on a laptop
            else:  # e.g. request_reset, removed from the sketch: only the button reopens (#54)
                raise ValueError(f"method not found: {name}")
            return None


class Stop(StopIteration):
    """Raised by the camera when the video ends or the user quits."""


def camera_class(frames, fps, fast, clock, stop):
    """App Lab's Camera, fed from an iterator of BGR frames at the video's frame rate."""

    class LaptopCamera:
        def __init__(self, resolution, fps=None):
            self.resolution = tuple(resolution)
            self.next_t = None

        def start(self):
            pass

        def capture(self):
            if stop.is_set():
                raise Stop
            if fast:
                clock.t += 1 / fps
            else:  # real time, so speeds, windows and upload times are true
                now = time.monotonic()
                self.next_t = now if self.next_t is None else self.next_t + 1 / fps
                if self.next_t > now:
                    time.sleep(self.next_t - now)
                elif now - self.next_t > 1.0:
                    self.next_t = now  # laptop fell behind: don't try to catch up
            try:
                frame = next(frames)
            except StopIteration:
                raise Stop from None
            if (frame.shape[1], frame.shape[0]) != self.resolution:
                frame = cv2.resize(frame, self.resolution, interpolation=cv2.INTER_AREA)
            return frame

    return LaptopCamera


class FakeApp:
    @staticmethod
    def run(user_loop):
        try:
            while True:
                user_loop()
        except (Stop, KeyboardInterrupt):
            pass


class VirtualClock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def read_env_local():
    """Project URL and publishable key from dashboard/.env.local (public values)."""
    values = {}
    if ENV_LOCAL.exists():
        for line in ENV_LOCAL.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                key, value = line.split("=", 1)
                values[key.strip()] = value.strip()
    return values.get("NEXT_PUBLIC_SUPABASE_URL", ""), values.get("NEXT_PUBLIC_SUPABASE_KEY", "")


def key_file(home, device):
    return home / f"{device}-device-key.txt"


def register(home, device, location="Laptop test"):
    """Create the test device's secret (never printed) and return the SQL that registers it."""
    path = key_file(home, device)
    home.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(secrets.token_hex(32) + "\n", encoding="ascii")
    key_hash = hashlib.sha256(path.read_text(encoding="ascii").strip().encode()).hexdigest()
    sql = ("insert into public.devices (name, location, key_hash)\n"
           f"values ('{device}', '{location}', '{key_hash}')\n"
           "on conflict (name) do update set key_hash = excluded.key_hash;\n")
    return path, sql


def frame_source(args):
    """(frames iterator, fps, (width, height), background or None, default mm_per_px)."""
    if args.synthetic:
        width, height = args.size
        frames = (f for f, _ in synthetic.render(
            n_moving=10, n_still=2, speed_px_s=40.0, fps=args.fps or 15.0, seconds=args.seconds,
            size=(width, height), speed_jitter=0.2, toxic_at_s=args.toxic_at, toxic_ramp_s=40.0, seed=args.seed))
        return frames, args.fps or 15.0, (width, height), synthetic.background_frame((width, height)), 0.05

    source = str(args.video) if args.video else args.webcam
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        sys.exit(f"cannot open {'video ' + str(args.video) if args.video else 'webcam ' + str(args.webcam)}")
    fps = args.fps or cap.get(cv2.CAP_PROP_FPS) or 15.0
    width, height = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    scale = 1.0
    if args.width and args.width != width:
        scale = width / args.width
        width, height = args.width, round(height / scale)

    def frames():
        while True:
            ok, frame = cap.read()
            if not ok:
                if args.video and args.loop:
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    continue
                return
            yield frame

    background = None
    if args.video:
        if not args.background:
            say("no --background: using the median of the video itself (animals that never move are missed)")
        bg = sample_frames(args.background or args.video, 50, args.width)
        from aquasentinel import median_background
        background = median_background(bg)
    mm = args.mm_per_px * scale if args.mm_per_px else None
    return frames(), fps, (width, height), background, mm


def build_config(args, data, resolution, fps, mm_per_px):
    config_path = data / "config.json"
    config = json.loads(config_path.read_text()) if config_path.exists() else {}  # keeps Telegram settings
    config.update({
        "resolution": list(resolution), "fps": fps, "mm_per_px": mm_per_px,
        "window_s": args.window_s, "learn_windows": args.learn_windows,
        "capture_background": args.webcam is not None,
    })
    if args.offline:
        config.update({"supabase_url": "", "supabase_key": "", "device_name": "", "device_key": ""})
    else:
        url, key = read_env_local()
        path = key_file(args.home, args.device)
        if not (url and key):
            sys.exit(f"no Supabase settings in {ENV_LOCAL}; use --offline or set them up (dashboard/README.md)")
        if not path.exists():
            sys.exit(f"no secret for '{args.device}' yet: run with --register first")
        config.update({"supabase_url": url, "supabase_key": key, "device_name": args.device,
                       "device_key": path.read_text(encoding="ascii").strip()})
    telegram = args.home / "telegram.json"  # from scripts/telegram_setup.py
    if telegram.exists() and not args.no_telegram:
        t = json.loads(telegram.read_text(encoding="utf-8"))
        config.update({"telegram_bot_token": t["bot_token"], "telegram_chat_id": str(t["chat_id"]),
                       "notify_lang": t.get("lang", "tr")})
    if args.fast or args.no_telegram:  # virtual time: nothing may leave the laptop
        config.update({"telegram_bot_token": "", "telegram_chat_id": ""})
    data.mkdir(parents=True, exist_ok=True)
    config_path.write_text(json.dumps(config, indent=2))
    return config


def keyboard(mcu, stop):
    for line in sys.stdin:
        command = line.strip().lower()
        if command == "r":
            mcu.press_button()
        elif command == "s":
            mcu.freeze()
        elif command == "q":
            stop.set()
            return
        elif command:
            say("keys: r = reset button, s = Linux freezes 15 s, q = quit")


def parse_args(argv):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    source = p.add_mutually_exclusive_group()
    source.add_argument("--synthetic", action="store_true", help="synthetic Daphnia with a pollutant (default)")
    source.add_argument("--video", type=Path, help="recorded video of the flow cell")
    source.add_argument("--webcam", type=int, help="webcam index (the background is captured at start)")
    p.add_argument("--register", action="store_true", help="create the test device's secret and print the SQL")
    p.add_argument("--device", default="laptop-test", help="device name in Supabase (default laptop-test)")
    p.add_argument("--offline", action="store_true", help="don't upload to Supabase")
    p.add_argument("--no-telegram", action="store_true", help="don't send Telegram messages")
    p.add_argument("--background", type=Path, help="video of the empty cell (with --video)")
    p.add_argument("--mm-per-px", type=float, help="scale at the video's own resolution (vision/calibrate.py)")
    p.add_argument("--width", type=int, help="resize video frames to this width")
    p.add_argument("--fps", type=float, help="frame rate (default: the video's, 15 for synthetic)")
    p.add_argument("--loop", action="store_true", help="play the video in a loop")
    p.add_argument("--seconds", type=float, default=1200, help="synthetic: length (default 1200 s)")
    p.add_argument("--toxic-at", type=float, default=600, help="synthetic: pollutant arrives (default 600 s)")
    p.add_argument("--size", type=lambda s: tuple(int(v) for v in s.lower().split("x")), default=(640, 480),
                   help="synthetic: frame size (default 640x480)")
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--window-s", type=float, default=10.0)
    p.add_argument("--learn-windows", type=int, default=30, help="baseline windows (default 30 = 5 min)")
    p.add_argument("--temp", type=float, default=20.5, help="water temperature the MCU reports (nan = no sensor)")
    p.add_argument("--no-auto-reset", action="store_true", help="stay in fail-safe until you press r")
    p.add_argument("--fast", action="store_true", help="as fast as possible on virtual time (offline only)")
    p.add_argument("--data", type=Path, help="data folder (default ~/.aquasentinel/laptop-board/<device>)")
    p.add_argument("--home", type=Path, default=HOME, help=argparse.SUPPRESS)
    args = p.parse_args(argv)
    if not (args.video or args.webcam is not None):
        args.synthetic = True
    if args.fast and not args.offline:
        p.error("--fast only works with --offline (its clock is not real time)")
    if math.isnan(args.temp):
        args.temp = None
    return args


def main(argv=None):
    args = parse_args(argv)
    if args.register:
        path, sql = register(args.home, args.device)
        say(f"secret for '{args.device}' is in {path} (not shown). Run this in Supabase's SQL Editor:\n")
        print(sql)
        return None

    data = args.data or args.home / "laptop-board" / args.device
    frames, fps, resolution, background, mm_per_px = frame_source(args)
    config = build_config(args, data, resolution, fps, mm_per_px)
    if background is not None:
        cv2.imwrite(str(data / "background.png"), background)

    clock = VirtualClock() if args.fast else time.monotonic
    stop = threading.Event()
    mcu = FakeMcu(clock, temp_c=args.temp, auto_reset=not args.no_auto_reset)
    if sys.stdin.isatty() and not args.fast:
        threading.Thread(target=keyboard, args=(mcu, stop), daemon=True).start()
        say("keys: r = reset button, s = Linux freezes 15 s, q = quit (then Enter)")

    utils = types.ModuleType("arduino.app_utils")
    utils.App, utils.Bridge = FakeApp, mcu
    camera = types.ModuleType("arduino.app_peripherals.camera")
    camera.Camera = camera_class(frames, fps, args.fast, clock, stop)
    fakes = {"arduino": types.ModuleType("arduino"), "arduino.app_utils": utils,
             "arduino.app_peripherals": types.ModuleType("arduino.app_peripherals"),
             "arduino.app_peripherals.camera": camera}
    saved = {name: sys.modules.get(name) for name in fakes}
    saved_env, saved_time = os.environ.get("AQUASENTINEL_DATA"), (time.monotonic, time.sleep)
    sys.modules.update(fakes)
    os.environ["AQUASENTINEL_DATA"] = str(data)
    sys.path.insert(0, str(MAIN.parent))
    if args.fast:
        time.monotonic, time.sleep = clock, (lambda s: None)
    upload = f"uploading as '{args.device}'" if config["device_name"] else "offline"
    say(f"{resolution[0]}x{resolution[1]} at {fps:g} FPS, {upload}, data in {data}")
    try:
        app = runpy.run_path(str(MAIN), run_name="__main__")
    finally:
        time.monotonic, time.sleep = saved_time
        sys.path.remove(str(MAIN.parent))
        for name, module in saved.items():
            if module is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = module
        if saved_env is None:
            os.environ.pop("AQUASENTINEL_DATA", None)
        else:
            os.environ["AQUASENTINEL_DATA"] = saved_env

    monitor = app["monitor"]
    monitor.log_file.close()
    for service in (monitor.telemetry, monitor.notifier):
        if service:
            service.close()
    summary = {"data": data, "detector": monitor.state.value if monitor.state else None,
               "mcu": STATE_NAMES[mcu.state]}
    say(f"stopped. Detector: {summary['detector']}, valve controller: {summary['mcu']}. "
        f"Metrics: {data / 'metrics.csv'}")
    return summary


if __name__ == "__main__":
    main()
