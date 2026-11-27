"""aquasentinel.detect: animals lighter than the background (front light) and the region of interest."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "app" / "python"))

from aquasentinel.detect import Detector, DetectorConfig  # noqa: E402

BACKGROUND = np.full((100, 200), 100, np.uint8)


def frame_with_blobs(value):
    frame = BACKGROUND.copy()
    frame[20:26, 30:38] = value   # upper left
    frame[70:76, 150:158] = value  # lower right
    return frame


def test_light_animals_need_light_polarity():
    frame = frame_with_blobs(160)
    assert Detector(BACKGROUND, DetectorConfig(polarity="light")).detect(frame)
    assert not Detector(BACKGROUND).detect(frame)
    assert Detector(BACKGROUND).detect(frame_with_blobs(40))  # dark animals: the default


def test_region_of_interest_leaves_the_rest_out():
    config = DetectorConfig(polarity="light", roi=(0.0, 0.5, 1.0, 1.0))  # lower half only
    found = Detector(BACKGROUND, config).detect(frame_with_blobs(160))
    assert [round(d.y) for d in found] == [72]
