"""scripts/deploy_board.py against a stand-in board: what it sends, and that secrets stay out of commands."""

import gzip
import io
import json
import sys
import tarfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import deploy_board  # noqa: E402

SECRET = "f" * 64
TOKEN = "123456789:AA" + "b" * 33


class FakeBoard(deploy_board.Board):
    """Records every command and its input; answers `cat config.json` with the board's file."""

    def __init__(self, config_on_board=None):
        super().__init__("arduino@aquasentinel")
        self.config_on_board = config_on_board
        self.calls = []

    def run(self, command, data=None, check=True, stream=False):
        self.calls.append((command, data))
        if command.startswith("cat ") and self.config_on_board is not None:
            return json.dumps(self.config_on_board)
        return ""


@pytest.fixture
def laptop(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    (home / "lab-1-device-key.txt").write_text(SECRET + "\n")
    env = tmp_path / ".env.local"
    env.write_text("NEXT_PUBLIC_SUPABASE_URL=https://x.supabase.co\nNEXT_PUBLIC_SUPABASE_KEY=sb_publishable_x\n")
    return home, env


def files_in(tarball):
    with tarfile.open(fileobj=io.BytesIO(gzip.decompress(tarball))) as tar:
        return set(tar.getnames())


def test_deploy_order_and_board_settings_kept(laptop):
    home, env = laptop
    board = FakeBoard({"mm_per_px": 0.021, "q10": 2.1, "device_key": "old"})
    config = deploy_board.deploy(board, "main", "lab-1", home, env)
    commands = [c for c, _ in board.calls]
    assert commands[0].startswith("cat ")
    assert "app stop" in commands[1]
    assert "tar -xzf -" in commands[2] and "rm -rf" in commands[2] and "/data" not in commands[2].split("rm -rf")[1]
    assert "config.json" in commands[3] and "umask 077" in commands[3]
    assert "app start" in commands[4]
    assert config["mm_per_px"] == 0.021 and config["q10"] == 2.1  # calibration on the board is kept
    assert config["device_key"] == SECRET and config["supabase_url"] == "https://x.supabase.co"
    written = json.loads(board.calls[3][1])
    assert written == config


def test_camera_url_is_written_and_usb_resets_it(laptop):
    home, env = laptop
    url = "http://192.168.0.50:8080/video"
    config = deploy_board.deploy(FakeBoard(), "main", "lab-1", home, env, camera_source=url)
    assert config["camera_source"] == url
    assert "camera_source" not in deploy_board.deploy(FakeBoard(), "main", "lab-1", home, env)  # not touched
    config = deploy_board.deploy(FakeBoard({"camera_source": url}), "main", "lab-1", home, env, camera_source="usb")
    assert config["camera_source"] is None


def test_secrets_never_in_a_command_line(laptop):
    home, env = laptop
    (home / "telegram.json").write_text(json.dumps({"bot_token": TOKEN, "chat_id": -100123}))
    board = FakeBoard()
    config = deploy_board.deploy(board, "main", "lab-1", home, env)
    assert config["telegram_bot_token"] == TOKEN and config["telegram_chat_id"] == "-100123"
    for command, _ in board.calls:
        assert SECRET not in command and TOKEN not in command
    printed = json.dumps(deploy_board.masked(config))
    assert SECRET not in printed and TOKEN not in printed and "<64 characters>" in printed


def test_code_upload_leaves_out_data_and_tests():
    names = files_in(deploy_board.app_tarball(deploy_board.APPS["main"][0]))
    assert {"app.yaml", "python/main.py", "sketch/sketch.ino", "sketch/safety.h"} <= names
    assert not any(n.startswith(("data/", "tests/")) or "__pycache__" in n for n in names)


def test_test_app_needs_no_settings(tmp_path):
    board = FakeBoard()
    assert deploy_board.deploy(board, "test", home=tmp_path, env_local=tmp_path / "none") is None
    commands = [c for c, _ in board.calls]
    assert not any("config.json" in c for c in commands)
    assert "aquasentinel-hw-test" in commands[-1] and "app start" in commands[-1]
    assert "app.yaml" in files_in(board.calls[1][1])


def test_missing_secret_stops_before_touching_the_board(tmp_path):
    env = tmp_path / ".env.local"
    env.write_text("NEXT_PUBLIC_SUPABASE_URL=https://x.supabase.co\nNEXT_PUBLIC_SUPABASE_KEY=k\n")
    board = FakeBoard()
    with pytest.raises(SystemExit, match="device secret"):
        deploy_board.deploy(board, "main", "lab-1", tmp_path, env)
    assert all(c.startswith("cat ") for c, _ in board.calls)  # only read, nothing changed


def test_dry_run_changes_nothing(laptop, capsys):
    home, env = laptop
    board = deploy_board.Board("arduino@aquasentinel", ssh=("definitely-not-ssh",), dry_run=True)
    deploy_board.deploy(board, "main", "lab-1", home, env)
    out = capsys.readouterr().out
    assert "would run on the board" in out and SECRET not in out
