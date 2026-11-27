"""Frames from a stream URL (http MJPEG, rtsp) for App Lab images that lack the generic Camera class."""

import cv2


class StreamCamera:
    def __init__(self, url):
        self.url, self.cap = url, None

    def start(self):
        self.cap = cv2.VideoCapture(self.url, cv2.CAP_FFMPEG)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # keep the delay small

    def capture(self):
        """The next BGR frame. A lost stream raises, and the next call reconnects."""
        if self.cap is None:
            self.start()
        ok, frame = self.cap.read()
        if not ok:
            self.cap.release()
            self.cap = None
            raise RuntimeError(f"no frame from {self.url}")
        return frame
