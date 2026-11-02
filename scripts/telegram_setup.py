"""Set up the Telegram alerts in about 3 minutes, without the token ever leaving this laptop's terminal.

Before: in Telegram, message @BotFather -> /newbot -> pick a name. It replies with a token.

    python scripts/telegram_setup.py

It asks for the token (hidden while you paste it), checks it, waits until the bot has been
added to your team group, sends a test message there and saves the settings to
~/.aquasentinel/telegram.json. scripts/deploy_board.py and vision/laptop_board.py read them
from there. Afterwards it shows the two values for Supabase's Vault (offline alert).
"""

import getpass
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HOME = Path.home() / ".aquasentinel"
API = "https://api.telegram.org"
TOKEN_RE = re.compile(r"^\d{6,12}:[A-Za-z0-9_-]{30,}$")
GROUP_TYPES = ("group", "supergroup")


def say(text=""):
    print(text, flush=True)


class TelegramError(Exception):
    pass


def api_caller(token, api=API):
    def call(method, params=None):
        request = urllib.request.Request(
            f"{api}/bot{token}/{method}", data=json.dumps(params or {}).encode(),
            headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=40) as response:
                body = json.loads(response.read())
        except urllib.error.HTTPError as err:
            body = json.loads(err.read() or b"{}")
        except urllib.error.URLError as err:
            raise TelegramError(f"no connection to Telegram: {err.reason}") from None
        if not body.get("ok"):
            raise TelegramError(body.get("description", "unknown error"))
        return body["result"]
    return call


def groups_in(updates):
    """{chat id: title} of the groups the bot was added to or got a message in."""
    found = {}
    for update in updates:
        for key in ("message", "edited_message", "my_chat_member", "chat_member"):
            item = update.get(key)
            if not item:
                continue
            chat = item.get("chat", {})
            if chat.get("type") in GROUP_TYPES:
                found[chat["id"]] = chat.get("title", "?")
            # A group that becomes a supergroup gets a new id; the old one stops working.
            if item.get("migrate_to_chat_id"):
                found.pop(chat.get("id"), None)
                found[item["migrate_to_chat_id"]] = chat.get("title", "?")
    return found


def wait_for_group(call, username, timeout_s=300, poll_s=3, ask=input, now=time.monotonic):
    say(f"\nNow, in Telegram: add @{username} to your team group, then send /start@{username} in the group.")
    say("Waiting for it (up to 5 minutes)...")
    end, offset, groups = now() + timeout_s, None, {}
    while now() < end:
        updates = call("getUpdates", {"timeout": poll_s, **({"offset": offset} if offset else {})})
        if updates:
            offset = updates[-1]["update_id"] + 1
            groups.update(groups_in(updates))
        if groups:
            break
    if not groups:
        raise TelegramError("the bot wasn't added to a group in time; run this again")
    choices = list(groups.items())
    if len(choices) == 1:
        return choices[0]
    for i, (chat_id, title) in enumerate(choices, 1):
        say(f"  {i}. {title} ({chat_id})")
    pick = int(ask("Which group gets the alerts? Number: ").strip())
    return choices[pick - 1]


def setup(call, home=HOME, ask=input, read_token=None, lang="tr", **wait):
    me = call("getMe")
    username = me["username"]
    say(f"Token OK: this is @{username}.")
    chat_id, title = wait_for_group(call, username, ask=ask, **wait)
    say(f"Found the group '{title}' ({chat_id}).")
    call("sendMessage", {"chat_id": chat_id, "text":
                         "✅ AquaSentinel: Telegram uyarıları bu gruba gelecek.\n"
                         "✅ AquaSentinel: alerts will arrive in this group."})
    say("Test message sent: check the group.")
    home.mkdir(parents=True, exist_ok=True)
    path = home / "telegram.json"
    path.write_text(json.dumps({"bot_token": read_token(), "chat_id": chat_id, "lang": lang,
                                "bot": username, "group": title}, indent=2), encoding="utf-8")
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass
    return path, chat_id


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    lang = "en" if "--en" in argv else "tr"
    say(__doc__.split("\n\n")[1])
    token = getpass.getpass("\nPaste the bot token (it stays hidden), then Enter: ").strip()
    if not TOKEN_RE.match(token):
        sys.exit("That doesn't look like a bot token (digits, a colon, then ~35 characters). Try again.")
    try:
        path, chat_id = setup(api_caller(token), read_token=lambda: token, lang=lang)
    except TelegramError as err:
        sys.exit(f"Telegram says: {err}")
    say(f"\nSaved to {path}. The deploy script and the laptop board use it from there.")
    say("\nFor the offline alert, add two secrets in Supabase (Project Settings -> Vault -> Add new secret):")
    say("  telegram_bot_token = the token (copy it again from @BotFather's message)")
    say(f"  telegram_chat_id   = {chat_id}")
    say("Then run dashboard/supabase/offline-alert.sql in the SQL Editor.")


if __name__ == "__main__":
    main()
