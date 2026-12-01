"""Decide whether the animals' behaviour has left its clean-water baseline.

1. Learn: the first windows (clean water) form the baseline.
2. Score: each new window's speed and active fraction become robust z-scores
   against the baseline median and spread (MAD).
3. Accumulate: a two-sided CUSUM adds up persistent deviations, so one noisy
   window does nothing, while a sustained drop (or the hyperactivity some
   toxicants cause first) builds up quickly.
4. Decide: WARNING above h_warning, ALARM above h_alarm. ALARM latches until
   reset(), mirroring the MCU, which needs a human to reopen the valve.

The baseline keeps updating with calm NORMAL windows, so slow natural drift
(time of day, ageing animals) is followed, but it freezes while anything
looks wrong, so a slowly building toxic effect isn't absorbed.
"""

import math
from collections import deque
from dataclasses import dataclass, field
from enum import Enum

import numpy as np

from .metrics import WindowMetrics


class State(str, Enum):
    LEARNING = "LEARNING"
    NORMAL = "NORMAL"
    WARNING = "WARNING"
    ALARM = "ALARM"
    NO_DATA = "NO_DATA"  # too few animals measured to judge


@dataclass
class AnomalyConfig:
    learn_windows: int = 30  # clean-water windows before judging (5 min at 10 s windows)
    baseline_windows: int = 360  # rolling baseline length (1 h at 10 s windows)
    # CUSUM tuned to catch a sustained 2-sigma shift (k = half of it) within about
    # 7 windows. On clean, independent noise with an exactly known baseline, h_alarm 7
    # gives about one to a few false alarms a year over the four one-sided sums, h_warning 4
    # about 2 warnings a day. Window-to-window correlation raises that steeply (about one
    # alarm a day at lag-1 correlation 0.3): vision/cusum_study.py. Real thresholds must
    # come from clean-water baseline runs (vision/baseline_report.py).
    k: float = 1.0  # slack, in baseline standard deviations
    h_warning: float = 4.0
    h_alarm: float = 7.0
    min_tracks: int = 3
    # Windows from a stalling camera are not judged (NO_DATA): too few frames per second, or a
    # hole in the frames longer than this. Far outside what a working stream gave on 28 Nov 2026
    # (9.2 to 17.5 FPS); not detector thresholds. A window with n_frames 0 (unknown) is judged.
    min_window_fps: float = 5.0
    max_window_gap_s: float = 2.0
    calm_score: float = 2.0  # the baseline only learns while the evidence stays below this
    rel_sigma_floor: float = 0.05  # spread is never taken as less than 5% of the median...
    abs_sigma_floor: dict = field(default_factory=lambda: {"speed": 0.0, "active_fraction": 0.05})  # ...or this
    metrics: tuple = ("speed", "active_fraction")
    # Temperature compensation of swimming speed (off until the lab measures Q10 with
    # vision/baseline_report.py): speed is rescaled to ref_temp_c as speed * q10 ** ((ref - T) / 10).
    q10: float | None = None
    ref_temp_c: float = 20.0


@dataclass(frozen=True)
class Assessment:
    state: State
    score: float  # largest CUSUM statistic, in baseline standard deviations
    reason: str  # which metric moved and which way, e.g. "speed down"
    z: dict  # this window's z-score per metric


class AnomalyDetector:
    def __init__(self, config: AnomalyConfig | None = None):
        self.config = config or AnomalyConfig()
        self.history = {m: deque(maxlen=self.config.baseline_windows) for m in self.config.metrics}
        self.temp_c: float | None = None  # last valid water temperature, kept if the sensor drops out
        self.reset()

    def reset(self, relearn: bool = False) -> None:
        """Clear the alarm and the accumulated evidence. relearn also discards the baseline."""
        self.cusum = {(m, side): 0.0 for m in self.config.metrics for side in ("up", "down")}
        self.latched = False
        if relearn:
            for h in self.history.values():
                h.clear()

    @property
    def learned(self) -> bool:
        return all(len(h) >= self.config.learn_windows for h in self.history.values())

    def baseline(self, metric: str) -> tuple[float, float]:
        """Median and robust standard deviation of the baseline for one metric."""
        values = np.asarray(self.history[metric])
        median = float(np.median(values))
        mad_sigma = 1.4826 * float(np.median(np.abs(values - median)))
        floor = max(self.config.rel_sigma_floor * abs(median), self.config.abs_sigma_floor.get(metric, 0.0), 1e-9)
        return median, max(mad_sigma, floor)

    def temperature_factor(self) -> float:
        """Multiplier from raw speed to speed at ref_temp_c (1.0 when compensation is off or no
        temperature has been seen yet)."""
        c = self.config
        if not c.q10 or self.temp_c is None:
            return 1.0
        return c.q10 ** ((c.ref_temp_c - self.temp_c) / 10)

    def update(self, m: WindowMetrics, temp_c: float | None = None) -> Assessment:
        c = self.config
        if temp_c is not None and not math.isnan(temp_c):
            self.temp_c = temp_c
        values = {name: getattr(m, name) for name in c.metrics}
        if "speed" in values:
            values["speed"] *= self.temperature_factor()

        if m.n_frames:
            duration = max(m.t_end_s - m.t_start_s, 1e-6)
            if m.n_frames / duration < c.min_window_fps or m.max_gap_s > c.max_window_gap_s:
                state = State.ALARM if self.latched else State.NO_DATA
                return Assessment(state, self._score()[0], "camera frames too sparse", {})
        if m.n_tracks < c.min_tracks or any(math.isnan(v) for v in values.values()):
            state = State.ALARM if self.latched else State.NO_DATA
            return Assessment(state, self._score()[0], "too few animals measured", {})

        if not self.learned:
            for name, v in values.items():
                self.history[name].append(v)
            return Assessment(State.LEARNING, 0.0, "", {})

        z = {}
        for name, v in values.items():
            median, sigma = self.baseline(name)
            z[name] = (v - median) / sigma
            up, down = (name, "up"), (name, "down")
            self.cusum[up] = max(0.0, self.cusum[up] + z[name] - c.k)
            self.cusum[down] = max(0.0, self.cusum[down] - z[name] - c.k)

        score, reason = self._score()
        if self.latched or score >= c.h_alarm:
            self.latched = True
            state = State.ALARM
        elif score >= c.h_warning:
            state = State.WARNING
        else:
            state = State.NORMAL
            # Gate on accumulated evidence, not on this window's z: excluding single
            # outliers would shrink the baseline spread and make it ever more jumpy.
            if score < c.calm_score:
                for name, v in values.items():
                    self.history[name].append(v)
        return Assessment(state, score, reason if score > 0 else "", z)

    def _score(self) -> tuple[float, str]:
        (metric, side), score = max(self.cusum.items(), key=lambda kv: kv[1])
        return score, f"{metric} {side}"
