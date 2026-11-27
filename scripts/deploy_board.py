"""Install the AquaSentinel app on the UNO Q and write its settings, in one command.

    python scripts/deploy_board.py                      # app + settings, over Tailscale, then start it
    python scripts/deploy_board.py --dry-run            # show what would happen, change nothing
    python scripts/deploy_board.py --test-app           # the component test app for issue #11 instead
    python scripts/deploy_board.py --logs               # follow the running app's log

What it does, over SSH (Tailscale or the local network):
  1. reads the board's current data/config.json, if any,
  2. stops the app,
  3. replaces the app's code (python/, sketch/, app.yaml); data/ on the board is never touched,
  4. writes data/config.json: the board's own settings (calibration, thresholds) are kept, and
     the Supabase settings, the device secret and the Telegram settings are filled in from
     this laptop,
  5. starts the app.

Where the settings come from (nothing secret is typed or shown):
  - Supabase URL and publishable key: dashboard/.env.local
  - device secret: ~/.aquasentinel/<device>-device-key.txt
  - Telegram: ~/.aquasentinel/telegram.json ({"bot_token": ..., "chat_id": ...}), if it exists
Secrets go to the board as the input of an SSH command, never in a command line.

The arduino-app-cli commands follow Arduino's documentation and haven't been tried on a board yet.
"""

import argparse
import gzip
import io
import json
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENV_LOCAL = ROOT / "dashboard" / ".env.local"
HOME = Path.home() / ".aquasentinel"
SECRET_FIELDS = ("device_key", "telegram_bot_token")
SKIP = {"data", "tests", "__pycache__", ".pytest_cache"}

APPS = {
    # name: (source folder, folder on the board under ~/ArduinoApps, needs settings)
    "main": (ROOT / "app", "aquasentinel", True),
    "test": (ROOT / "hardware" / "wiring" / "test-app", "aquasentinel-hw-test", False),
}


def say(text):
    print(f"[deploy] {text}", flush=True)


def read_env_local(path=ENV_LOCAL):
    values = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                key, value = line.split("=", 1)
                values[key.strip()] = value.strip()
    return values


def board_config(existing, device, home=HOME, env_local=ENV_LOCAL):
    """The board's settings with this laptop's connection settings filled in.
    Everything else on the board (mm_per_px, thresholds, q10, ...) is kept."""
    config = dict(existing)
    env = read_env_local(env_local)
    url, key = env.get("NEXT_PUBLIC_SUPABASE_URL", ""), env.get("NEXT_PUBLIC_SUPABASE_KEY", "")
    key_file = home / f"{device}-device-key.txt"
    missing = [what for what, ok in (
        (f"Supabase URL and key in {env_local}", url and key),
        (f"the device secret {key_file} (dashboard/README.md, 'Register the board')", key_file.exists()),
    ) if not ok]
    if missing:
        raise SystemExit("missing: " + "; ".join(missing))
    config.update({"supabase_url": url, "supabase_key": key, "device_name": device,
                   "device_key": key_file.read_text(encoding="ascii").strip()})
    telegram = home / "telegram.json"
    if telegram.exists():
        t = json.loads(telegram.read_text(encoding="utf-8"))
        config.update({"telegram_bot_token": t["bot_token"], "telegram_chat_id": str(t["chat_id"])})
        if t.get("lang"):
            config["notify_lang"] = t["lang"]
    return config


def masked(config):
    """For printing: secrets replaced by their length."""
    return {k: (f"<{len(v)} characters>" if k in SECRET_FIELDS and v else v) for k, v in config.items()}


def app_tarball(src):
    """The app folder as a .tar.gz, without data/, tests and caches."""
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as gz, tarfile.open(fileobj=gz, mode="w") as tar:
        for path in sorted(src.rglob("*")):
            rel = path.relative_to(src)
            if path.is_dir() or SKIP & set(rel.parts) or path.suffix == ".pyc":
                continue
            info = tar.gettarinfo(str(path), arcname=rel.as_posix())
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            info.mode = 0o644
            with open(path, "rb") as f:
                tar.addfile(info, f)
    return buf.getvalue()


