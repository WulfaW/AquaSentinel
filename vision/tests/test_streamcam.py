"""aquasentinel.streamcam: frames from a URL or file, and a reconnect after the stream ended."""

import sys
from pathlib import Path

import cv2
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "app" / "python"))

from aquasentinel.streamcam import StreamCamera  # noqa: E402


def test_frames_then_an_error_then_a_reconnect(tmp_path):
    path = tmp_path / "clip.avi"
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 10, (64, 48))
    for _ in range(3):
        writer.write(np.full((48, 64, 3), 128, np.uint8))
    writer.release()

    assert StreamCamera(str(path), width=32).capture().shape == (24, 32, 3)  # shrunk, aspect kept
    camera = StreamCamera(str(path))
    assert [camera.capture().shape for _ in range(3)] == [(48, 64, 3)] * 3
    with pytest.raises(RuntimeError):  # the stream ended
        camera.capture()
    assert camera.capture().shape == (48, 64, 3)  # the next call reconnects
