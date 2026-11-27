"""Frame → detections → tracks → behaviour metrics, in one object.

Shared by the App Lab app (live camera) and vision/replay.py (video files),
so both measure exactly the same way.
"""

from dataclasses import dataclass

import numpy as np

from .detect import Detection, Detector, DetectorConfig
from .metrics import MetricsWindow, WindowMetrics
from .track import Tracker


@dataclass
class PipelineConfig:
    mm_per_px: float | None = None  # scale at the processing resolution; None = report px
    window_s: float = 10.0
    threshold: int = 40
    min_area_px: int = 15
    max_area_px: int = 5000
    max_speed_mm_s: float = 40.0  # fastest plausible swimming, used to link tracks
    max_speed_px_s: float = 900.0  # same limit when uncalibrated
    active_threshold: float | None = None  # units/s; default 1 mm/s, or 20 px/s uncalibrated
    max_missed: int = 5
    polarity: str = "dark"  # "light" for animals lighter than the background
    roi: tuple[float, float, float, float] | None = None  # (x0, y0, x1, y1) fractions of the frame


class Pipeline:
    def __init__(self, background: np.ndarray, config: PipelineConfig | None = None):
        self.config = c = config or PipelineConfig()
        if c.mm_per_px:
            self.unit = "mm"
            units_per_px = c.mm_per_px
            max_speed_px_s = c.max_speed_mm_s / c.mm_per_px
            active = 1.0 if c.active_threshold is None else c.active_threshold
        else:
            self.unit = "px"
            units_per_px = 1.0
            max_speed_px_s = c.max_speed_px_s
            active = 20.0 if c.active_threshold is None else c.active_threshold

        self.detector = Detector(background, DetectorConfig(c.threshold, c.min_area_px, c.max_area_px,
                                                       polarity=c.polarity, roi=c.roi))
        self.tracker = Tracker(max_speed_px_s=max_speed_px_s, max_missed=c.max_missed)
        self.window = MetricsWindow(c.window_s, background.shape[0], units_per_px, active)
        self.detections: list[Detection] = []

    def process(self, t_s: float, frame: np.ndarray) -> WindowMetrics | None:
        """Process one frame taken at t_s seconds. Returns metrics when a window closes."""
        self.detections = self.detector.detect(frame)
        speeds = self.tracker.update(t_s, self.detections)
        return self.window.add(t_s, self.detections, speeds)

    def flush(self, t_s: float) -> WindowMetrics | None:
        return self.window.flush(t_s)
