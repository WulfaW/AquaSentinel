"""vision/laptop_board.py: the real main.py on a laptop, with stand-ins for the MCU and camera."""

import csv
import json
import hashlib
import sys

import pytest

import laptop_board
from laptop_board import FakeMcu


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def test_fake_mcu_follows_the_safety_rules():
    clock = Clock()
    mcu = FakeMcu(clock, auto_reset=False)
    assert mcu.call("get_state") == 2  # boots in fail-safe
    mcu.press_button()
    assert mcu.state == 2  # no heartbeat yet: refused
    mcu.call("heartbeat")
    mcu.press_button()
    assert mcu.state == 0
    mcu.call("raise_alarm")
    assert mcu.state == 1
    clock.t = 5.0
    mcu.call("heartbeat")
    with pytest.raises(ValueError):
        mcu.call("request_reset")  # no such RPC: nothing on Linux reopens the valve
    assert mcu.state == 1
    clock.t = 15.0
    assert mcu.call("get_state") == 2  # 6 s without a heartbeat
    mcu.call("heartbeat")
    assert mcu.call("get_state") == 1  # Linux back: the latched alarm shows again
    mcu.press_button()
    assert mcu.state == 0
    clock.t = 30.0
    assert mcu.call("get_state") == 2
    mcu.call("heartbeat")
    assert mcu.call("get_state") == 2  # no alarm latched: a plain fail-safe until a human resets


def test_freeze_drops_heartbeats_until_failsafe():
    clock = Clock()
    mcu = FakeMcu(clock)
    mcu.call("heartbeat")
    assert mcu.state == 0  # auto reset at start-up
    mcu.freeze(15)
    for t in range(2, 14, 2):
        clock.t = float(t)
        mcu.call("heartbeat")
    assert mcu.call("get_state") == 2
    clock.t = 16.0
    mcu.call("heartbeat")
    mcu.press_button()
    assert mcu.state == 0


def test_register_keeps_the_secret_out_of_the_sql(tmp_path):
    path, sql = laptop_board.register(tmp_path, "laptop-test")
    key = path.read_text().strip()
    assert len(key) == 64
    assert key not in sql and hashlib.sha256(key.encode()).hexdigest() in sql
    assert "'laptop-test'" in sql
    _, again = laptop_board.register(tmp_path, "laptop-test")
    assert again == sql  # the same secret is reused


def test_upload_needs_a_registered_device(tmp_path, monkeypatch):
    env = tmp_path / ".env.local"
    env.write_text("NEXT_PUBLIC_SUPABASE_URL=https://x.supabase.co\nNEXT_PUBLIC_SUPABASE_KEY=sb_publishable_x\n")
    monkeypatch.setattr(laptop_board, "ENV_LOCAL", env)
    with pytest.raises(SystemExit, match="--register"):
        laptop_board.main(["--synthetic", "--seconds", "1", "--home", str(tmp_path), "--data", str(tmp_path / "d")])


def test_fast_synthetic_run_raises_the_alarm(tmp_path):
    modules_before = set(sys.modules)
    summary = laptop_board.main([
        "--synthetic", "--offline", "--fast", "--seconds", "240", "--toxic-at", "150",
        "--learn-windows", "9", "--size", "320x240", "--data", str(tmp_path), "--home", str(tmp_path)])
    assert summary["detector"] == "ALARM"
    assert summary["mcu"].startswith("ALARM")
    with open(tmp_path / "metrics.csv") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) >= 20
    assert rows[0]["state"] == "LEARNING" and rows[-1]["mcu_state"] == "ALARM"
    assert {r["temp_c"] for r in rows[1:]} != {""}  # the stand-in MCU reports a temperature
    assert (tmp_path / "snapshot.jpg").exists()
    assert "arduino" not in sys.modules or "arduino" in modules_before  # stand-ins removed again


def test_telegram_settings_from_telegram_setup(tmp_path):
    (tmp_path / "telegram.json").write_text(json.dumps({"bot_token": "T", "chat_id": -100123, "lang": "en"}))
    args = laptop_board.parse_args(["--offline", "--home", str(tmp_path)])
    config = laptop_board.build_config(args, tmp_path / "d", (320, 240), 15.0, 0.05)
    assert config["telegram_bot_token"] == "T" and config["telegram_chat_id"] == "-100123"
    assert config["notify_lang"] == "en"
    quiet = laptop_board.parse_args(["--offline", "--no-telegram", "--home", str(tmp_path)])
    assert laptop_board.build_config(quiet, tmp_path / "e", (320, 240), 15.0, 0.05)["telegram_bot_token"] == ""
