# Vision

Laptop tools for developing and checking the tracking pipeline on recorded videos, without the board.

The pipeline itself lives in [`app/python/aquasentinel/`](../app/python/aquasentinel/), so the exact same code later runs on the UNO Q. These tools just feed it video files.

| File | Purpose |
|---|---|
| `replay.py` | Run the pipeline and anomaly detector on a video → metrics CSV with the detector's verdict, optional annotated video, processing FPS |
| `calibrate.py` | Click two points on the ruler in the frame → `--mm-per-px` value |
| `synthetic.py` | Generate test videos with known speeds, still animals and an optional simulated pollutant |
| `baseline_report.py` | Analyse clean-water baseline runs (`metrics.csv`) and suggest detector thresholds |
| `live_webcam.py` | Live window with the tracker drawn on top; `--camera` is a webcam index or a stream URL (a phone's IP-camera app) |
| `laptop_board.py` | Run the **whole board app** on this laptop, with stand-ins for the microcontroller and camera, live to the dashboard and Telegram |
| `tests/` | Checks against synthetic ground truth (`pytest vision/tests`) |

## Setup

Python 3.10+.

```bash
python -m venv .venv
```

```bash
.venv/Scripts/pip install -r vision/requirements.txt
```

(On macOS/Linux use `.venv/bin/pip`.) Don't install these into the App Lab app: the board's container already has its own OpenCV.

## Processing a test video

Videos come from the team's shared drive (see [guide 02](../docs/ekip/02-ilk-test-videolari.md)); put them in `data/raw/`, which git ignores.

**1. Find the scale.** Click two points 10 mm apart on the ruler or graph paper:

```bash
python vision/calibrate.py data/raw/2026-10-24_normal_az_01.mp4 --mm 10
```

**2. Run the pipeline**, using the empty-cell video as the background:

```bash
python vision/replay.py data/raw/2026-10-24_normal_az_01.mp4 --background data/raw/2026-10-24_bos_kap_01.mp4 --mm-per-px 0.021 --annotate --out data/processed
```

**3. Check the annotated video.** Every animal should have a green outline; blue lines are recent tracks and red numbers are track IDs. Then look at `*_metrics.csv`:

| Column | Meaning |
|---|---|
| `n_detected` | Median number of animals visible per frame |
| `n_tracks` | Animals followed long enough in the window to measure |
| `speed_mm_s` | Median of each animal's mean swimming speed |
| `active_fraction` | Share of measured animals faster than 1 mm/s |
| `mean_y` | Average vertical position (0 = top, 1 = bottom) |
| `state` | Detector verdict: `LEARNING`, `NORMAL`, `WARNING`, `ALARM` or `NO_DATA` |
| `score` | Accumulated evidence (CUSUM), in baseline standard deviations; `ALARM` at 7 |
| `reason` | Which metric moved and which way, e.g. `speed down` |

## Running the whole app on a laptop

`laptop_board.py` runs the real `app/python/main.py`, the same file the UNO Q runs. Stand-ins replace only what the board has:
- **Microcontroller:** follows the rules in `app/sketch/safety.h`: it boots in fail-safe, has a 10 s heartbeat watchdog, latches alarms and accepts a reset only while Linux is alive.
- **Camera:** plays frames in real time from a synthetic video, a recorded video or the webcam.

Everything else is real: the pipeline, the detector, the uploads to Supabase, Telegram and the dashboard's reset requests. That makes it possible to test the dashboard, the alerts and the reset button before the hardware exists. Later it can play the team's Daphnia videos onto the live dashboard, for example for the demo video.

It uploads as a separate test device, `laptop-test`, so the real `lab-1` data stays clean. Register it once:

```bash
python vision/laptop_board.py --register
```

This saves a new secret to `~/.aquasentinel/laptop-test-device-key.txt` without showing it, and prints the SQL to run in Supabase's SQL Editor. The SQL contains only the secret's hash. The Supabase URL and key are read from `dashboard/.env.local`.

```bash
python vision/laptop_board.py --synthetic
```

Synthetic Daphnia: the pollutant arrives after 10 minutes and the alarm follows about a minute later. Shorter: `--learn-windows 6 --toxic-at 120`.

```bash
python vision/laptop_board.py --video lab.mp4 --background empty.mp4 --mm-per-px 0.021 --loop
```

A recorded video. `--mm-per-px` is at the video's own resolution, as from `calibrate.py`.

While it runs, type a letter and press Enter:

| Key | Does |
|---|---|
| `r` | Press the reset button on the "board" (e.g. after an alarm) |
| `s` | Linux freezes for 15 s: no heartbeats, so the valve controller goes to fail-safe (tests the fail-safe alert) |
| `q` | Quit |

Notes:
- Settings, `metrics.csv` and snapshots go to `~/.aquasentinel/laptop-board/laptop-test/`, outside the repo.
- Telegram messages go to the team group once `scripts/telegram_setup.py` has been run (it saves `~/.aquasentinel/telegram.json`). `--no-telegram` turns them off for a run.
- `--offline` skips the upload.
- `--fast` runs on virtual time, as fast as the laptop can (offline only). The tests use it.
- If the offline alert is set up in Supabase, stopping the laptop run sends the "no data" message after 5 minutes. That's a good way to test it.
- To remove the test device and all its data: `delete from public.devices where name = 'laptop-test';`

## How it works

1. **Detect by darkness, not motion.** Each frame is compared with the empty-cell background; pixels clearly darker are animals. An animal that stops moving is still detected, and immobility is exactly the toxic response we want to see. Global brightness drift is compensated.
2. **Track.** Greedy nearest-neighbour linking between frames, limited by the fastest plausible swimming speed (`--max-speed`, default 40 mm/s).
3. **Measure.** Per time window (default 10 s), every animal's mean speed is computed, then the median over animals. Medians make the result robust to tracking errors when animals cross.
4. **Decide.** The first windows (`--learn`, default 30 = 5 min) of clean water form the baseline. Each later window's speed and active fraction become robust z-scores against it, and a two-sided CUSUM adds up persistent deviations: one odd window does nothing, a sustained drop (or the hyperactivity some toxicants cause first) builds up fast. `WARNING` at 4, `ALARM` at 7; `ALARM` stays until reset, like the valve. Details: [`anomaly.py`](../app/python/aquasentinel/anomaly.py).

## Simulating a pollutant

Generate 6 minutes of video in which a pollutant arrives at 4:00 (swimming slows to 30% over a minute and half the animals stop), then replay it with a 2-minute learning period:

```bash
python vision/synthetic.py data/raw/toxic.mp4 --empty data/raw/toxic_empty.mp4 --moving 10 --still 0 --seconds 360 --toxic-at 240
```

```bash
python vision/replay.py data/raw/toxic.mp4 --background data/raw/toxic_empty.mp4 --mm-per-px 0.05 --learn 12 --annotate --out data/processed
```

Result: `NORMAL` until the pollutant, `ALARM (speed down)` at **270.9 s**, 31 s after onset, when the median speed had dropped about 25%. The annotated video shows the verdict in a coloured bar at the bottom.

On generated clean-water noise, five independent 24-hour runs raised no alarm. A sudden 30% drop alarms within 1 minute, and a slow 1%-per-window decline is caught rather than absorbed into the baseline (`tests/test_anomaly.py`). **Real recordings are noisier and correlated over time, so the thresholds must be checked against the lab's multi-day baseline runs.**

## Analysing baseline runs

Before any pollutant tests, the lab records clean water for **at least 24 h, ideally 48 h**. Copy `data/metrics.csv` off the board (one file per run) and run:

```bash
python vision/baseline_report.py data/raw/lab1_day1.csv data/raw/lab1_day2.csv --out data/processed/baseline
```

`baseline_report.md` and its plots cover:
- how much data there is, animals tracked, camera FPS
- the noise of speed and active fraction, and how correlated it is from window to window
- the temperature effect on speed (Q10)
- **false alarms the current detector would raise on this clean water**
- **suggested thresholds**, with how fast they catch a 20% and 30% speed drop injected into the same data

Try it without real data:

```bash
python vision/baseline_report.py --demo
```

On the demo (48 h, ±1.5 °C day/night swing, correlated noise), the current thresholds (warning 4, alarm 7) raise **3 false alarms a day**. The suggested ones (13.7 / 24) raise none and still catch a 30% drop in about 1 minute and a 20% drop in about 1.5 minutes. Real data will differ: **set the final thresholds from the lab's own baseline report**, as `"h_warning"` and `"h_alarm"` in the board's `config.json`. The dashboard draws whatever thresholds the board reports.

When the data has a measurable temperature effect, the report also replays the detector **with temperature compensation** using the measured Q10, and compares the two. On the demo, compensation cuts the highest clean-water score from 15.6 to 7.5: the suggested alarm threshold drops from 24 to 12, and a 30% drop is caught in 30 s instead of 55 s. To use it, set `"q10"` in the board's `config.json` together with the thresholds suggested *with* compensation.

![Baseline report time series (demo)](../docs/images/baseline-demo.png)

## Tuning

| Symptom in the annotated video | Try |
|---|---|
| Animals not outlined | Lower `--threshold` (default 40) or `--min-area` |
| Specks, bubbles or edges outlined | Raise `--threshold` or `--min-area` |
| Two touching animals outlined as one | Fewer animals per cell; a known limit for now |
| Track IDs jump between animals | Lower `--max-speed` |
| Still animals missing | Use `--background` with an empty-cell video |

## Results on synthetic video

30 s, 640×480 at 30 FPS, 8 swimming at 3.00 mm/s plus 3 still, light dimmed by 15% at 20 s:

| | Truth | Measured |
|---|---|---|
| Speed | 3.00 mm/s | 3.00–3.01 mm/s |
| Animals detected | 11 | 11 in every window |
| Active fraction | 73% | 75–77% |
| Processing speed (laptop, annotation on) | | 139 FPS |

The active fraction comes out a little high because a crossing occasionally splits one animal's track into two. Real videos will be harder than this; the first recordings from the lab are the real test.