class Board:
    """Runs shell commands on the board over SSH. Input (secrets, files) goes through stdin."""

    def __init__(self, target, ssh=("ssh",), dry_run=False):
        self.target = target
        self.ssh = list(ssh)
        self.dry_run = dry_run

    def run(self, command, data=None, check=True, stream=False):
        if self.dry_run:
            extra = f" (+ {len(data)} bytes of input)" if data else ""
            say(f"would run on the board: {command}{extra}")
            return ""
        result = subprocess.run(self.ssh + [self.target, command], input=data,
                                stdout=None if stream else subprocess.PIPE)
        if check and result.returncode != 0:
            raise SystemExit(f"failed on the board (exit {result.returncode}): {command}")
        return "" if stream else result.stdout.decode("utf-8", errors="replace")


def deploy(board, app="main", device="lab-1", home=HOME, env_local=ENV_LOCAL, start=True, camera_source=None):
    src, folder, needs_settings = APPS[app]
    path = f'"$HOME/ArduinoApps/{folder}"'
    say(f"{src.relative_to(ROOT)} -> ~/ArduinoApps/{folder} on {board.target}")

    config = None
    if needs_settings:
        raw = board.run(f"cat {path}/data/config.json 2>/dev/null || true")
        existing = json.loads(raw) if raw.strip() else {}
        config = board_config(existing, device, home, env_local)
        if camera_source:  # "usb" goes back to the USB camera
            config["camera_source"] = None if camera_source == "usb" else camera_source
        kept = sorted(set(existing) - {"supabase_url", "supabase_key", "device_name", "device_key",
                                       "telegram_bot_token", "telegram_chat_id"})
        say(f"settings: {len(existing)} on the board ({', '.join(kept) or 'none'} kept), "
            f"uploading as '{device}', Telegram {'on' if config.get('telegram_bot_token') else 'not set up'}")

    board.run(f"arduino-app-cli app stop {path} >/dev/null 2>&1 || true")
    tarball = app_tarball(src)
    board.run(f"mkdir -p {path}/data && rm -rf {path}/python {path}/sketch && tar -xzf - -C {path}", data=tarball)
    done = (lambda text: None) if board.dry_run else say
    done(f"code copied ({len(tarball) // 1024} KB)")
    if config is not None:
        board.run(f"umask 077 && cat > {path}/data/config.json", data=json.dumps(config, indent=2).encode())
        done("data/config.json written (readable only by the board's user)")
    if start:
        board.run(f"arduino-app-cli app start {path}")
        done(f"started. Log: python scripts/deploy_board.py --logs{' --test-app' if app == 'test' else ''}")
    return config


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--host", default="aquasentinel", help="board's Tailscale name or address (default aquasentinel)")
    p.add_argument("--user", default="arduino", help="user on the board (default arduino)")
    p.add_argument("--device", default="lab-1", help="device name registered in Supabase (default lab-1)")
    p.add_argument("--test-app", action="store_true", help="install the component test app instead (#11)")
    p.add_argument("--camera-url", metavar="URL",
                   help="camera stream for the board, e.g. http://192.168.x.x:8080/video from a phone's IP-camera "
                        "app (no password in the URL; 'usb' = back to the USB camera)")
    p.add_argument("--no-start", action="store_true", help="copy and configure, but don't start")
    p.add_argument("--logs", action="store_true", help="follow the app's log instead of deploying")
    p.add_argument("--dry-run", action="store_true", help="show the steps; change nothing on the board")
    p.add_argument("--show-settings", action="store_true", help="print the settings, secrets masked")
    args = p.parse_args(argv)

    board = Board(f"{args.user}@{args.host}", dry_run=args.dry_run)
    app = "test" if args.test_app else "main"
    if args.logs:
        folder = APPS[app][1]
        board.run(f'arduino-app-cli app logs "$HOME/ArduinoApps/{folder}" --all', check=False, stream=True)
        return
    config = deploy(board, app, args.device, start=not args.no_start, camera_source=args.camera_url)
    if config is not None and (args.show_settings or args.dry_run):
        print(json.dumps(masked(config), indent=2))


if __name__ == "__main__":
    sys.exit(main())
