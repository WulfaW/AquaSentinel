"""Frames from a stream URL (http MJPEG, rtsp) for App Lab images that lack the generic Camera class."""

import cv2


class StreamCamera:
    def __init__(self, url, width=None):
        self.url, self.width, self.cap = url, width, None  # width: shrink frames to this width (same pixel scale as the settings)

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
        if self.width and frame.shape[1] > self.width:
            frame = cv2.resize(frame, (self.width, round(frame.shape[0] * self.width / frame.shape[1])),
                               interpolation=cv2.INTER_AREA)
        return frame
