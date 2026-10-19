"""AquaSentinel — Linux side of the App Lab app.

Keeps the MCU watchdog fed. The vision pipeline, anomaly detector and
Supabase telemetry plug into loop() as they are built.
"""

import time

from arduino.app_utils import App, Bridge

HEARTBEAT_PERIOD_S = 2.0
STATE_NAMES = {0: "NORMAL", 1: "ALARM", 2: "FAILSAFE"}

last_state = None


def send_heartbeat():
    global last_state
    try:
        Bridge.call("heartbeat", timeout=2)
        state = STATE_NAMES.get(Bridge.call("get_state", timeout=2), "UNKNOWN")
    except (TimeoutError, ValueError) as err:
        print(f"MCU link error: {err}")
        return
    if state != last_state:
        print(f"MCU state: {state}")
        last_state = state


def loop():
    send_heartbeat()
    # TODO: capture frame -> tracker -> metrics -> detector
    # TODO: on ALARM decision: Bridge.call("raise_alarm")
    # TODO: push metrics and events to Supabase
    time.sleep(HEARTBEAT_PERIOD_S)


App.run(user_loop=loop)
