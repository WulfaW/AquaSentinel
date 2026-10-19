# App (Arduino App Lab)

The application that runs on the UNO Q. App Lab deploys both halves together.

```text
app/
├── app.yaml          App Lab manifest
├── python/main.py    Linux side (runs in App Lab's Python container)
└── sketch/
    ├── sketch.ino    MCU side (STM32U585)
    └── sketch.yaml   Build profile (platform arduino:zephyr, FQBN arduino:zephyr:unoq)
```

## Bridge interface

The MCU exposes these functions; Python calls them with `Bridge.call(name)`:

| Function | Effect |
|---|---|
| `heartbeat` | Feeds the watchdog. Must arrive at least every 10 s, or the MCU enters `FAILSAFE`. |
| `raise_alarm` | `NORMAL` → `ALARM`: valve closes, buzzer on, pump keeps sampling |
| `request_reset` | Back to `NORMAL`, only if heartbeats are fresh. For the dashboard's reset button. |
| `get_state` | Returns `0` NORMAL, `1` ALARM, `2` FAILSAFE |

The MCU boots into `FAILSAFE` and only opens the valve after Linux is alive **and** someone resets it.

## Status

This is a skeleton: watchdog, state machine and Bridge wiring only. It has **not** been compiled or run on a board yet. Vision, temperature, LED matrix and telemetry come next.

## Notes for development

- The Python container already ships OpenCV and numpy. **Don't add `opencv-python` to `requirements.txt`**; it would replace the board's own build.
- Open the camera through `arduino.app_peripherals.camera.Camera`, not `/dev/video0`. On the UNO Q, `/dev/video0` and `/dev/video1` are the hardware video codec, not the camera.
- Bridge messages are limited to 256 bytes. Send state and short values over Bridge; keep frames and bulk data on the Linux side.
- On the MCU, register handlers that touch pins with `Bridge.provide_safe` (runs in `loop()` context), not `Bridge.provide`.
