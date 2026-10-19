"""Turn per-frame detections and track steps into behaviour metrics per time window."""

import math
from collections import defaultdict
from dataclasses import dataclass

import numpy as np

from .detect import Detection
from .track import Track


@dataclass(frozen=True)
class WindowMetrics:
    t_start_s: float
    t_end_s: float
    n_detected: float  # median animals visible per frame
    n_tracks: int  # animals followed long enough to measure speed
    speed: float  # median of per-animal mean speeds, units/s (nan if none measured)
    active_fraction: float  # share of measured animals faster than the activity threshold
    mean_y: float  # mean vertical position, 0 = top of frame, 1 = bottom


class MetricsWindow:
    def __init__(
        self,
        fps: float,
        window_s: float,
        frame_height: int,
        units_per_px: float = 1.0,
        active_threshold: float = 1.0,
    ):
        self.fps = fps
        self.window_frames = max(1, round(window_s * fps))
        self.frame_height = frame_height
        self.units_per_px = units_per_px
        self.active_threshold = active_threshold  # units/s
        # A track needs this many speed samples in the window to count.
        self.min_samples = max(3, self.window_frames // 4)
        self._reset(0)

    def _reset(self, start_frame: int) -> None:
        self._start = start_frame
        self._frames = 0
        self._counts: list[int] = []
        self._ys: list[float] = []
        self._speeds: dict[int, list[float]] = defaultdict(list)

    def add(
        self, frame_idx: int, detections: list[Detection], steps: list[tuple[Track, float]]
    ) -> WindowMetrics | None:
        """Add one frame. Returns the finished window's metrics when a window closes."""
        self._frames += 1
        self._counts.append(len(detections))
        self._ys.extend(d.y / self.frame_height for d in detections)
        for track, step_px in steps:
            self._speeds[track.id].append(step_px * self.fps * self.units_per_px)
        if self._frames < self.window_frames:
            return None
        result = self._summarise(frame_idx + 1)
        self._reset(frame_idx + 1)
        return result

    def flush(self, end_frame: int) -> WindowMetrics | None:
        """Metrics for a partial last window, if it holds at least half a window."""
        if self._frames < self.window_frames / 2:
            return None
        return self._summarise(end_frame)

    def _summarise(self, end_frame: int) -> WindowMetrics:
        per_animal = [float(np.mean(s)) for s in self._speeds.values() if len(s) >= self.min_samples]
        if per_animal:
            speed = float(np.median(per_animal))
            active = sum(s > self.active_threshold for s in per_animal) / len(per_animal)
        else:
            speed, active = math.nan, math.nan
        return WindowMetrics(
            t_start_s=self._start / self.fps,
            t_end_s=end_frame / self.fps,
            n_detected=float(np.median(self._counts)),
            n_tracks=len(per_animal),
            speed=speed,
            active_fraction=active,
            mean_y=float(np.mean(self._ys)) if self._ys else math.nan,
        )
