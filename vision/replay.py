"""Run the AquaSentinel vision pipeline on a recorded video.

Writes behaviour metrics per time window to CSV and, optionally, an annotated
video with detections and tracks drawn on it.

    python vision/replay.py data/2026-10-24_normal_az_01.mp4 \
        --background data/2026-10-24_bos_kap_01.mp4 --mm-per-px 0.021 --annotate

Without --mm-per-px, speeds are reported in px/s.
"""

import argparse
import csv
import math
import sys
import time
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app" / "python"))

from aquasentinel import Detector, DetectorConfig, MetricsWindow, Tracker, median_background  # noqa: E402

BACKGROUND_SAMPLES = 50
TRAIL_POINTS = 20


def open_video(path) -> cv2.VideoCapture:
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        sys.exit(f"cannot open video: {path}")
    return cap


def resize(frame, width):
    if not width or frame.shape[1] == width:
        return frame
    height = round(frame.shape[0] * width / frame.shape[1])
    return cv2.resize(frame, (width, height), interpolation=cv2.INTER_AREA)


def sample_frames(path, n, width):
    """Up to n frames spread evenly across the video."""
    cap = open_video(path)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or n
    frames = []
    for idx in np.linspace(0, max(total - 1, 0), num=min(n, total)).astype(int):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(idx))
        ok, frame = cap.read()
        if ok:
            frames.append(resize(frame, width))
    cap.release()
    if not frames:
        sys.exit(f"no frames could be read from {path}")
    return frames


