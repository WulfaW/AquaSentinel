# Architecture

AquaSentinel splits work between the UNO Q's two processors. The design rule: **anything that keeps water safe runs on the MCU, and anything that needs compute or a network runs on Linux.** A crash on the Linux side must never leave the valve in an unsafe state.

## Components

### Linux MPU (Qualcomm QRB2210, Debian)

Runs as the Python half of an Arduino App Lab app.

| Module | Job |
|---|---|
| `capture` | Read frames from the USB camera, or from a recorded video in replay mode. Fixed exposure and focus. |
| `tracker` | Background subtraction → blob detection → per-animal tracks. Pixel → mm calibration from a scale in the frame. |
| `metrics` | Per time window (e.g. 10 s): mean speed (mm/s), fraction of animals active, number detected, vertical position. |
| `detector` | Compares metrics with a rolling clean-water baseline and returns `NORMAL` / `WARNING` / `ALARM`. Starts with z-score + persistence; CUSUM if needed. |
| `link` | Sends a heartbeat and the decided state to the MCU over Bridge; receives temperature and the actuator state. |
| `telemetry` | Pushes metrics and events to Supabase. Buffers locally (SQLite) when offline. |

**Replay mode** matters for a remote team: the whole pipeline must run on a recorded video on any laptop, so vision work doesn't wait for the hardware.

### MCU (STM32U585, Arduino sketch)

| Job | Detail |
|---|---|
| State machine | `NORMAL`, `ALARM`, `FAILSAFE` (see below) |
| Watchdog | Expects a heartbeat from Linux every 2 s; more than 10 s without one → `FAILSAFE` |
| Actuators | Peristaltic pump (MOSFET, PWM), solenoid valve (MOSFET), buzzer |
| Sensors | DS18B20 water temperature, reported to Linux (speed depends strongly on temperature) |
| Local display | Onboard LED matrix shows the state, so status is visible without the dashboard |
| Manual reset | Button to acknowledge an alarm and reopen the valve |

### Dashboard (Next.js + Supabase)

Live charts of speed and activity against the baseline, an event log (alarms, fail-safe trips, valve actions) and device health (last heartbeat, temperature). Read-only for the public demo.

## MCU state machine

```mermaid
stateDiagram-v2
    [*] --> FAILSAFE: power on
    NORMAL --> ALARM: Linux reports ALARM
    NORMAL --> FAILSAFE: no heartbeat for 10 s
    ALARM --> NORMAL: manual reset (button or dashboard)
    FAILSAFE --> NORMAL: heartbeats resume + manual reset
    ALARM --> FAILSAFE: no heartbeat for 10 s
```

| State | Valve | Pump | Buzzer / LED matrix |
|---|---|---|---|
| `NORMAL` | open | running | off / "OK" |
| `ALARM` | **closed** | running (keep sampling) | on / "ALARM" |
| `FAILSAFE` | **closed** | stopped | pulsing / "FAIL" |

The MCU **boots into `FAILSAFE`** and sets its outputs to safe values before starting the Bridge, because `Bridge.begin()` can block while Linux is still booting. Leaving `ALARM` or `FAILSAFE` always needs a human (button or dashboard) and fresh heartbeats. The system never reopens the water supply on its own.

The Bridge runs over an internal UART with a 256-byte message limit, so only heartbeats, states and short values cross it. Frames and bulk data stay on Linux. Function list: [app/README.md](../app/README.md#bridge-interface).

## Key decisions

| Decision | Choice | Why |
|---|---|---|
| Valve type | 12 V **normally-closed** solenoid | Loss of power or a crash closes it: fail-closed is the conservative default for a toxicity guard |
| Pump type | Peristaltic | Water touches only the tubing; gentle and precise flow, so the animals aren't harmed |
| Alarm signal | Population-level metrics, not individual identities | Daphnia cross paths constantly; averaging over many animals is robust to tracking errors |
| Temperature sensor | Included | Swimming speed rises with temperature; without it, a warm afternoon looks like an anomaly |
| Heartbeat timing | 2 s period, 10 s timeout | Fast enough to matter, tolerant of short CPU spikes; tune during tests |
| Boot state | `FAILSAFE` until a human resets | A crash-and-reboot of Linux must not silently reopen the valve |
| Offline behaviour | Device works fully without internet | Detection and valve control never depend on Supabase |

## Data model (first draft)

```text
devices   id, name, location, created_at
readings  id, device_id, ts, speed_mm_s, active_fraction, n_detected, temp_c, state
events    id, device_id, ts, type (ALARM | FAILSAFE | RESET | VALVE_OPEN | VALVE_CLOSE), detail
```

## Open questions

- [ ] Flow rate through the cell (keep animals comfortable vs. respond fast)
- [ ] Number of Daphnia per cell (enough for statistics, few enough to avoid overlap)
- [ ] Neonates (<24 h, as in OECD 202) or adults for monitoring
- [ ] Final camera: UVC webcam with manual focus or a USB microscope camera
- [ ] 2 GB or 4 GB board (not received yet)
