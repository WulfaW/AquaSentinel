"""AquaSentinel vision core: detection, tracking, behaviour metrics and anomaly detection.

Depends only on OpenCV and numpy, so the same code runs in the App Lab
container on the UNO Q and on a laptop through the tools in vision/.
"""

from .anomaly import AnomalyConfig, AnomalyDetector, Assessment, State
from .detect import Detection, Detector, DetectorConfig, median_background
from .metrics import MetricsWindow, WindowMetrics
from .pipeline import Pipeline, PipelineConfig
from .track import Track, Tracker

__all__ = [
    "AnomalyConfig",
    "AnomalyDetector",
    "Assessment",
    "State",
    "Detection",
    "Detector",
    "DetectorConfig",
    "median_background",
    "MetricsWindow",
    "WindowMetrics",
    "Pipeline",
    "PipelineConfig",
    "Track",
    "Tracker",
]
