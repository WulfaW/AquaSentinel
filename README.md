# AquaSentinel

**A living-sensor water toxicity monitor built on the Arduino UNO Q.**

AquaSentinel is designed to watch *Daphnia magna* (water fleas) swim through a transparent flow cell. Daphnia react within minutes to many pollutants by changing how fast and how much they swim. A camera and computer vision on the UNO Q's Linux processor measure that behaviour continuously. When it drifts away from the healthy baseline, the board's real-time microcontroller commands the pump to stop, and a web dashboard raises the alarm.

> Entry in the **Arduino UNO Q Türkiye İnovasyon Proje Yarışması 2026**, category *Sosyal ve Çevresel Etki* (Social & Environmental Impact).

## How it works

![How AquaSentinel works](docs/images/how-it-works-en.png)

*Türkçe: [docs/images/how-it-works-tr.png](docs/images/how-it-works-tr.png)*

1. **Sense.** A peristaltic pump gently moves sample water through a thin flow cell where the Daphnia live, held in by mesh. A bright-field LED backlight makes them crisp silhouettes for the camera.
2. **Measure.** On the Linux side, colour/silhouette detection and tracking turn each frame into behaviour metrics: mean swimming speed (mm/s), the share of animals that are active, and their distribution in the cell.
3. **Decide.** The metrics are compared with a rolling baseline recorded in clean water. A sustained deviation raises an alarm.
4. **Act.** The STM32 microcontroller commands the pump to stop (D5 reserved for a valve), signals the alarm locally (buzzer and LED matrix) and keeps doing so even if Linux freezes. It expects a heartbeat from the Linux side; if the heartbeat stops, it switches to a safe state by itself.
5. **Report.** Readings and events are sent to Supabase and shown live on a web dashboard.

## Repository layout

| Path | Contents |
|---|---|
| [`app/`](app/) | Arduino App Lab application: Python on Linux + sketch on the MCU |
| [`vision/`](vision/) | Offline vision development: tracking prototype, video replay, benchmarks |
| [`dashboard/`](dashboard/) | Next.js + Supabase web dashboard |
| [`hardware/`](hardware/) | Bill of materials, wiring, 3D-printed flow cell and enclosure |
| [`docs/`](docs/) | Architecture, roadmap, competition checklist, team guides, competition prep ([`docs/yarisma/`](docs/yarisma/)) |

## Status

The app runs on the board. **Hardware is partly assembled** (30 Dec 2026). Pump shutoff has yet to be tested with water. Exactly what is verified, and at which level (software tests, simulation, on the board, physical), is listed in [docs/yarisma/iddialar.md](docs/yarisma/iddialar.md). Team publication target **17 Jan 2027** (official notice pending verification): [docs/yarisma/takvim.md](docs/yarisma/takvim.md).

- [x] Phase 1: tracking algorithm validated on synthetic and reference videos
- [ ] Phase 2: Kerem printed two v2 cells and two clamps. Dry fit passed. Glass, silicone, leak checks and the camera stand are pending.
- [ ] Phase 3: The ESP32-CAM OV5640 streams over Wi-Fi. The D7 buzzer beeps in FAILSAFE and Telegram alerts reach the group. The D4 button awaits a full-system test. The pump needs wiring and a 12 V supply.
- [ ] Phase 4: Find new *Daphnia magna* after losing the culture. No clean-water baseline or pollutant results with this setup.
- [ ] Phase 5: documentation, video and publication (drafts and competition files in [docs/yarisma/](docs/yarisma/))

## License

Source code is released under the [MIT License](LICENSE).
