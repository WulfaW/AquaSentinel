# Architecture

> **Status (30 Dec 2026).** The UNO Q app, FAILSAFE buzzer and Telegram group alerts work. D4 is wired and awaits a full-system test. Two cells and two clamps passed a dry fit. The pump is unwired and flow shutoff has not been tested with water. See the [claims](yarisma/iddialar.md) and [physical checks](yarisma/fiziksel-dogrulama.md).

AquaSentinel splits work between the UNO Q's two processors. The design rule: **anything that keeps water safe runs on the MCU, and anything that needs compute or a network runs on Linux.** A crash on the Linux side must never leave the pump running.

## Components

### Linux MPU (Qualcomm QRB2210, Debian)

Runs as the Python half of an Arduino App Lab app.

| Module | Job |
|---|---|
| capture (`main.py`, `streamcam.py`) | Frames from the App Lab camera, or from an HTTP MJPEG / RTSP stream set by `camera_source` (ESP32-CAM OV5640 at `:81/stream`, DroidCam tablet as backup), or from a recorded video in replay mode. A background reader keeps only the newest frame and stamps it with its **arrival time**; reads time out after 5 s; reconnects back off 0.5 → 4 s. Details and untested points: [`camera-stream-tests.md`](camera-stream-tests.md). |
| `detect` | Finds the animals in each frame. `polarity="dark"`/`"light"`: difference from a background frame of the empty cell (still animals are found too). `polarity="color"`: orange-brown animals by red minus blue against the local average, no background frame; **this is the mode running on the board** (threshold 18, 20–600 px at 960×540). The app still loads `data/background.png` at start in every mode, and captures one (cell should be empty) if the file is missing or `capture_background` is true; colour mode just doesn't use it for segmentation. |
| `track` | Greedy nearest-neighbour tracks on timestamps, so speeds stay right when the frame rate varies. Identities may swap when animals cross, so the alarm metrics are population-level rather than per-animal. Pixel → mm with `mm_per_px` (today an estimate, calibration #53). |
| `metrics` | Per 10 s window: speed = median of per-animal mean speeds; active fraction = share of tracked animals above the activity threshold; animals visible = median count per frame; animals tracked = count of tracks long enough to measure; vertical position = mean over all detections. |
| `anomaly` | Robust z-scores (median, MAD) against a rolling clean-water baseline, accumulated by a two-sided CUSUM (k 1, warning 4, alarm 7) → `LEARNING` / `NORMAL` / `WARNING` / `ALARM` / `NO_DATA`. `ALARM` latches until reset. Learning: 30 windows by default, **180 windows (30 min) in the board's `config.json`**. Q10 temperature compensation exists but stays off until Q10 is measured. |
| monitoring guard (`main.py`, `streamhealth.py`) | No new frame for 10 s, a frozen (repeated) frame, or too few animals for 30 s → monitoring lost → the heartbeat stops on purpose, so the MCU commands the pump to stop. A window with < 5 FPS or a gap > 1 s is not judged (`STREAM_UNUSABLE`); 30 s of that also counts as monitoring lost (provisional thresholds, to be set from the chosen camera). A window is judged only if it ends at least `window_s + pump_settle_s` after the pump last stopped (10 + 8 = 18 s with the current settings), so the whole window lies in still water. |
| link (`main.py`) | Heartbeat every 2 s, `raise_alarm` (sent again if the MCU restarted and reports `FAILSAFE` while the detector is in alarm), pump pulse settings; reads MCU state, pump quiet time and temperature over Bridge. **No reset call exists.** |
| `telemetry` | Pushes readings, events and snapshots to Supabase; buffers in SQLite when offline and polls dashboard commands (reset requests). |
| `notify` | Telegram messages (set up pending, #59). |

**Replay mode** matters for a remote team: the whole pipeline must run on a recorded video on any laptop, so vision work doesn't wait for the hardware.

### MCU (STM32U585, Arduino sketch)

| Job | Detail |
|---|---|
| State machine | `NORMAL`, `ALARM`, `FAILSAFE` (see below) |
| Heartbeat timeout (software, not a hardware watchdog) | Expects a heartbeat from Linux every 2 s; 6 s without one → `FAILSAFE` |
| Actuators | Peristaltic pump (one LR7843 on D6, timed on/off pulses, **no PWM**), buzzer (BC337 on D7). D5 reserved for a valve, unconnected |
| Sensors | ESP32-CAM over Wi-Fi. No DS18B20, so water temperature is unavailable |
| Local display | Onboard LED matrix: `OK` steady, warning triangle blinking fast on `ALARM`, `FAIL` blinking slowly on `FAILSAFE` ([pictures](../app/README.md#led-matrix)) |
| Manual reset | Button on the device: the only way out of `ALARM` / `FAILSAFE`, and only while heartbeats are fresh |

### Dashboard (Next.js + Supabase)

Live charts of speed and activity against the baseline, an event log (alarms, fail-safe trips, pump commands) and device health (last heartbeat, temperature if available). Publicly readable; writes only through database functions. Signed-in team members (`team_members`) can **request** a reset: the board logs `REMOTE_RESET`, answers `REMOTE_RESET_ACK` and keeps the pump disabled; requests expire after 10 minutes. A database job warns when the device goes silent for 5 minutes (`dashboard/supabase/offline-alert.sql`).

## Power

In the design, one 12 V supply powers the board and the pump; the backlight and (today) the camera have their own power. The connection table in [`hardware/wiring/README.md`](../hardware/wiring/README.md) is the reference; the KiCad drawing is behind it.

```mermaid
flowchart LR
    PSU["12 V ≥ 2 A adapter"] --> FUSE[3 A fuse]
    FUSE -->|VIN 7–24 V, always on| BOARD[UNO Q]
    FUSE --> SW[Main switch: actuator branch only] --> CAP[1000 µF]
    SW --> M1["LR7843 + 1N4007 + 100 nF"] --> PUMP[Peristaltic pump, D6]
    CAM[ESP32-CAM OV5640, own 5 V supply] -->|Wi-Fi MJPEG| BOARD
    USBPSU[USB charger] --> PAD[LED tracing pad]
```

The main switch cuts only the pump, so the Linux side is never powered off abruptly; it is also the manual stop for a hung MCU (see below).

- **Board:** 12 V into VIN. The datasheet says VIN goes through a 7–24 V buck converter, and its 5 V output is diode-OR'd with USB-C VBUS onto the 5 V system rail. So a PC USB cable can stay plugged in during development.
- **Camera:** ESP32-CAM OV5640, separate 5 V 2 A supply. The previous DroidCam tablet is the fallback.
- **Pump:** low-side switched by one LR7843 MOSFET module (optocoupler input) from 3.3 V GPIO, with a 1N4007 flyback diode (the pump is switched on/off, not PWM). The 12 V ground and board GND are common.
- **Backlight:** an LED tracing pad on its own USB charger. Always use the same brightness setting (e.g. maximum), because the vision pipeline assumes constant illumination.
- **Budget:** the 12 V adapter (≥ 2 A, 5.5×2.1 mm centre positive) is still missing. Measure startup current and voltage dip with the pump connected.

## MCU state machine

```mermaid
stateDiagram-v2
    [*] --> FAILSAFE: power on
    NORMAL --> ALARM: Linux reports ALARM (latched)
    NORMAL --> FAILSAFE: no heartbeat for 6 s
    ALARM --> NORMAL: button on the device (fresh heartbeat), clears the latch
    FAILSAFE --> NORMAL: heartbeats resume + button on the device
    ALARM --> FAILSAFE: no heartbeat for 6 s (latch kept)
    FAILSAFE --> ALARM: heartbeats resume while the alarm is latched
```

| State | Reserved D5 valve output | Pump command | Buzzer / LED matrix |
|---|---|---|---|
| `NORMAL` | enabled | running | off / "OK" |
| `ALARM` | **off** | **stopped** | on / "ALARM" |
| `FAILSAFE` | **off** | stopped | pulsing / "FAIL" |

**Plumbing.** The pump is the only means of stopping the sample. Whether the rollers block flow when stopped is untested.

The MCU **boots into `FAILSAFE`** and sets its outputs to safe values before starting the Bridge, because `Bridge.begin()` can block while Linux is still booting. Leaving `ALARM` or `FAILSAFE` always needs a human at the device (the reset button) and fresh heartbeats. There is **no reset function on the Bridge** (`request_reset` was removed on 1 Dec, #69): a dashboard request is only recorded and acknowledged on Linux and never reaches the MCU. The alarm latch survives a fail-safe, so an alarm that happened during a Linux freeze shows again as `ALARM` when Linux is back instead of being cleared unseen by one press; an MCU restart loses the latch, and `main.py` sends the alarm again. Scenario audit and the board test plan: [`mcu-fault-injection-plan.md`](mcu-fault-injection-plan.md). The system never restarts the pump on its own.

The Bridge runs over an internal UART with a 256-byte message limit, so only heartbeats, states and short values cross it. Frames and bulk data stay on Linux. Function list: [app/README.md](../app/README.md#bridge-interface).

### MCU lock-up: no hardware watchdog (researched 30 Nov, re-checked 1 Dec)

The heartbeat from Linux catches a dead or frozen **Linux side**. It cannot catch the **MCU itself** hanging. A hardware watchdog would, but the official sources say nothing about one on the UNO Q sketch side: the board variant (`ArduinoCore-zephyr/variants/arduino_uno_q_stm32u585xx`) has no watchdog option in its `.conf` or `.overlay`, `libraries/` has no Watchdog/IWDG library, and the core runs sketches as a loaded module (LLEXT) where a Zephyr function is callable only if it is exported in the loader's `llext_exports.c`. Using `wdt_*` therefore means rebuilding the loader firmware, which is not a sketch-only change and not something to attempt without the board in hand. **Not done on purpose.** What covers a hung MCU instead: the loop is small and never blocks (button, DS18B20 and LED matrix are all non-blocking), outputs are rewritten every loop, and the **main switch on the actuator branch** (and the fuse) cut the pump by hand. To revisit with the board: read `loader/llext_exports.c` and `doc/` in the core, and test whether a deliberate infinite loop in a test sketch resets the board (test T10 in the fault-injection plan). Re-check on 1 Dec: Zephyr lists STM32 watchdog drivers for the board, but only for a bare Zephyr image, which replaces the Arduino loader and removes the Bridge, so it is not usable here.

## Key decisions

| Decision | Choice | Why |
|---|---|---|
| Pump type | Peristaltic | Water touches only the tubing; gentle and precise flow, so the animals aren't harmed |
| Alarm signal | Population-level metrics, not individual identities | Daphnia cross paths constantly; averaging over many animals is robust to tracking errors |
| Temperature sensor | Omitted | No water temperature logging or Q10 correction in this build |
| Heartbeat timing | 2 s period, 6 s timeout | Three missed heartbeats; fast enough to matter, tolerant of short CPU spikes; tune during tests |
| Boot state | `FAILSAFE` until a human resets | A crash-and-reboot of Linux must not silently restart the pump |
| Power | One 12 V supply for VIN and pump | The Wi-Fi camera has its own 5 V supply |
| Offline behaviour | Device works fully without internet | Detection and pump control never depend on Supabase |

## Data model

Supabase Postgres; full definition in [dashboard/supabase/schema.sql](../dashboard/supabase/schema.sql).

```text
devices   id, name, location, key_hash, created_at, last_seen
readings  id, device_id, ts, window_s, fps, n_detected, n_tracks, speed, unit, active_fraction,
          mean_y, temp_c, state, score, reason, mcu_state
events    id, device_id, ts, type, detail
```

The board writes only through `ingest()`, which checks a per-device secret; everything is publicly readable except the key hash.

## Open questions

- [ ] Flow rate through the cell (keep animals comfortable vs. respond fast): pump pulses, measured in [guide 06](ekip/06-temel-olcumler.md)
- [ ] Number of Daphnia per cell (enough for statistics, few enough to avoid overlap): guide 06 starts with 8–10
- [ ] Neonates (<24 h, as in OECD 202) or adults for monitoring: guide 06 uses similar-sized juveniles/adults in the cell; the OECD 202 comparison in guide 07 uses neonates in beakers
- [ ] Mount and calibrate the ESP32-CAM OV5640 and run a long stream test (#51)
- [ ] Check flow through the stopped pump with water (#50)
