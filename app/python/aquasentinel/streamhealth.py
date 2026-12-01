"""Is a measurement window's video good enough to judge the animals by?

Speeds come from distances between frames divided by the time between them. With too few frames
per second, or a long gap (Wi-Fi hiccup, reconnect, a blocked read), the tracker links animals
across the gap: an animal that turned is measured as slower, and two animals can be swapped. Such
a window would feed the anomaly detector a number that says more about the stream than about the
water, so main.py skips it (the same way it skips windows stirred by the pump) and, if the stream
stays bad, treats it as lost monitoring and closes the valve.

Works on the times of the frames the app actually processed, so it covers any camera: USB,
DroidCam or ESP32-CAM. The limits are configurable (config.json: stream_min_fps, stream_max_gap_s).
Their defaults are deliberately loose, below anything seen on the board so far (9.2 to 17.5 FPS per
window on 28 Nov 2026), and should be set from vision/stream_probe.py measurements of the camera
that is finally chosen.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class StreamVerdict:
    ok: bool
    fps: float  # frame intervals per second in the window
    max_gap_s: float  # longest time between two processed frames, including the one before the window
    frames: int
    reason: str = ""


class StreamHealth:
    def __init__(self, min_fps: float = 5.0, max_gap_s: float = 1.0):
        self.min_fps = min_fps
        self.max_gap_s = max_gap_s
        self._times: list[float] = []
        self._before: float | None = None  # last frame time of the previous window

    def add(self, t_s: float) -> None:
        """Record one processed frame taken at t_s (seconds, same clock as the pipeline)."""
        self._times.append(t_s)

    def check(self, t_start_s: float, t_end_s: float) -> StreamVerdict:
        """Judge the frames between t_start_s and t_end_s (inclusive), then forget them."""
        inside = [t for t in self._times if t_start_s <= t <= t_end_s]
        self._times = [t for t in self._times if t > t_end_s]
        points = ([self._before] if self._before is not None else []) + inside
        gaps = [b - a for a, b in zip(points, points[1:])]
        max_gap = max(gaps, default=0.0)
        if inside:
            self._before = inside[-1]
        duration = t_end_s - t_start_s
        fps = (len(inside) - 1) / duration if duration > 0 and inside else 0.0  # intervals per second
        problems = []
        if fps < self.min_fps:
            problems.append(f"{fps:.1f} FPS < {self.min_fps:g}")
        if max_gap > self.max_gap_s:
            problems.append(f"{max_gap:.1f} s gap > {self.max_gap_s:g} s")
        return StreamVerdict(not problems, fps, max_gap, len(inside), ", ".join(problems))
