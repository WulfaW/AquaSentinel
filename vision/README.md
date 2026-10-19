# Vision

Laptop tools for developing and checking the tracking pipeline on recorded videos, without the board.

The pipeline itself lives in [`app/python/aquasentinel/`](../app/python/aquasentinel/), so the exact same code later runs on the UNO Q. These tools just feed it video files.

| File | Purpose |
|---|---|
| `replay.py` | Run the pipeline on a video → metrics CSV, optional annotated video, processing FPS |
| `calibrate.py` | Click two points on the ruler in the frame → `--mm-per-px` value |
| `synthetic.py` | Generate test videos with known speeds and still animals |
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

## How it works

1. **Detect by darkness, not motion.** Each frame is compared with the empty-cell background; pixels clearly darker are animals. An animal that stops moving is still detected, and immobility is exactly the toxic response we want to see. Global brightness drift is compensated.
2. **Track.** Greedy nearest-neighbour linking between frames, limited by the fastest plausible swimming speed (`--max-speed`, default 40 mm/s).
3. **Measure.** Per time window (default 10 s), every animal's mean speed is computed, then the median over animals. Medians make the result robust to tracking errors when animals cross.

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
