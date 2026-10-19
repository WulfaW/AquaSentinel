# Vision

Offline development of the tracking pipeline. Everything here runs on a laptop with recorded videos, so vision work doesn't wait for the board. The code that ships on the UNO Q lives in [`app/`](../app/).

Planned contents:

| Item | Purpose |
|---|---|
| Phase-1 prototype | The existing OpenCV background-subtraction + centroid tracking script |
| Replay runner | Run the pipeline on a video file, output metrics as CSV and an annotated video |
| Benchmark | Measure FPS at different resolutions, both on a laptop and on the UNO Q |
| Calibration | Pixel → mm conversion from a scale in the frame |

Test videos are **not** stored in git; they go in the team's shared drive (see `docs/ekip/02-ilk-test-videolari.md`).
