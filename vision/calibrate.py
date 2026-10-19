"""Measure the video scale (mm per pixel) from the ruler or graph paper in the frame.

Opens the first frame. Click two points a known distance apart on the scale,
then press any key. Prints the value to pass to replay.py --mm-per-px.

    python vision/calibrate.py data/2026-10-24_normal_az_01.mp4 --mm 10
"""

import argparse
import math
import sys

import cv2


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("video")
    p.add_argument("--mm", type=float, required=True, help="real distance between the two clicked points, mm")
    p.add_argument("--frame", type=int, default=0, help="frame number to use (default 0)")
    args = p.parse_args()

    cap = cv2.VideoCapture(args.video)
    cap.set(cv2.CAP_PROP_POS_FRAMES, args.frame)
    ok, frame = cap.read()
    cap.release()
    if not ok:
        sys.exit(f"cannot read frame {args.frame} of {args.video}")

    points = []
    title = "Click two points on the scale, then press any key"

    def on_click(event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN and len(points) < 2:
            points.append((x, y))
            cv2.circle(frame, (x, y), 4, (0, 0, 255), -1)
            if len(points) == 2:
                cv2.line(frame, points[0], points[1], (0, 0, 255), 1)
            cv2.imshow(title, frame)

    # WINDOW_NORMAL shows the frame at full resolution coordinates even if the window is scaled.
    cv2.namedWindow(title, cv2.WINDOW_NORMAL)
    cv2.setMouseCallback(title, on_click)
    cv2.imshow(title, frame)
    while len(points) < 2:
        if cv2.waitKey(50) != -1 and len(points) < 2:
            sys.exit("cancelled before two points were clicked")
    cv2.waitKey(0)
    cv2.destroyAllWindows()

    px = math.dist(points[0], points[1])
    if px == 0:
        sys.exit("the two points are the same")
    mm_per_px = args.mm / px
    print(f"{px:.1f} px = {args.mm:g} mm")
    print(f"--mm-per-px {mm_per_px:.5f}")


if __name__ == "__main__":
    main()