def draw(frame, detections, tracks, metrics, unit, t_s):
    out = frame.copy()
    cv2.drawContours(out, [d.contour for d in detections], -1, (0, 200, 0), 1)
    for track in tracks:
        if track.missed:
            continue
        pts = np.array([(x, y) for _, x, y in track.points[-TRAIL_POINTS:]], dtype=np.int32)
        cv2.polylines(out, [pts], False, (255, 140, 0), 1)
        x, y = pts[-1]
        cv2.putText(out, str(track.id), (int(x) + 6, int(y) - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
    hud = f"t={t_s:6.1f}s  n={len(detections)}"
    if metrics is not None and not math.isnan(metrics.speed):
        hud += f"  speed={metrics.speed:.2f} {unit}/s  active={metrics.active_fraction:.0%}"
    cv2.rectangle(out, (0, 0), (out.shape[1], 22), (0, 0, 0), -1)
    cv2.putText(out, hud, (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("video", type=Path)
    p.add_argument("--background", type=Path, help="video of the empty cell (strongly recommended)")
    p.add_argument("--mm-per-px", type=float, help="scale at the video's original resolution (see calibrate.py)")
    p.add_argument("--out", type=Path, help="output folder (default: next to the video)")
    p.add_argument("--window", type=float, default=10.0, help="metrics window length, s (default 10)")
    p.add_argument("--threshold", type=int, default=40, help="darkness threshold, grey levels (default 40)")
    p.add_argument("--min-area", type=int, default=15, help="smallest animal, px (default 15)")
    p.add_argument("--max-area", type=int, default=5000, help="largest animal, px (default 5000)")
    p.add_argument("--max-speed", type=float, default=40.0,
                   help="fastest plausible swimming, mm/s, used to link tracks (default 40)")
    p.add_argument("--max-jump-px", type=float, help="override the per-frame link distance, px")
    p.add_argument("--active-threshold", type=float,
                   help="speed above which an animal counts as active (default 1 mm/s, or 20 px/s uncalibrated)")
    p.add_argument("--width", type=int, help="resize frames to this width before processing")
    p.add_argument("--fps", type=float, help="override the frame rate stored in the video")
    p.add_argument("--max-frames", type=int, help="stop after this many frames")
    p.add_argument("--annotate", action="store_true", help="write an annotated video")
    p.add_argument("--show", action="store_true", help="show the annotated video live (q to quit)")
    args = p.parse_args(argv)

    cap = open_video(args.video)
    fps = args.fps or cap.get(cv2.CAP_PROP_FPS)
    if not fps or fps <= 1:
        sys.exit("video has no usable frame rate; pass --fps")
    orig_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    ok, first = cap.read()
    if not ok:
        sys.exit("video has no frames")
    first = resize(first, args.width)
    height, width = first.shape[:2]

    if args.mm_per_px:
        units_per_px = args.mm_per_px * orig_w / width
        unit = "mm"
        max_jump_px = args.max_jump_px or args.max_speed / fps / units_per_px
        active_threshold = args.active_threshold if args.active_threshold is not None else 1.0
    else:
        units_per_px = 1.0
        unit = "px"
        max_jump_px = args.max_jump_px or 30.0
        active_threshold = args.active_threshold if args.active_threshold is not None else 20.0
        print("warning: no --mm-per-px, speeds are in px/s", file=sys.stderr)

    if args.background:
        bg_frames = sample_frames(args.background, BACKGROUND_SAMPLES, args.width)
    else:
        print("warning: no --background; using the median of this video. "
              "Animals that never move will be missed.", file=sys.stderr)
        bg_frames = sample_frames(args.video, BACKGROUND_SAMPLES, args.width)
    background = median_background(bg_frames)
    if background.shape != (height, width):
        sys.exit(f"background is {background.shape[1]}x{background.shape[0]}, video is {width}x{height}")

    detector = Detector(background, DetectorConfig(args.threshold, args.min_area, args.max_area))
    tracker = Tracker(max_jump_px=max_jump_px, max_missed=max(2, round(fps / 6)))
    window = MetricsWindow(fps, args.window, height, units_per_px, active_threshold)

    out_dir = args.out or args.video.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / f"{args.video.stem}_metrics.csv"
    writer = None
    if args.annotate:
        video_path = out_dir / f"{args.video.stem}_annotated.mp4"
        writer = cv2.VideoWriter(str(video_path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))

    speed_col = f"speed_{unit}_s"
    rows, last_metrics = [], None
    frame_idx, frame = 0, first
    started = time.perf_counter()
    while True:
        detections = detector.detect(frame)
        steps = tracker.update(frame_idx, detections)
        result = window.add(frame_idx, detections, steps)
        if result:
            rows.append(result)
            last_metrics = result
        if writer or args.show:
            annotated = draw(frame, detections, tracker.tracks, last_metrics, unit, frame_idx / fps)
            if writer:
                writer.write(annotated)
            if args.show:
                cv2.imshow("AquaSentinel replay", annotated)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
        frame_idx += 1
        if args.max_frames and frame_idx >= args.max_frames:
            break
        ok, frame = cap.read()
        if not ok:
            break
        frame = resize(frame, args.width)
    elapsed = time.perf_counter() - started

    tail = window.flush(frame_idx)
    if tail:
        rows.append(tail)
    cap.release()
    if writer:
        writer.release()
    if args.show:
        cv2.destroyAllWindows()

    with open(csv_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["window", "t_start_s", "t_end_s", "n_detected", "n_tracks", speed_col, "active_fraction", "mean_y"])
        for i, r in enumerate(rows):
            w.writerow([i, f"{r.t_start_s:.2f}", f"{r.t_end_s:.2f}", r.n_detected, r.n_tracks,
                        f"{r.speed:.3f}", f"{r.active_fraction:.3f}", f"{r.mean_y:.3f}"])

    speeds = [r.speed for r in rows if not math.isnan(r.speed)]
    print(f"{frame_idx} frames at {width}x{height}, processed at {frame_idx / elapsed:.1f} FPS")
    print(f"{len(rows)} windows of {args.window:g} s -> {csv_path}")
    if speeds:
        print(f"median speed {np.median(speeds):.2f} {unit}/s, "
              f"median active fraction {np.nanmedian([r.active_fraction for r in rows]):.0%}")
    if writer:
        print(f"annotated video -> {video_path}")
    return rows


if __name__ == "__main__":
    main()
