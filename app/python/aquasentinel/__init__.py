"""AquaSentinel vision core: detection, tracking and behaviour metrics.

Depends only on OpenCV and numpy, so the same code runs in the App Lab
container on the UNO Q and on a laptop through the tools in vision/.
"""

from .detect import Detection, Detector, DetectorConfig, median_background
from .metrics import MetricsWindow, WindowMetrics
from .track import Track, Tracker

__all__ = [
    "Detection",
    "Detector",
    "DetectorConfig",
    "median_background",
    "MetricsWindow",
    "WindowMetrics",
    "Track",
    "Tracker",
]
