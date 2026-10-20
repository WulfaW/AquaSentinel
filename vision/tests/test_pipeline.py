"""Pipeline checks against synthetic videos with known ground truth."""

import csv
import math

import pytest

import replay
import synthetic
from aquasentinel import AnomalyConfig, AnomalyDetector, Detector, Pipeline, PipelineConfig, State

FPS = 30.0
SIZE = (640, 480)
MM_PER_PX = 0.05


def run(frames, window_s=5.0, size=SIZE, fps=FPS):
    pipeline = Pipeline(synthetic.background_frame(size), PipelineConfig(mm_per_px=MM_PER_PX, window_s=window_s))
    results, counts = [], []
    for i, (frame, _) in enumerate(frames):
        result = pipeline.process(i / fps, frame)
        counts.append(len(pipeline.detections))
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


def test_simulated_pollutant_raises_alarm_only_after_exposure():
    # 3.5 min at 320x240, 15 FPS. Clean water for 2 min (the first 50 s are learning),
    # then swimming slows to 30% over 40 s and half the swimmers stop.
    size, fps, toxic_at = (320, 240), 15.0, 120.0
    frames = synthetic.render(n_moving=10, n_still=0, speed_px_s=40.0, fps=fps, seconds=210, size=size,
                              speed_jitter=0.2, toxic_at_s=toxic_at, toxic_ramp_s=40.0, seed=7)
    results, _ = run(frames, window_s=5.0, size=size, fps=fps)
    detector = AnomalyDetector(AnomalyConfig(learn_windows=10))
    verdicts = [(r, detector.update(r)) for r in results]

    before = [v.state for r, v in verdicts if r.t_end_s <= toxic_at]
    assert State.ALARM not in before and State.WARNING not in before
    alarm = next(r for r, v in verdicts if v.state == State.ALARM)
    assert toxic_at < alarm.t_end_s <= toxic_at + 40
