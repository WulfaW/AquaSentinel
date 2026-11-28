"""Live window with the AquaSentinel tracker drawn on top.

    python vision/live_webcam.py --camera 2
    python vision/live_webcam.py --camera http://192.168.x.x:4747/video --light --roi 0,0.36,1,1 \
        --threshold 15 --min-area 8 --max-area 600 --auto      # a phone's IP-camera app, front light

--camera is a webcam index or a stream URL (http, https, rtsp); AQUASENTINEL_CAMERA sets the
default. Frames are shrunk to --width, the pixel scale of the settings. The background is the median of
30 frames over 15 s, so swimming animals vanish from it: press b (or start with --auto) and keep the
camera still. b again retakes it, q quits. A phone app that serves one client only (DroidCam) must not
be open anywhere else, e.g. on the board.
"""

import argparse
import os
import sys
import time

import cv2

from replay import draw  # also puts app/python/ on sys.path

from aquasentinel import AnomalyConfig, AnomalyDetector, Pipeline, PipelineConfig, median_background  # noqa: E402

BACKGROUND_FRAMES = 30
BACKGROUND_SECONDS = 15.0
WINDOW = "AquaSentinel live"


def camera_source(text):
    """A webcam index as an int, anything else (a stream URL) unchanged."""
    return int(text) if text.isdigit() else text


def open_camera(source):
    if isinstance(source, int):
        cap = cv2.VideoCapture(source, cv2.CAP_DSHOW)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    else:  # the phone sends its own resolution
        cap = cv2.VideoCapture(source, cv2.CAP_FFMPEG)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # keep the delay small
    return cap


def read(cap, width):
    ok, frame = cap.read()
    if not ok:
        sys.exit("the camera stopped sending frames")
    if frame.shape[1] > width:
        frame = cv2.resize(frame, (width, round(frame.shape[0] * width / frame.shape[1])), interpolation=cv2.INTER_AREA)
    return frame


def take_background(cap, width):
    frames, start = [], time.perf_counter()
    while len(frames) < BACKGROUND_FRAMES:
        frame = read(cap, width)
        if time.perf_counter() - start >= len(frames) * BACKGROUND_SECONDS / BACKGROUND_FRAMES:
            frames.append(frame)
        view = frame.copy()
        cv2.putText(view, f"BACKGROUND {len(frames)}/{BACKGROUND_FRAMES}: keep the camera still", (10, 24),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        cv2.imshow(WINDOW, view)
        cv2.waitKey(1)
    return median_background(frames)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--camera", type=camera_source, default=camera_source(os.environ.get("AQUASENTINEL_CAMERA", "0")),
                   help="webcam index or stream URL (default 0, or AQUASENTINEL_CAMERA)")
    p.add_argument("--width", type=int, default=640, help="process frames at this width, px (default 640)")
    p.add_argument("--auto", action="store_true", help="take the background right away")
    p.add_argument("--mm-per-px", type=float, help="see calibrate.py; speeds are in px/s without it")
    p.add_argument("--threshold", type=int, default=40, help="grey levels off the background, default 40")
    p.add_argument("--min-area", type=int, default=15, help="smallest animal, px (default 15)")
    p.add_argument("--max-area", type=int, default=5000, help="largest animal, px (default 5000)")
    p.add_argument("--light", action="store_true", help="animals are lighter than the background (front light)")
    p.add_argument("--color", action="store_true", help="find orange/brown animals by colour (--threshold = colour levels, try 18)")
    p.add_argument("--roi", type=lambda s: tuple(float(v) for v in s.split(",")), metavar="X0,Y0,X1,Y1",
                   help="only look inside this box, as fractions of the frame")
    args = p.parse_args()

    cap = open_camera(args.camera)
    if not cap.isOpened():
        sys.exit(f"cannot open camera {args.camera}")

    pipeline = detector = metrics = verdict = None
    t0 = 0.0
    retake = args.auto
    while True:
        if retake:
            background = take_background(cap, args.width)
            pipeline = Pipeline(background, PipelineConfig(
                mm_per_px=args.mm_per_px, threshold=args.threshold, min_area_px=args.min_area,
                max_area_px=args.max_area, polarity="color" if args.color else "light" if args.light else "dark", roi=args.roi, max_missed=5))
            detector = AnomalyDetector(AnomalyConfig())
            metrics = verdict = None
            t0 = time.perf_counter()
            retake = False
        frame = read(cap, args.width)
        if pipeline is None:
            view = frame.copy()
            cv2.putText(view, "PREVIEW: press b for the background, q quits", (10, 24),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        else:
            t = time.perf_counter() - t0
            result = pipeline.process(t, frame)
            if result:
                metrics, verdict = result, detector.update(result)
            view = draw(frame, pipeline, metrics, verdict, t)
        cv2.imshow(WINDOW, view)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        retake = key == ord("b")
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
