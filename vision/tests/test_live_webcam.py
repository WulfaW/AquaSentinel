"""vision/live_webcam.py: the camera source can be a webcam index or a stream URL."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import live_webcam  # noqa: E402


def test_camera_source_is_an_index_or_a_url():
    assert live_webcam.camera_source("2") == 2
    assert live_webcam.camera_source("http://192.168.0.50:8080/video") == "http://192.168.0.50:8080/video"
    assert live_webcam.camera_source("rtsp://phone/stream") == "rtsp://phone/stream"
