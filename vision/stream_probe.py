"""Measure a camera stream the way the board reads it: real frame rate, gaps, drops, reconnects.

    python vision/stream_probe.py http://192.168.x.x:4747/video --seconds 300          # DroidCam
    python vision/stream_probe.py http://192.168.x.x:81/stream --seconds 300 --csv esp32.csv
    python vision/stream_probe.py http://.../video --seconds 60 --latency latency/      # delay, see below

Uses the app's own StreamCamera (background reader, newest frame only, reconnects), so the numbers
match what app/python/main.py gets. Every --report seconds it prints the camera's frame rate, the
time between frames (median, 95th percentile, longest), frames skipped because nobody asked for them,
frozen frames (byte-identical to the previous one) and reconnects. --csv keeps one row per report.
Close DroidCam everywhere else first: it serves one client at a time.

Camera-to-computer delay (--latency DIR): the probe shows a large millisecond clock in a window;
point the camera at it. Every 2 s it saves the newest camera frame as DIR/<arrival ms>.jpg. The
delay is the arrival time in the file name minus the clock reading visible in the picture (read it
by eye). Run the probe on the computer whose screen the camera sees, so both times come from the
same clock. Needs a display (not opencv-python-headless).

Use the results to set stream_min_fps and stream_max_gap_s in config.json (see
app/python/aquasentinel/streamhealth.py), and as evidence for the camera choice (#51).
"""

import argparse
import csv
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app" / "python"))

from aquasentinel.streamcam import StreamCamera  # noqa: E402


def clock_image(ms: int) -> np.ndarray:
    import cv2

    img = np.full((220, 900), 255, np.uint8)
    cv2.putText(img, f"{ms % 1_000_000:06d}", (30, 170), cv2.FONT_HERSHEY_SIMPLEX, 5, 0, 12, cv2.LINE_AA)
    return img


def probe(url, seconds, report_s, width=None, csv_path=None, latency_dir=None, out=print, camera=None):
    camera = camera or StreamCamera(url, width)
    camera.start()
    rows, last_stamp, frozen, used, errors = [], None, 0, 0, set()
    start = last_report = last_save = time.monotonic()
    prev = camera.stats()
    if latency_dir:
        import cv2

        Path(latency_dir).mkdir(parents=True, exist_ok=True)
    try:
        while (now := time.monotonic()) - start < seconds:
            if latency_dir:
                cv2.imshow("stream_probe clock", clock_image(round(time.time() * 1000)))
                cv2.waitKey(1)
            try:
                frame = camera.capture()
            except RuntimeError as err:
                if str(err) not in errors:
                    out(f"  {err}")
                errors.add(str(err))
                frame = None
            if frame is not None:
                used += 1
                stamp = hash(frame[::4, ::4].tobytes())
                frozen += stamp == last_stamp
                last_stamp = stamp
                if latency_dir and now - last_save >= 2.0:
                    last_save = now
                    arrival_ms = round((time.time() - (time.monotonic() - camera.frame_time)) * 1000)
                    cv2.imwrite(str(Path(latency_dir) / f"{arrival_ms % 1_000_000:06d}.jpg"), frame)
            if now - last_report >= report_s:
                stats = camera.stats()
                row = {
                    "t_s": round(now - start, 1),
                    "connected": stats["connected"],
                    "source_fps": round(stats.get("source_fps", 0.0), 2),
                    "interval_p50_ms": round(1000 * stats.get("interval_p50_s", float("nan")), 1),
                    "interval_p95_ms": round(1000 * stats.get("interval_p95_s", float("nan")), 1),
                    "interval_max_ms": round(1000 * stats.get("interval_max_s", float("nan")), 1),
                    "received": stats["received"] - prev["received"],
                    "skipped": stats["skipped"] - prev["skipped"],
                    "frozen": frozen,
                    "reconnects": stats["connects"] - prev["connects"],
                }
                rows.append(row)
                out("  ".join(f"{k}={v}" for k, v in row.items()))
                prev, frozen, last_report = stats, 0, now
    finally:
        camera.close()
    total = camera.stats()
    summary = (f"{seconds:g} s: {total['received']} frames received ({total['received'] / seconds:.1f} FPS), "
               f"{total['connects']} connection(s), longest recent gap {1000 * total.get('interval_max_s', 0):.0f} ms")
    out(summary)
    if csv_path and rows:
        with open(csv_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    return rows, total


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("url")
    parser.add_argument("--seconds", type=float, default=120)
    parser.add_argument("--report", type=float, default=10, help="seconds between report lines")
    parser.add_argument("--width", type=int, default=None, help="shrink frames like the app (resolution width)")
    parser.add_argument("--csv", help="write one row per report to this file")
    parser.add_argument("--latency", metavar="DIR", help="show a clock and save frames to measure the delay")
    args = parser.parse_args()
    probe(args.url, args.seconds, args.report, args.width, args.csv, args.latency)


if __name__ == "__main__":
    main()
