# App (Arduino App Lab)

The build uses the pump output (D6). D5 is reserved for a valve and is unconnected. The pump is still unwired. Flow after shutdown awaits a water test.

The application that runs on the UNO Q. App Lab deploys both halves together.

```text
app/
├── app.yaml          App Lab manifest
├── python/
│   ├── main.py       Linux side (runs in App Lab's Python container)
│   └── aquasentinel/ Vision core: detection, tracking, metrics, anomaly detector (also used by vision/ tools)
└── sketch/
    ├── sketch.ino    MCU side (STM32U585)
    └── sketch.yaml   Build profile (platform arduino:zephyr, FQBN arduino:zephyr:unoq)
```

## Installing on the board

From a laptop, over Tailscale or the local network, one command:

```bash
python scripts/deploy_board.py
```

It stops the app, replaces its code in `~/ArduinoApps/aquasentinel`, writes `data/config.json` and starts the app again.

- **Settings on the board are kept.** Calibration, thresholds and `q10` stay as they are. Only the connection settings are filled in from the laptop:
  - Supabase URL and key from `dashboard/.env.local`
  - the device secret from `~/.aquasentinel/lab-1-device-key.txt`
  - Telegram from `~/.aquasentinel/telegram.json`, if it exists
- **Secrets go to the board as input to an SSH command.** They never appear in a command line or on screen, and the file on the board is readable only by its user.
- **`data/` on the board is never deleted.** That's where `metrics.csv`, the background image and the upload buffer live.

