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
    # Speed over a chord of this many seconds instead of frame to frame; 0 = frame to frame (see Tracker).
    speed_interval_s: float = 0.0
    # Frames further apart than this (a stalled stream) end every track and the window in progress:
    # linking across the gap would join positions seconds apart into one bogus speed, and a window
    # spanning a camera outage would be judged on the few frames around it. The outage itself is
    # handled by the app's blind_timeout_s (no picture → valve closes).
    max_frame_gap_s: float = 1.0
    # Drop a frame identical to the previous one (a frozen camera or a stream repeating its last
    # picture): it would add a speed of 0 for every animal and look like sudden immobility.
    skip_repeated_frames: bool = True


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
        self.tracker = Tracker(max_speed_px_s=max_speed_px_s, max_missed=c.max_missed,
                               speed_interval_s=c.speed_interval_s)
        self.window = MetricsWindow(c.window_s, background.shape[0], units_per_px, active,
                                    frame_width=background.shape[1])
        self.detections: list[Detection] = []
        self._last_t: float | None = None
        self._last_sample: np.ndarray | None = None
        self.skipped_repeats = 0  # frames dropped as repeats of the previous one
        self.skipped_out_of_order = 0  # frames whose time was not after the previous frame's
        self.gaps = 0  # times the tracks were dropped after a gap in the frames

    def process(self, t_s: float, frame: np.ndarray) -> WindowMetrics | None:
        """Process one frame taken at t_s seconds. Returns metrics when a window closes.

        t_s should be when the picture was taken. The board passes the time the frame arrived,
        which is later by the stream's delay; that is fine for speeds as long as the delay is
        steady (see docs/bilim/algoritma-denetimi.md, timestamp interface)."""
        c = self.config
        if self._last_t is not None and t_s <= self._last_t:
            self.skipped_out_of_order += 1
            return None
        if c.skip_repeated_frames:
            sample = frame[::4, ::4]
            if self._last_sample is not None and np.array_equal(sample, self._last_sample):
                self.skipped_repeats += 1
                return None
            self._last_sample = sample.copy()
        if self._last_t is not None and t_s - self._last_t > c.max_frame_gap_s:
            self.tracker.clear()
            self.window.discard()
            self.gaps += 1
        self._last_t = t_s
        self.detections = self.detector.detect(frame)
        speeds = self.tracker.update(t_s, self.detections)
        return self.window.add(t_s, self.detections, speeds)

    def flush(self, t_s: float) -> WindowMetrics | None:
        return self.window.flush(t_s)
