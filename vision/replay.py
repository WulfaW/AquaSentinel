"""Run the AquaSentinel vision pipeline and anomaly detector on a recorded video.

Writes behaviour metrics and the detector's verdict per time window to CSV
and, optionally, an annotated video with detections and tracks drawn on it.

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

from aquasentinel import (  # noqa: E402
    AnomalyConfig,
    AnomalyDetector,
    Pipeline,
    PipelineConfig,
    State,
    median_background,
)

BACKGROUND_SAMPLES = 50
TRAIL_POINTS = 20
STATE_COLOURS = {  # BGR
    State.LEARNING: (160, 160, 160),
    State.NORMAL: (60, 170, 60),
    State.WARNING: (0, 170, 255),
    State.ALARM: (0, 0, 230),
    State.NO_DATA: (160, 160, 160),
}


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


def draw(frame, pipeline, metrics, verdict, t_s):
    out = frame.copy()
    cv2.drawContours(out, [d.contour for d in pipeline.detections], -1, (0, 200, 0), 1)
    for track in pipeline.tracker.tracks:
        if track.missed:
            continue
        pts = np.array([(x, y) for _, x, y in track.points[-TRAIL_POINTS:]], dtype=np.int32)
        cv2.polylines(out, [pts], False, (255, 140, 0), 1)
    hud = f"t={t_s:6.1f}s  n={len(pipeline.detections)}"
    if metrics is not None and not math.isnan(metrics.speed):
        hud += f"  speed={metrics.speed:.2f} {pipeline.unit}/s  active={metrics.active_fraction:.0%}"
    cv2.rectangle(out, (0, 0), (out.shape[1], 22), (0, 0, 0), -1)
    cv2.putText(out, hud, (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    if verdict is not None:
        label = verdict.state.value + (f"  {verdict.reason}" if verdict.reason else "")
        cv2.rectangle(out, (0, out.shape[0] - 22), (out.shape[1], out.shape[0]), STATE_COLOURS[verdict.state], -1)
        cv2.putText(out, label, (6, out.shape[0] - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("video", type=Path)
    p.add_argument("--background", type=Path, help="video of the empty cell (strongly recommended)")
    p.add_argument("--mm-per-px", type=float, help="scale at the video's original resolution (see calibrate.py)")
    p.add_argument("--out", type=Path, help="output folder (default: next to the video)")
    p.add_argument("--window", type=float, default=10.0, help="metrics window length, s (default 10)")
    p.add_argument("--learn", type=int, default=30,
                   help="clean-water windows the detector learns from before judging (default 30)")
    p.add_argument("--threshold", type=int, default=40, help="darkness threshold, grey levels (default 40)")
    p.add_argument("--min-area", type=int, default=15, help="smallest animal, px (default 15)")
    p.add_argument("--max-area", type=int, default=5000, help="largest animal, px (default 5000)")
    p.add_argument("--light", action="store_true", help="animals are lighter than the background (front light)")
    p.add_argument("--roi", type=lambda s: tuple(float(v) for v in s.split(",")), metavar="X0,Y0,X1,Y1",
                   help="only look inside this box, as fractions of the frame (e.g. 0,0.3,1,1)")
    p.add_argument("--max-speed", type=float, default=40.0,
                   help="fastest plausible swimming, mm/s, used to link tracks (default 40)")
    p.add_argument("--active-threshold", type=float,
                   help="speed above which an animal counts as active (default 1 mm/s, or 20 px/s uncalibrated)")
    p.add_argument("--width", type=int, help="resize frames to this width before processing")
    p.add_argument("--fps", type=float, help="override the frame rate stored in the video")
    p.add_argument("--max-frames", type=int, help="stop after this many frames")
    p.add_argument("--speed-interval", type=float, default=0.0,
                   help="measure speed over chords of this many seconds instead of frame to frame (0 = off)")
    p.add_argument("--every", type=int, default=1,
                   help="process only every Nth frame, to see how the frame rate changes the speeds")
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

    if not args.mm_per_px:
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

    pipeline = Pipeline(background, PipelineConfig(
        mm_per_px=args.mm_per_px * orig_w / width if args.mm_per_px else None,
        window_s=args.window,
        threshold=args.threshold,
        polarity="light" if args.light else "dark",
        roi=args.roi,
        min_area_px=args.min_area,
        max_area_px=args.max_area,
        max_speed_mm_s=args.max_speed,
        active_threshold=args.active_threshold,
        max_missed=max(2, round(fps / 6)),
        speed_interval_s=args.speed_interval,
    ))
    detector = AnomalyDetector(AnomalyConfig(learn_windows=args.learn))

    out_dir = args.out or args.video.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / f"{args.video.stem}_metrics.csv"
    writer = None
    if args.annotate:
        video_path = out_dir / f"{args.video.stem}_annotated.mp4"
        writer = cv2.VideoWriter(str(video_path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))

    rows, last_metrics, last_verdict = [], None, None

    def record(metrics):
        nonlocal last_metrics, last_verdict
        verdict = detector.update(metrics)
        rows.append((metrics, verdict))
        last_metrics, last_verdict = metrics, verdict
        if verdict.state != (rows[-2][1].state if len(rows) > 1 else None):
            print(f"  {metrics.t_end_s:7.1f} s  {verdict.state.value}"
                  + (f"  ({verdict.reason}, score {verdict.score:.1f})" if verdict.reason else ""))

    frame_idx, frame = 0, first
    started = time.perf_counter()
    while True:
        t_s = frame_idx / fps
        result = pipeline.process(t_s, frame) if frame_idx % max(1, args.every) == 0 else None
        if result:
            record(result)
        if writer or args.show:
            annotated = draw(frame, pipeline, last_metrics, last_verdict, t_s)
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

    tail = pipeline.flush((frame_idx - 1) / fps)
    if tail:
        record(tail)
    cap.release()
    if writer:
        writer.release()
    if args.show:
        cv2.destroyAllWindows()

    speed_col = f"speed_{pipeline.unit}_s"
    with open(csv_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["window", "t_start_s", "t_end_s", "n_detected", "n_tracks", speed_col, "active_fraction",
                    "mean_y", "state", "score", "reason"])
        for i, (r, v) in enumerate(rows):
            w.writerow([i, f"{r.t_start_s:.2f}", f"{r.t_end_s:.2f}", r.n_detected, r.n_tracks,
                        f"{r.speed:.3f}", f"{r.active_fraction:.3f}", f"{r.mean_y:.3f}",
                        v.state.value, f"{v.score:.2f}", v.reason])

    speeds = [r.speed for r, _ in rows if not math.isnan(r.speed)]
    print(f"{frame_idx} frames at {width}x{height}, processed at {frame_idx / elapsed:.1f} FPS")
    print(f"{len(rows)} windows of {args.window:g} s -> {csv_path}")
    if speeds:
        print(f"median speed {np.median(speeds):.2f} {pipeline.unit}/s, "
              f"median active fraction {np.nanmedian([r.active_fraction for r, _ in rows]):.0%}")
    alarm = next((r for r, v in rows if v.state == State.ALARM), None)
    print(f"first ALARM at {alarm.t_end_s:.1f} s" if alarm else "no ALARM")
    if writer:
        print(f"annotated video -> {video_path}")
    return rows


if __name__ == "__main__":
    main()
