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
| `anomaly` | Compares metrics with a rolling clean-water baseline (robust z-scores) and accumulates persistent deviations with a two-sided CUSUM → `LEARNING` / `NORMAL` / `WARNING` / `ALARM` / `NO_DATA`. `ALARM` latches until reset. |
| `link` | Sends a heartbeat and the decided state to the MCU over Bridge; receives temperature and the actuator state. |
| `telemetry` | Pushes metrics and events to Supabase. Buffers locally (SQLite) when offline. |

**Replay mode** matters for a remote team: the whole pipeline must run on a recorded video on any laptop, so vision work doesn't wait for the hardware.

### MCU (STM32U585, Arduino sketch)

| Job | Detail |
|---|---|
| State machine | `NORMAL`, `ALARM`, `FAILSAFE` (see below) |
| Watchdog | Expects a heartbeat from Linux every 2 s; more than 6 s without one → `FAILSAFE` |
| Actuators | Peristaltic pump (MOSFET, PWM), solenoid valve (MOSFET), buzzer |
| Sensors | DS18B20 water temperature, reported to Linux (speed depends strongly on temperature) |
| Local display | Onboard LED matrix: `OK` steady, warning triangle blinking fast on `ALARM`, `FAIL` blinking slowly on `FAILSAFE` ([pictures](../app/README.md#led-matrix)) |
| Manual reset | Button to acknowledge an alarm and reopen the valve |

### Dashboard (Next.js + Supabase)

Live charts of speed and activity against the baseline, an event log (alarms, fail-safe trips, valve actions) and device health (last heartbeat, temperature). Read-only for the public demo.

## Power

One 12 V supply powers everything except the backlight.

```mermaid
flowchart LR
    PSU["12 V 3 A adapter"] --> JACK[DC jack]
    JACK -->|VIN 7–24 V| BOARD[UNO Q]
    JACK --> M1[D4184 + 1N5819] --> PUMP[Peristaltic pump]
    JACK --> M2[D4184 + 1N5819] --> VALVE[NC solenoid valve]
    BOARD -->|USB-C via OTG adapter, 5 V from board| CAM[USB camera]
    USBPSU[USB charger] --> PAD[LED tracing pad]
```

- **Board:** 12 V into VIN. The datasheet says VIN goes through a 7–24 V buck converter, and its 5 V output is diode-OR'd with USB-C VBUS onto the 5 V system rail. So a PC USB cable can stay plugged in during development.
- **Camera:** connects to the board's only USB-C port through a plain OTG adapter. No hub is needed if the port supplies 5 V in host mode. The datasheet says a protected MOSFET "can source USB VBUS from 5V_SYS when the board operates as a USB host/OTG". It doesn't explicitly confirm this when the board runs from VIN, so the team tests it on day one ([board setup guide, step 5](ekip/01-kart-kurulumu.md#5--güç-ve-kamera-testi)).
- **Fallback:** an externally powered USB-C hub with PD input, plus the Raspberry Pi 27 W adapter ([BOM](../hardware/bom.md#fallback-only-if-vin-power--otg-camera-fails-the-board-test)).
- **Pump and valve:** low-side switched by D4184 MOSFET modules from 3.3 V GPIO, each with a 1N4007 flyback diode (the pump is switched on/off, not PWM). The 12 V ground and board GND are common.
- **Backlight:** an LED tracing pad on its own USB charger. Always use the same brightness setting (e.g. maximum), because the vision pipeline assumes constant illumination.
- **Budget:** pump ≈ 0.42 A + valve < 0.5 A + board ≈ 1 A worst case at 12 V, about 2 A peak. A 3 A supply leaves margin.

## MCU state machine

```mermaid
stateDiagram-v2
    [*] --> FAILSAFE: power on
    NORMAL --> ALARM: Linux reports ALARM
    NORMAL --> FAILSAFE: no heartbeat for 6 s
    ALARM --> NORMAL: manual reset (the button on the device)
    FAILSAFE --> NORMAL: heartbeats resume + the button on the device
    ALARM --> FAILSAFE: no heartbeat for 6 s
```

| State | Valve | Pump | Buzzer / LED matrix |
|---|---|---|---|
| `NORMAL` | open | running | off / "OK" |
| `ALARM` | **closed** | **stopped** | on / "ALARM" |
| `FAILSAFE` | **closed** | stopped | pulsing / "FAIL" |

**Plumbing.** The valve goes on the inlet side, between the sample container and the pump. A peristaltic pump is positive-displacement: run against a closed valve it builds pressure (hoses come off, glass unsticks, animals are hurt), so ALARM and FAILSAFE stop the pump together with the valve. In ALARM the animals stay in the cell and are still watched, but no new water arrives.

The MCU **boots into `FAILSAFE`** and sets its outputs to safe values before starting the Bridge, because `Bridge.begin()` can block while Linux is still booting. Leaving `ALARM` or `FAILSAFE` always needs a human at the device (the reset button) and fresh heartbeats; a dashboard request is only recorded and acknowledged, it never opens the valve. The system never reopens the water supply on its own.

The Bridge runs over an internal UART with a 256-byte message limit, so only heartbeats, states and short values cross it. Frames and bulk data stay on Linux. Function list: [app/README.md](../app/README.md#bridge-interface).

### MCU lock-up: no hardware watchdog (researched 30 Nov)

The heartbeat from Linux catches a dead or frozen **Linux side**. It cannot catch the **MCU itself** hanging. A hardware watchdog would, but the official sources say nothing about one on the UNO Q sketch side: the board variant (`ArduinoCore-zephyr/variants/arduino_uno_q_stm32u585xx`) has no watchdog option in its `.conf` or `.overlay`, `libraries/` has no Watchdog/IWDG library, and the core runs sketches as a loaded module (LLEXT) where a Zephyr function is callable only if it is exported in the loader's `llext_exports.c`. Using `wdt_*` therefore means rebuilding the loader firmware, which is not a sketch-only change and not something to attempt without the board in hand. **Not done on purpose.** What covers a hung MCU instead: the loop is small and never blocks (button, DS18B20 and LED matrix are all non-blocking), outputs are rewritten every loop, and the **main switch on the actuator branch** (and the fuse) cut the pump and valve by hand. To revisit with the board: read `loader/llext_exports.c` and `doc/` in the core, and test whether a deliberate infinite loop in a test sketch resets the board.

## Key decisions

| Decision | Choice | Why |
|---|---|---|
| Valve type | 12 V **normally-closed** solenoid | Loss of power or a crash closes it: fail-closed is the conservative default for a toxicity guard |
| Pump type | Peristaltic | Water touches only the tubing; gentle and precise flow, so the animals aren't harmed |
| Alarm signal | Population-level metrics, not individual identities | Daphnia cross paths constantly; averaging over many animals is robust to tracking errors |
| Temperature sensor | Included | Swimming speed rises with temperature; without it, a warm afternoon looks like an anomaly |
| Heartbeat timing | 2 s period, 6 s timeout | Three missed heartbeats; fast enough to matter, tolerant of short CPU spikes; tune during tests |
| Boot state | `FAILSAFE` until a human resets | A crash-and-reboot of Linux must not silently reopen the valve |
| Power | One 12 V supply via VIN, camera on an OTG adapter | Robotistan sells no PD hub; fewer parts and one plug. A PD hub is the fallback if the OTG test fails. |
| Valve actuation | Direct-acting (0 bar) solenoid | Pilot-operated valves need line pressure and stay shut on gravity flow |
| Offline behaviour | Device works fully without internet | Detection and valve control never depend on Supabase |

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
- [ ] Final camera: lab equipment or a UVC USB microscope camera
- [ ] Does the USB-C port power the camera in host mode when the board runs from VIN? (test on arrival)
- [ ] 2 GB or 4 GB board (not received yet)
