# AquaSentinel

**A living-sensor water toxicity monitor built on the Arduino UNO Q.**

AquaSentinel watches *Daphnia magna* (water fleas) swim through a transparent flow cell. Daphnia react within minutes to many pollutants by changing how fast and how much they swim. A camera and computer vision on the UNO Q's Linux processor measure that behaviour continuously. When it drifts away from the healthy baseline, the board's real-time microcontroller closes the water valve on its own, and a web dashboard raises the alarm.

> Entry in the **Arduino UNO Q Türkiye İnovasyon Proje Yarışması 2026**, category *Sosyal ve Çevresel Etki* (Social & Environmental Impact).

## How it works

```mermaid
flowchart LR
    W[Water sample] -->|peristaltic pump| FC[Flow cell<br/>Daphnia + backlight]
    FC --> CAM[USB camera]
    subgraph UNOQ[Arduino UNO Q]
        direction TB
        MPU["Linux MPU (QRB2210)<br/>OpenCV tracking<br/>anomaly detection"]
        MCU["MCU (STM32U585)<br/>pump · valve · temperature<br/>fail-safe watchdog"]
        MPU <-->|Bridge RPC<br/>heartbeat + commands| MCU
    end
    CAM --> MPU
    MCU --> V[Solenoid valve]
    MPU -->|telemetry| DB[(Supabase)]
    DB --> DASH[Next.js dashboard]
```

1. **Sense.** A peristaltic pump gently moves sample water through a thin flow cell where the Daphnia live, held in by mesh. A bright-field LED backlight makes them crisp silhouettes for the camera.
2. **Measure.** On the Linux side, background subtraction and blob tracking turn each frame into behaviour metrics: mean swimming speed (mm/s), the share of animals that are active, and their distribution in the cell.
3. **Decide.** The metrics are compared with a rolling baseline recorded in clean water. A sustained deviation raises an alarm.
4. **Act.** The STM32 microcontroller closes the valve, signals the alarm locally (buzzer and LED matrix) and keeps doing so even if Linux freezes. It expects a heartbeat from the Linux side; if the heartbeat stops, it switches to a safe state by itself.
5. **Report.** Readings and events are sent to Supabase and shown live on a web dashboard.

## Repository layout

| Path | Contents |
|---|---|
| [`app/`](app/) | Arduino App Lab application: Python on Linux + sketch on the MCU |
| [`vision/`](vision/) | Offline vision development: tracking prototype, video replay, benchmarks |
| [`dashboard/`](dashboard/) | Next.js + Supabase web dashboard |
| [`hardware/`](hardware/) | Bill of materials, wiring, 3D-printed flow cell and enclosure |
| [`docs/`](docs/) | Architecture, roadmap, competition checklist, team guides |

## Status

Early development. The roadmap is in [docs/roadmap.md](docs/roadmap.md).

- [x] Phase 1: tracking algorithm validated on reference videos
- [ ] Phase 2: flow cell, optics and fluidics
- [ ] Phase 3: UNO Q integration (vision on Linux, control and fail-safe on the MCU, dashboard)
- [ ] Phase 4: baseline calibration and pollutant tests
- [ ] Phase 5: documentation, video and publication

## License

Source code is released under the [MIT License](LICENSE).
