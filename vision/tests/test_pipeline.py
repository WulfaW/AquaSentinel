"""Pipeline checks against synthetic videos with known ground truth."""

import csv
import math

import pytest

import replay
import synthetic
from aquasentinel import Detector, MetricsWindow, Tracker

FPS = 30.0
SIZE = (640, 480)
MM_PER_PX = 0.05


def run(frames, window_s=5.0):
    detector = Detector(synthetic.background_frame(SIZE))
    tracker = Tracker(max_jump_px=40 / FPS / MM_PER_PX)
    window = MetricsWindow(FPS, window_s, SIZE[1], MM_PER_PX, active_threshold=1.0)
    results, counts = [], []
    for i, (frame, _) in enumerate(frames):
        detections = detector.detect(frame)
        counts.append(len(detections))
        result = window.add(i, detections, tracker.update(i, detections))
        if result:
            results.append(result)
    return results, counts


def test_detects_every_animal_including_still_ones():
    frame, animals = next(synthetic.render(n_moving=5, n_still=3, seed=3))
    detections = Detector(synthetic.background_frame(SIZE)).detect(frame)
    assert len(detections) == len(animals)
    for a in animals:
        nearest = min(math.hypot(d.x - a.x, d.y - a.y) for d in detections)
        assert nearest < 1.5


@pytest.mark.parametrize("speed_px_s", [30.0, 60.0, 120.0])
def test_speed_matches_ground_truth(speed_px_s):
    results, _ = run(synthetic.render(n_moving=6, n_still=0, speed_px_s=speed_px_s, seconds=10, seed=1))
    expected_mm_s = speed_px_s * MM_PER_PX
    for r in results:
        assert r.speed == pytest.approx(expected_mm_s, rel=0.10)
        assert r.active_fraction == pytest.approx(1.0)


def test_still_animals_count_as_inactive():
    results, _ = run(synthetic.render(n_moving=6, n_still=2, speed_px_s=60.0, seconds=10, seed=2))
    for r in results:
        assert r.n_detected == pytest.approx(8, abs=1)
        assert r.active_fraction == pytest.approx(6 / 8, abs=0.13)


def test_dimmer_light_does_not_create_false_animals():
    frames = synthetic.render(n_moving=4, n_still=2, seconds=4, brightness_step_at_s=2.0, seed=4)
    _, counts = run(frames)
    assert max(counts) <= 6
    assert min(counts) >= 5


def test_replay_cli_writes_metrics_csv(tmp_path):
    video, empty = tmp_path / "clip.mp4", tmp_path / "empty.mp4"
    synthetic.write_video(video, (f for f, _ in synthetic.render(seconds=6, seed=5)), FPS, SIZE)
    synthetic.write_video(empty, (f for f, _ in synthetic.render(0, 0, seconds=1, seed=6)), FPS, SIZE)

    rows = replay.main([str(video), "--background", str(empty), "--mm-per-px", str(MM_PER_PX),
                        "--window", "2", "--out", str(tmp_path), "--annotate"])

    assert len(rows) == 3
    with open(tmp_path / "clip_metrics.csv") as f:
        table = list(csv.DictReader(f))
    assert len(table) == 3
    assert float(table[0]["speed_mm_s"]) == pytest.approx(60 * MM_PER_PX, rel=0.15)
    assert (tmp_path / "clip_annotated.mp4").stat().st_size > 0
