# Roadmap

> **Superseded for December:** this October plan assumed parts in November. The current schedule (1 Dec 2026, nothing ordered yet) is [`yarisma/takvim.md`](yarisma/takvim.md).

Deadline moved from 30 Dec 2026 to **17 Jan 2027** (team report, 18 Dec; check the official notice). Original development window: **20 Oct – 30 Dec 2026**. Publish on Project Hub on **30 Dec**: engagement points are ranked against the other teams and the publishing window may close as early as **15 Jan**.

**US** = software and docs (remote) · **TR** = hands-on build and biology (lab)

| Week | Dates | US | TR |
|---|---|---|---|
| 1 | 20–26 Oct | Repo, architecture, team guides; vision pipeline on laptop | Order parts; secure a *Daphnia magna* culture; simple test chamber; **first test videos** (laptop webcam is fine) |
| 2 | 27 Oct – 2 Nov | Tune tracking on the first videos; App Lab app skeleton | Board arrives → setup and remote access; flow cell v1 design |
| 3 | 3–9 Nov | Run vision on the board, benchmark FPS; MCU state machine and heartbeat | Print flow cell; leak test; **toxicity control for the printed material** |
| 4 | 10–16 Nov | Bridge integration; Supabase schema; telemetry | Wire pump, valve, temperature sensor, backlight; first full assembly |
| 5 | 17–23 Nov | Dashboard v1; baseline/detector code | **Clean-water baseline runs** (several days, logged) |
| 6 | 24–30 Nov | Calibrate detector thresholds from the baseline data | Pollutant dose-response round 1; fail-safe tests (pull the plug, kill the app) |
| 7 | 1–7 Dec | Detector tuning; fix issues found in tests | OECD 202 comparison test; round 2 |
| 8 | 8–14 Dec | **Feature freeze**; schematic (KiCad/Fritzing); final BOM | Build photos; tidy the setup for filming |
| 9 | 15–21 Dec | Project Hub draft (EN); maker.robotistan text (TR) | **Film the demo video**: normal flow → pollutant → alarm → valve closes → fail-safe |
| 10 | 22–30 Dec | Final review; publish 30 Dec | Final retakes; review the write-up |
| — | 30 Dec → | Share the Project Hub link (Respect, views, real comments) | Same, through university and lab networks |

## Critical path

Daphnia culture → first videos → flow cell → baseline data → pollutant tests → demo video.

If anything slips, it will be on this chain. Software can catch up in parallel; living animals and multi-day baselines can't be rushed.

## Risk register

| Risk | Mitigation |
|---|---|
| Board arrives late | Vision and the dashboard are developed on laptops with recorded video; MCU logic is written against a mock |
| Daphnia die or are stressed in the cell | Gentle peristaltic flow; aged or reconstituted water; test the printed materials for toxicity first; keep a backup culture |
| Printed parts leak or leach chemicals | PETG, aquarium-safe silicone fully cured, glass windows; 48 h soak test with Daphnia |
| False alarms from temperature or light changes | Temperature sensor, fixed exposure, enclosure to block ambient light, rolling baseline |
| Remote debugging is slow | Remote SSH access to the board; replay mode; GitHub Issues as the shared to-do list |
| Electronics mistakes (12 V, water) | Off-the-shelf MOSFET modules, separate enclosure, step-by-step wiring guide with checks before power-on |
