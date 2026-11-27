"""Live webcam window with the AquaSentinel tracker drawn on top.

    python vision/live_webcam.py --camera 2
    python vision/live_webcam.py --camera http://192.168.x.x:8080/video      # a phone's IP-camera app

--camera is a webcam index or a stream URL (http, https, rtsp); AQUASENTINEL_CAMERA sets the
default. First a plain preview (aim, focus, light). With the dish EMPTY press b to take the
background, then add the animals. b again retakes it, q quits.
"""

import argparse
import os
import sys
import time

import cv2

from replay import draw  # also puts app/python on sys.path

from aquasentinel import AnomalyConfig, AnomalyDetector, Pipeline, PipelineConfig, median_background  # noqa: E402

BACKGROUND_FRAMES = 30


def camera_source(text):
    """A webcam index as an int, anything else (a stream URL) unchanged."""
    return int(text) if text.isdigit() else text


def open_camera(source, width, height):
    if isinstance(source, int):
        cap = cv2.VideoCapture(source, cv2.CAP_DSHOW)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
    else:  # the phone sends its own resolution
        cap = cv2.VideoCapture(source, cv2.CAP_FFMPEG)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # keep the delay small
    return cap


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--camera", type=camera_source, default=camera_source(os.environ.get("AQUASENTINEL_CAMERA", "0")),
                   help="webcam index or stream URL (default 0, or AQUASENTINEL_CAMERA)")
    p.add_argument("--width", type=int, default=1280)
    p.add_argument("--height", type=int, default=720)
    p.add_argument("--mm-per-px", type=float, help="see calibrate.py; speeds are in px/s without it")
    p.add_argument("--threshold", type=int, default=40, help="darkness threshold, grey levels")
    p.add_argument("--min-area", type=int, default=15, help="smallest animal, px")
    args = p.parse_args()

    cap = open_camera(args.camera, args.width, args.height)
    if not cap.isOpened():
        sys.exit(f"cannot open camera {args.camera}")

    pipeline = detector = metrics = verdict = None
    t0 = 0.0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if pipeline is None:
            view = frame.copy()
            cv2.putText(view, "PREVIEW: empty the dish, press b for the background, q quits", (10, 24),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        else:
            t = time.perf_counter() - t0
            result = pipeline.process(t, frame)
            if result:
                metrics, verdict = result, detector.update(result)
            view = draw(frame, pipeline, metrics, verdict, t)
        cv2.imshow("AquaSentinel live", view)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        if key == ord("b"):
            background = median_background([cap.read()[1] for _ in range(BACKGROUND_FRAMES)])
            pipeline = Pipeline(background, PipelineConfig(
                mm_per_px=args.mm_per_px, threshold=args.threshold, min_area_px=args.min_area, max_missed=5))
            detector = AnomalyDetector(AnomalyConfig())
            metrics = verdict = None
            t0 = time.perf_counter()
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
