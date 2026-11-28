"""Find Daphnia in a bright-field frame.

The animals are dark silhouettes on a bright backlight. They are found by how
much darker they are than a background frame, not by motion, so an animal that
stops swimming is still detected. Immobility is the toxic signal that matters
most.
"""

from dataclasses import dataclass, field

import cv2
import numpy as np


@dataclass(eq=False)
class Detection:
    x: float
    y: float
    area_px: float
    contour: np.ndarray = field(repr=False)


@dataclass
class DetectorConfig:
    threshold: int = 40  # grey levels darker than the background that count as an animal
    min_area_px: int = 15
    max_area_px: int = 5000
    blur_px: int = 3  # median blur kernel (odd); 0 or 1 disables
    polarity: str = "dark"  # "dark": animals darker than the background (backlight); "light": lighter (front light); "color": orange/brown animals on a grey/blue tank (needs colour frames)
    roi: tuple[float, float, float, float] | None = None  # (x0, y0, x1, y1) as fractions of the frame; None = all


def to_gray(frame: np.ndarray) -> np.ndarray:
    if frame.ndim == 2:
        return frame
    return cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)


def median_background(frames) -> np.ndarray:
    """Per-pixel median of several frames.

    Best built from a video of the empty cell. Built from a video with animals
    in it, swimmers vanish into the median but animals that never move become
    part of the background and go undetected.
    """
    stack = np.stack([to_gray(f) for f in frames])
    return np.median(stack, axis=0).astype(np.uint8)


class Detector:
    def __init__(self, background: np.ndarray, config: DetectorConfig | None = None):
        self.config = config or DetectorConfig()
        bg = self._prepare(to_gray(background))
        self.background = bg.astype(np.float32)
        self._bg_level = max(float(np.median(bg)), 1.0)
        self._kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        self._roi = None
        if self.config.roi:  # keeps tank rims and other bright edges out of the detection
            h, w = bg.shape
            x0, y0, x1, y1 = self.config.roi
            self._roi = np.zeros((h, w), np.uint8)
            self._roi[round(y0 * h):round(y1 * h), round(x0 * w):round(x1 * w)] = 255

    def _prepare(self, gray: np.ndarray) -> np.ndarray:
        if self.config.blur_px > 1:
            return cv2.medianBlur(gray, self.config.blur_px)
        return gray

    def _color_mask(self, frame: np.ndarray) -> np.ndarray:
        # Orange-brown animals: red well above blue, compared with the local average so slow
        # colour gradients, tank edges and grid lines (all grey/blue) never trigger. No background needed.
        b, _, r = cv2.split(frame)
        chroma = r.astype(np.float32) - b.astype(np.float32)
        diff = chroma - cv2.blur(chroma, (45, 45))  # box filter: much faster than a Gaussian on the board
        mask = np.where(diff > self.config.threshold, 255, 0).astype(np.uint8)
        return cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))

    def mask(self, frame: np.ndarray) -> np.ndarray:
        if self.config.polarity == "color" and frame.ndim == 3:
            mask = self._color_mask(frame)
            return mask if self._roi is None else cv2.bitwise_and(mask, self._roi)
        gray = self._prepare(to_gray(frame))
        # Follow global brightness drift so a dimmer backlight doesn't turn the
        # whole frame into "dark animal".
        gain = float(np.median(gray)) / self._bg_level
        diff = self.background * gain - gray.astype(np.float32)  # positive: darker than the background
        if self.config.polarity == "light":
            diff = -diff
        mask = np.where(diff > self.config.threshold, 255, 0).astype(np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, self._kernel)
        return mask if self._roi is None else cv2.bitwise_and(mask, self._roi)

    def detect(self, frame: np.ndarray) -> list[Detection]:
        contours, _ = cv2.findContours(self.mask(frame), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        detections = []
        for contour in contours:
            m = cv2.moments(contour)
            area = m["m00"]
            if area <= 0 or not self.config.min_area_px <= area <= self.config.max_area_px:
                continue
            detections.append(Detection(m["m10"] / area, m["m01"] / area, area, contour))
        return detections
