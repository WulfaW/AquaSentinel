"""Synthetic Daphnia videos with known ground truth.

Dark ellipses swim on a bright, slightly noisy background: some at a fixed
speed, some completely still. Used by the tests, and handy for trying the
pipeline before real recordings exist.

    python vision/synthetic.py data/synthetic.mp4 --empty data/synthetic_empty.mp4
"""

import argparse
import math
from dataclasses import dataclass

import cv2
import numpy as np

BACKGROUND_LEVEL = 215
ANIMAL_LEVEL = 70


@dataclass
class Animal:
    x: float
    y: float
    heading: float
    moving: bool
    speed: float = 0.0  # px/s
    stop_at: float | None = None  # time (s) a toxic exposure immobilises this animal


def background_frame(size=(640, 480), seed=0) -> np.ndarray:
    """Empty cell: bright, with a gentle vignette like a real backlight."""
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot((xx - w / 2) / w, (yy - h / 2) / h)
    frame = BACKGROUND_LEVEL - 25 * r**2
    return np.clip(frame, 0, 255).astype(np.uint8)


def render(
    n_moving=6,
    n_still=2,
    speed_px_s=60.0,
    fps=30.0,
    seconds=10.0,
    size=(640, 480),
    noise=4.0,
    brightness_step_at_s=None,
    brightness_factor=0.85,
    seed=0,
    speed_jitter=0.0,
    toxic_at_s=None,
    toxic_ramp_s=60.0,
    toxic_speed_factor=0.3,
    toxic_immobile_fraction=0.5,
):
    """Yield (frame_bgr, animals) for each frame. Moving animals swim at
    speed_px_s (each scaled by 1 + N(0, speed_jitter)) and turn smoothly,
    bouncing off the walls.

    toxic_at_s simulates a pollutant: from then on, over toxic_ramp_s seconds,
    swimming slows to toxic_speed_factor of normal, and toxic_immobile_fraction
    of the swimmers stop completely at random times within the ramp."""
    rng = np.random.default_rng(seed)
    w, h = size
    margin = 30
    animals = []
    while len(animals) < n_moving + n_still:
        # Start animals apart so the first frame has no merged silhouettes.
        x, y = rng.uniform(margin, w - margin), rng.uniform(margin, h - margin)
        if all(math.hypot(x - a.x, y - a.y) > 30 for a in animals):
            animals.append(Animal(x, y, rng.uniform(0, 2 * math.pi), moving=len(animals) < n_moving))
    for a in animals:
        if a.moving:
            a.speed = speed_px_s * (max(0.2, 1 + rng.normal(0, speed_jitter)) if speed_jitter else 1.0)
            if toxic_at_s is not None and rng.random() < toxic_immobile_fraction:
                a.stop_at = toxic_at_s + rng.uniform(0, toxic_ramp_s)
    base = background_frame(size).astype(np.float32)

    for i in range(round(seconds * fps)):
        frame = base.copy()
        for a in animals:
            # Fixed-point coordinates (shift=4 → 1/16 px) so motion is sub-pixel smooth.
            cv2.ellipse(
                frame,
                (round(a.x * 16), round(a.y * 16)),
                (7 * 16, 4 * 16),
                math.degrees(a.heading),
                0,
                360,
                ANIMAL_LEVEL,
                -1,
                lineType=cv2.LINE_AA,
                shift=4,
            )
        if brightness_step_at_s is not None and i / fps >= brightness_step_at_s:
            frame *= brightness_factor
        frame += rng.normal(0, noise, frame.shape)
        gray = np.clip(frame, 0, 255).astype(np.uint8)
        yield cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR), [Animal(**vars(a)) for a in animals]

        t = i / fps
        factor = 1.0
        if toxic_at_s is not None and t >= toxic_at_s:
            progress = min(1.0, (t - toxic_at_s) / toxic_ramp_s)
            factor = 1 - (1 - toxic_speed_factor) * progress
        for a in animals:
            if not a.moving or (a.stop_at is not None and t >= a.stop_at):
                continue
            step = a.speed * factor / fps
            a.heading += rng.normal(0, 0.08)
            nx, ny = a.x + step * math.cos(a.heading), a.y + step * math.sin(a.heading)
            if not margin <= nx <= w - margin:
                a.heading = math.pi - a.heading
            if not margin <= ny <= h - margin:
                a.heading = -a.heading
            a.x += step * math.cos(a.heading)
            a.y += step * math.sin(a.heading)


def write_video(path, frames, fps, size):
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, size)
    if not writer.isOpened():
        raise RuntimeError(f"cannot open video writer for {path}")
    for frame in frames:
        writer.write(frame)
    writer.release()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("out", help="output video (.mp4)")
    p.add_argument("--empty", help="also write a video of the empty cell (for --background)")
    p.add_argument("--moving", type=int, default=6)
    p.add_argument("--still", type=int, default=2)
    p.add_argument("--speed", type=float, default=60.0, help="swimming speed, px/s")
    p.add_argument("--seconds", type=float, default=30.0)
    p.add_argument("--fps", type=float, default=30.0)
    p.add_argument("--brightness-step", type=float, help="dim the light at this time (s)")
    p.add_argument("--speed-jitter", type=float, default=0.2, help="per-animal speed spread (default 0.2)")
    p.add_argument("--toxic-at", type=float, help="simulate a pollutant from this time (s)")
    p.add_argument("--toxic-ramp", type=float, default=60.0, help="seconds for the effect to build (default 60)")
    p.add_argument("--toxic-speed", type=float, default=0.3, help="final speed factor (default 0.3)")
    p.add_argument("--toxic-immobile", type=float, default=0.5,
                   help="fraction of swimmers that stop (default 0.5)")
    args = p.parse_args()

    size = (640, 480)
    frames = render(
        args.moving, args.still, args.speed, args.fps, args.seconds, size,
        brightness_step_at_s=args.brightness_step,
        speed_jitter=args.speed_jitter,
        toxic_at_s=args.toxic_at,
        toxic_ramp_s=args.toxic_ramp,
        toxic_speed_factor=args.toxic_speed,
        toxic_immobile_fraction=args.toxic_immobile,
    )
    write_video(args.out, (f for f, _ in frames), args.fps, size)
    print(f"wrote {args.out}")
    if args.empty:
        empty = render(0, 0, fps=args.fps, seconds=2, size=size, seed=1)
        write_video(args.empty, (f for f, _ in empty), args.fps, size)
        print(f"wrote {args.empty}")


if __name__ == "__main__":
    main()
