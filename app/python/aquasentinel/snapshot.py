"""Small annotated camera snapshot for the dashboard.

Outlines every detected animal and adds a coloured bar with the detector
state, then shrinks and JPEG-encodes it (~30–50 KB), small enough to send
every half minute.
"""

from datetime import datetime

import cv2
import numpy as np

from .detect import Detection

STATE_COLOURS = {  # BGR
    "LEARNING": (150, 150, 150),
    "NORMAL": (60, 160, 60),
    "WARNING": (0, 160, 240),
    "ALARM": (40, 40, 220),
    "NO_DATA": (150, 150, 150),
}


def annotate(frame: np.ndarray, detections: list[Detection], state: str | None, label: str = "") -> np.ndarray:
    out = cv2.cvtColor(frame, cv2.COLOR_GRAY2BGR) if frame.ndim == 2 else frame.copy()
    cv2.drawContours(out, [d.contour for d in detections], -1, (0, 200, 0), 2)
    height, width = out.shape[:2]
    bar = max(18, height // 18)
    colour = STATE_COLOURS.get(state or "", (90, 90, 90))
    cv2.rectangle(out, (0, height - bar), (width, height), colour, -1)
    text = f"{state or '-'}  n={len(detections)}  {label}  {datetime.now():%Y-%m-%d %H:%M:%S}"
    scale = bar / 30
    cv2.putText(out, text, (6, height - bar // 4), cv2.FONT_HERSHEY_SIMPLEX, scale, (255, 255, 255), 1,
                cv2.LINE_AA)
    return out


def encode_jpeg(image: np.ndarray, width: int = 480, quality: int = 70) -> bytes:
    if image.shape[1] > width:
        height = round(image.shape[0] * width / image.shape[1])
        image = cv2.resize(image, (width, height), interpolation=cv2.INTER_AREA)
    ok, buf = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, quality])
    if not ok:
        raise ValueError("JPEG encoding failed")
    return buf.tobytes()
