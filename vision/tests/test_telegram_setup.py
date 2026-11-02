"""scripts/telegram_setup.py against a stand-in Telegram API."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import telegram_setup  # noqa: E402
from telegram_setup import TelegramError  # noqa: E402

TOKEN = "123456789:AA" + "b" * 33


class FakeApi:
    def __init__(self, batches):
        self.batches = list(batches)  # one list of updates per getUpdates call
        self.sent = []

    def __call__(self, method, params=None):
        if method == "getMe":
            return {"username": "aquasentinel_bot"}
        if method == "getUpdates":
            return self.batches.pop(0) if self.batches else []
        if method == "sendMessage":
            self.sent.append(params)
            return {}
        raise AssertionError(method)


def added_to(chat_id, title, update_id=1):
    return {"update_id": update_id,
            "my_chat_member": {"chat": {"id": chat_id, "title": title, "type": "supergroup"}}}


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        self.t += 3
        return self.t


def test_finds_the_group_sends_a_test_and_saves(tmp_path):
    api = FakeApi([[], [added_to(-100123, "AquaSentinel ekip")]])
    path, chat_id = telegram_setup.setup(api, home=tmp_path, read_token=lambda: TOKEN, now=Clock())
    assert chat_id == -100123
    assert api.sent[0]["chat_id"] == -100123 and "AquaSentinel" in api.sent[0]["text"]
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved["bot_token"] == TOKEN and saved["chat_id"] == -100123 and saved["lang"] == "tr"


def test_private_chats_are_ignored_and_supergroup_migration_followed():
    updates = [
        {"update_id": 1, "message": {"chat": {"id": 42, "type": "private"}}},
        {"update_id": 2, "message": {"chat": {"id": -555, "title": "Team", "type": "group"},
                                     "migrate_to_chat_id": -100555}},
    ]
    assert telegram_setup.groups_in(updates) == {-100555: "Team"}


def test_asks_which_group_when_there_are_several(tmp_path):
    api = FakeApi([[added_to(-1001, "Family", 1), added_to(-1002, "AquaSentinel", 2)]])
    _, chat_id = telegram_setup.setup(api, home=tmp_path, read_token=lambda: TOKEN, ask=lambda _: "2", now=Clock())
    assert chat_id == -1002


def test_gives_up_when_the_bot_is_never_added(tmp_path):
    with pytest.raises(TelegramError, match="in time"):
        telegram_setup.setup(FakeApi([]), home=tmp_path, read_token=lambda: TOKEN, timeout_s=9, now=Clock())
    assert not (tmp_path / "telegram.json").exists()


def test_token_format():
    assert telegram_setup.TOKEN_RE.match(TOKEN)
    assert not telegram_setup.TOKEN_RE.match("https://t.me/aquasentinel_bot")
