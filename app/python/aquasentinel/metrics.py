"""Turn per-frame detections and track speeds into behaviour metrics per time window."""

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
    # Frame coverage, so a window built from a stalling camera can be told apart from a good one.
    # Defaults keep older callers (vision/baseline_report.py rebuilds windows from CSVs) working.
    n_frames: int = 0  # frames that went into this window (0 = unknown)
    max_gap_s: float = 0.0  # longest time between two consecutive frames in it
    # Mean horizontal position, 0 = left, 1 = right (nan if unknown). With mean_y it shows whether
    # the animals drift towards one side, e.g. towards a lamp (phototaxis), which mean_y alone can't.
    mean_x: float = math.nan


class MetricsWindow:
    def __init__(
        self,
        window_s: float,
        frame_height: int,
        units_per_px: float = 1.0,
        active_threshold: float = 1.0,
        frame_width: int | None = None,
    ):
        self.frame_width = frame_width
        self.window_s = window_s
        self.frame_height = frame_height
        self.units_per_px = units_per_px
        self.active_threshold = active_threshold  # units/s
        self._start: float | None = None
        self._last_t: float | None = None
        self._reset(None)

    def _reset(self, start_s: float | None) -> None:
        self._start = start_s
        self._frames = 0
        self._max_gap = 0.0  # self._last_t carries over: a stall between two windows counts in the next
        self._counts: list[int] = []
        self._ys: list[float] = []
        self._xs: list[float] = []
        self._speeds: dict[int, list[float]] = defaultdict(list)

    def add(
        self, t_s: float, detections: list[Detection], speeds: list[tuple[Track, float]]
    ) -> WindowMetrics | None:
        """Add one frame taken at t_s. Returns the finished window's metrics when a window closes."""
        if self._start is None:
            self._start = t_s
        if self._last_t is not None:
            self._max_gap = max(self._max_gap, t_s - self._last_t)
        self._last_t = t_s
        self._frames += 1
        self._counts.append(len(detections))
        self._ys.extend(d.y / self.frame_height for d in detections)
        if self.frame_width:
            self._xs.extend(d.x / self.frame_width for d in detections)
        for track, px_s in speeds:
            self._speeds[track.id].append(px_s * self.units_per_px)
        if t_s - self._start < self.window_s:
            return None
        result = self._summarise(t_s)
        self._reset(None)
        return result

    def discard(self) -> None:
        """Drop the window in progress; the next frame starts a new one."""
        self._reset(None)
        self._last_t = None

    def flush(self, end_s: float) -> WindowMetrics | None:
        """Metrics for a partial last window, if it covers at least half a window."""
        if self._start is None or end_s - self._start < self.window_s / 2:
            return None
        return self._summarise(end_s)

    def _summarise(self, end_s: float) -> WindowMetrics:
        # A track needs speed samples from at least a quarter of the window's frames to count.
        min_samples = max(3, self._frames // 4)
        per_animal = [float(np.mean(s)) for s in self._speeds.values() if len(s) >= min_samples]
        if per_animal:
            speed = float(np.median(per_animal))
            active = sum(s > self.active_threshold for s in per_animal) / len(per_animal)
        else:
            speed, active = math.nan, math.nan
        return WindowMetrics(
            t_start_s=self._start,
            t_end_s=end_s,
            n_detected=float(np.median(self._counts)),
            n_tracks=len(per_animal),
            speed=speed,
            active_fraction=active,
            mean_y=float(np.mean(self._ys)) if self._ys else math.nan,
            n_frames=self._frames,
            max_gap_s=self._max_gap,
            mean_x=float(np.mean(self._xs)) if self._xs else math.nan,
        )