| Option | |
|---|---|
| `--dry-run` | Show every step and the settings (secrets masked) without changing anything |
| `--test-app` | Install the component test app (`hardware/wiring/test-app`, issue #11) instead |
| `--camera-url URL` | Write `camera_source` to the board's settings, e.g. a phone's IP-camera stream (`usb` = back to the USB camera). No password in the URL: it is stored in `config.json` and shown by `--dry-run` |
| `--logs` | Follow the running app's log |
| `--host`, `--user` | Board address (default `aquasentinel`, user `arduino`) |

The `arduino-app-cli` commands it uses follow Arduino's documentation, but haven't been tried on a real board yet.

## Bridge interface

The MCU exposes these functions; Python calls them with `Bridge.call(name)`:

| Function | Effect |
|---|---|
| `heartbeat` | Feeds the watchdog. Must arrive at least every 6 s (Linux sends one every 2 s), or the MCU enters `FAILSAFE`. |
| `raise_alarm` | → `ALARM`: reserved D5 output low, buzzer on, **pump stop command**. The alarm is **latched through a fail-safe**: if Linux goes quiet the board shows `FAILSAFE`, and `ALARM` again once heartbeats return. An MCU restart clears it, so `main.py` repeats `raise_alarm` while the MCU reports `FAILSAFE` and its detector still holds the alarm. |
| `set_pump(on_ms, period_ms)` | Pump pulses: on for `on_ms` out of every `period_ms`; `0, 0` = continuous (default). Settings that never run the pump, or run it less than once per 10 min, are refused. Sent with every heartbeat when `pump_on_s` is set. |
| `get_state` | Returns `0` NORMAL, `1` ALARM, `2` FAILSAFE |
| `get_pump_quiet_ms` | Milliseconds since the last pump pulse ended; `0` while pumping or when the pump runs continuously; `600000` when the pump is off for good (ALARM, FAILSAFE). `main.py` skips windows that end too soon after a pulse. |
| `get_temperature` | No DS18B20 fitted. Firmware returns the latest valid temperature in °C, or NaN when there's no valid reading. The MCU measures every 5 s without blocking `loop()`. |

The MCU boots into `FAILSAFE` and only enables the pump after Linux is alive **and** someone presses the reset button on the device. There is **no reset RPC**: `request_reset` was removed (Dec 2026), so no code on Linux and nothing on the network can restart the pump. The button also clears the alarm latch. Fault-injection plan for the board: [`docs/mcu-fault-injection-plan.md`](../docs/mcu-fault-injection-plan.md).

## Front-lit setup (phone camera, no backlight)

The detector assumes dark animals on a bright backlight. With a light from the side or front the animals are **lighter** than the water, so set `"polarity": "light"`. `"roi": [x0, y0, x1, y1]` (fractions of the frame) leaves out tank rims and glare, `min_area_px` / `max_area_px` set the animal size at the processing width (`resolution[0]`, stream frames are shrunk to it). Values for the first culture on a phone video (animals 5 to 8 mm long show as 10 to 25 px at 1280 px): the processing width decides how many of the small ones are found, relative to the full-resolution set 640 px finds 48 %, 800 px 70 %, 960 px 87 %. On the board 960 px runs at 8 to 14 FPS and finds about 70 animals per frame:

```json
"resolution": [960, 540], "polarity": "light", "threshold": 12, "min_area_px": 11, "max_area_px": 1350, "roi": [0, 0.36, 1, 1]
```

With a provisional `mm_per_px` the default 1 mm/s makes every animal "active" (the metric saturates at 100 %): set `active_threshold` to about two thirds of the median speed from `metrics.csv`. Top light on a phone video: `threshold` 10 works, and DroidCam's auto exposure moves the picture's brightness a lot, so lock exposure in the phone app.

Re-tune with `vision/replay.py video.avi --width 960 --light --roi 0,0.36,1,1 --threshold 12 --min-area 11 --max-area 1350`. The phone app must serve one client only (DroidCam answers "Busy" otherwise): close browser tabs that show the stream.

## Temperature compensation

Daphnia swim faster in warmer water. A room warming up by a few degrees can look like the hyperactivity some toxicants cause, and costs alarm margin. With `"q10"` set in `config.json`, the detector rescales every window's speed to `ref_temp_c` (default 20 °C) before comparing it with the baseline:

    speed at 20 °C = measured speed × Q10 ^ ((20 − water temperature) / 10)

- **Off by default** (`"q10": null`). Turn it on with the Q10 that `vision/baseline_report.py` measures from the lab's clean-water run. The report also shows how much compensation lowers false alarms and speeds up detection on that data.
- Only swimming speed is compensated, not the active fraction.
- If the temperature sensor drops out, the last good temperature is kept. Before any temperature is seen, raw speed is used.
- The dashboard's normal-range band is converted back to the measured temperature, so it still lines up with the measured speed.

## Telegram alerts

The board can message the team's Telegram chat directly. That works even when nobody has the dashboard open:

| When | Message |
|---|---|
| App starts | "AquaSentinel başladı" (confirms the bot is set up) |
| Detector `WARNING` | Reason, e.g. "yüzme hızı düştü". At most one every 10 minutes. |
| Detector `ALARM` | Reason, **with the annotated camera image**; the pump has been commanded to stop |
| Pump controller drops to fail-safe while running | Linux went quiet or the board restarted. The normal fail-safe at power-on is not reported. |
| Alarm reset by a person | Back to normal |
| Temperature sensor lost | Once |
| Monitoring lost: no camera image (or a frozen one) for 10 s, or too few animals visible for 30 s | Why, with the last camera image; the pump is commanded to stop (see below). Once more when monitoring is back. |
| Device stops sending data for 5 minutes, and when it's back | Sent **by Supabase, not the board**, because a board without power or internet can't report that itself. Turkish and English in one message. Setup: [dashboard/README.md](../dashboard/README.md#5-offline-alert-after-the-telegram-bot). |

Messages are in Turkish (`"notify_lang": "en"` for English). Sending never blocks monitoring: a failed message is retried 3 times over about a minute, then dropped (the dashboard keeps the full log).

**Setup (about 3 minutes):**
1. In Telegram, message **@BotFather** → `/newbot` → pick a name. It replies with a **bot token**. Have a group with the team ready.
2. On the laptop:

   ```bash
   python scripts/telegram_setup.py
   ```

   - Paste the token when asked. It stays hidden on screen.
   - It checks the token, waits while you add the bot to the group, sends a test message there and saves the settings to `~/.aquasentinel/telegram.json`.
   - Add `--en` for English messages.
3. `python scripts/deploy_board.py` puts the settings on the board. `vision/laptop_board.py` uses them too, so you can test the alerts before the board arrives.

By hand instead: open `https://api.telegram.org/bot<TOKEN>/getUpdates` in a browser after adding the bot. The group's `"chat":{"id":-100…}` is the chat id. Then set `"telegram_bot_token"` and `"telegram_chat_id"` in `data/config.json` on the board.

The token lets anyone post as the bot, so keep it out of the repo and out of chat; it belongs only in `config.json` on the board and in Supabase's Vault (for the offline alert).

## LED matrix

The MCU shows its own state on the board's 13 × 8 LED matrix, so the status is visible even without the dashboard or a network:

![LED matrix states](../docs/images/led-matrix-states.png)

`FAIL` also shows from power-on until Linux is up and someone resets the alarm. The pictures are plain text (`ART_OK`, `ART_ALARM`, `ART_FAIL`) at the top of `sketch.ino`. After editing them, run `python scripts/matrix_preview.py` to check the size and redraw this image. Which way up the matrix is on the physical board hasn't been checked yet; if a picture appears mirrored, flip the strings.

Only fixed pictures are used. The library's scrolling text blocks `loop()` while it scrolls, which would stall the watchdog and the Bridge.

## Reset from the dashboard

A signed-in team member can press **Reset alarm** on the dashboard ([setup](../dashboard/README.md#team-login-alarm-reset)). The board asks Supabase for such commands every 5 s with its device secret (`fetch_commands()`), logs a `REMOTE_RESET` event with the requester's e-mail and a `REMOTE_RESET_ACK` event, and **does not restart the pump**: nothing on the network can tell whether the water is safe again, so the alarm clears only when someone presses the reset button on the device (then the MCU goes `NORMAL` and the board clears the detector evidence). A dashboard request is therefore a recorded, acknowledged request, not a remote switch. A reset nobody picked up expires after 10 minutes, so an old click can't restart the pump later.

## What main.py does

Every frame: camera → detection and tracking. Every window (10 s): behaviour metrics → anomaly detector → on `ALARM`, `raise_alarm` to the MCU, once. Every 2 s: heartbeat, MCU state and water temperature. When a human resets the MCU with the button on the device, the detector's evidence is cleared too. A dashboard reset request is only recorded and acknowledged. If configured, every window and every state change also goes to the dashboard.

**Stop the pump when the animals can’t be watched.** A camera that delivers no new image for `blind_timeout_s` (default 10 s; a frozen stream that keeps repeating its last frame counts too), or too few visible animals for `no_animals_timeout_s` (default 30 s), means nobody is watching the water:
- `main.py` logs `MONITOR_LOST` with the reason and alerts the team.
- It **stops sending heartbeats**, so the MCU's watchdog disables the pump output within 6 s. No firmware change is involved: it is the same path as a crashed Linux side.
- Without this, the board would keep the pump enabled while blind, because no window completes and no alarm can fire.
- When images and animals are back, it logs `MONITOR_OK` and resumes heartbeats. **The pump stays disabled until a person presses the button on the device**, as after any fail-safe (`ALARM` again if an alarm was latched).
- A camera error never stops the app: it counts as "no image".

**Pulsed pump.** With `pump_on_s` set, the pump stirs the water, and animals carried along are not swimming. Before each window is judged, `main.py` asks the MCU `get_pump_quiet_ms`; a window that ends less than `window_s + pump_settle_s` (default 8 s) after a pulse is skipped, not logged and not sent to the detector. The app refuses a pump setting that leaves no clean window between pulses. An MCU without `get_pump_quiet_ms` (older sketch) is judged as before.

Files in the app's `data/` folder on the board (git-ignored):

| File | |
|---|---|
| `config.json` | Settings, created with defaults on first start: `resolution`, `fps`, `camera_source` (`null` = the USB camera; a stream URL such as a phone's `http://192.168.x.x:8080/video` is passed to App Lab's `Camera`; the environment variable `AQUASENTINEL_CAMERA` overrides it), `mm_per_px`, `window_s`, `learn_windows`, `threshold`, `capture_background`, `background_frames`, `h_warning` and `h_alarm` (detector thresholds, default 4 and 7; set them from `vision/baseline_report.py`), `pump_on_s` and `pump_period_s` (pump pulses, e.g. 3 s every 60 s; `null` = continuous), `q10` and `ref_temp_c` (temperature compensation, see below), `blind_timeout_s`, `no_animals_timeout_s` and `pump_settle_s` (fail closed when the animals can't be watched, and the pump's settling time, see above), and the dashboard upload settings `supabase_url`, `supabase_key`, `device_name`, `device_key` ([setup](../dashboard/README.md#one-time-setup)). **Holds the device secret: never commit it.** |
| `config.json` → `esp32cam` | For `http://<IP>:81/stream`, each connection checks the camera and applies only changes. Older files inherit `{"xclk": 10, "framesize": 10, "hmirror": 1}` (10 MHz for cooler operation, VGA 640×480 on core 4.0.0, mirror correction). A custom object sets only the listed keys. `null` disables setup. |
| `outbox.db` | Readings and events waiting to be uploaded (only grows while the dashboard is unreachable) |
| `snapshot.jpg` | Latest annotated camera image (every `snapshot_period_s`, default 30 s; `0` turns it off). Also sent to the dashboard. Handy for checking the camera over SSH. |
| `background.png` | Empty-cell reference image. Captured from the camera on first start, or whenever `capture_background` is `true`. **The cell must be empty then.** |
| `metrics.csv` | One row per window: metrics, detector verdict, measured FPS, MCU state. Copy it off the board to analyse baseline runs. |

## Status

- **Sketch:** watchdog, state machine, Bridge wiring, LED matrix status and DS18B20 temperature. **Compiles and links** for `arduino:zephyr:unoq` (board package 1.0.0, Arduino_RouterBridge 0.4.4, OneWire 2.3.8): 99 KB flash (12%), 40 KB RAM (15%), no warnings from our code. Check with `scripts/compile-sketches.sh`. The main app runs on the UNO Q. The buzzer has been heard in FAILSAFE. Full reset and pump tests are pending.
- **Safety rules:** the state machine, watchdog and reset button logic live in [`sketch/safety.h`](sketch/safety.h), plain C++ without Arduino headers.
  - [`tests/test_safety.cpp`](tests/test_safety.cpp) runs them on a laptop: 32 tests, 2641 checks, one per rule (boots closed, 6 s watchdog, no pump against a closed valve, alarm latched (also through a fail-safe), no reset RPC, reset only with Linux alive, no reopening by itself, `millis()` wrap after 49 days, button debounce).
  - Each test was checked by deliberately breaking the rule it guards.
  - Run them with `scripts/test-firmware.sh` (any C++ compiler). CI runs them on every PR.
- **`main.py`:** full pipeline. Tested on a laptop by `vision/tests/test_app_main.py`, which runs it with stand-ins for the camera, Bridge and MCU against a synthetic pollutant. **Not yet run on a board**, and the `Camera` API (constructor arguments, `capture()` return type) is taken from Arduino's examples, not verified.
- **Dashboard upload:** `aquasentinel/telemetry.py` sends readings and events to Supabase from a background thread, buffering in SQLite when offline, and polls for dashboard commands. Tested against a local stand-in server (`vision/tests/test_telemetry.py`) and inside the `main.py` tests, including a reset from the dashboard during an alarm.
- **Temperature (optional, no probe fitted):** read on the MCU, fetched with the heartbeat, logged in `metrics.csv` (`temp_c`) and uploaded. A missing or lost sensor is logged once and sent as an event; detection carries on without it.
- Still to come: threshold calibration and a measured Q10 from real baseline data.

## Notes for development

- The Python container already ships OpenCV and numpy. **Don't add `opencv-python` to `requirements.txt`**; it would replace the board's own build.
- Open the camera through `arduino.app_peripherals.camera.Camera`, not `/dev/video0`. On the UNO Q, `/dev/video0` and `/dev/video1` are the hardware video codec, not the camera.
- Bridge messages are limited to 256 bytes. Send state and short values over Bridge; keep frames and bulk data on the Linux side.
- On the MCU, register handlers that touch pins with `Bridge.provide_safe` (runs in `loop()` context), not `Bridge.provide`.
