"""Anomaly detector behaviour on generated metric sequences."""

import math

import numpy as np

from aquasentinel import AnomalyConfig, AnomalyDetector, State, WindowMetrics

WINDOW_S = 10.0


def window(i, speed, active=0.8, n_tracks=10):
    return WindowMetrics(i * WINDOW_S, (i + 1) * WINDOW_S, n_tracks, n_tracks, speed, active, 0.5)


def series(n, rng, speed=3.0, speed_sd=0.15, active=0.8, active_sd=0.04):
    return [(speed + rng.normal(0, speed_sd), float(np.clip(active + rng.normal(0, active_sd), 0, 1)))
            for _ in range(n)]


def run(detector, values, start=0):
    return [detector.update(window(start + i, s, a)) for i, (s, a) in enumerate(values)]


def first(states, wanted):
    return next((i for i, s in enumerate(states) if s.state == wanted), None)


def test_learning_then_normal():
    rng = np.random.default_rng(0)
    d = AnomalyDetector(AnomalyConfig(learn_windows=30))
    out = run(d, series(60, rng))
    assert all(a.state == State.LEARNING for a in out[:30])
    assert all(a.state in (State.NORMAL, State.WARNING) for a in out[30:])


def test_no_false_alarm_on_clean_water():
    # Five independent 24 h runs of 10 s windows of pure noise: no alarms.
    for seed in range(5):
        rng = np.random.default_rng(100 + seed)
        d = AnomalyDetector()
        out = run(d, series(8640, rng))
        assert first(out, State.ALARM) is None, f"false alarm with seed {100 + seed}"


def test_sudden_drop_alarms_within_a_minute():
    rng = np.random.default_rng(2)
    d = AnomalyDetector()
    run(d, series(60, rng))
    out = run(d, series(30, rng, speed=2.1, active=0.55), start=60)  # 30% slower, fewer active
    assert first(out, State.ALARM) is not None and first(out, State.ALARM) <= 6


def test_slow_decline_is_not_absorbed_into_the_baseline():
    rng = np.random.default_rng(3)
    d = AnomalyDetector()
    run(d, series(60, rng))
    # Speed falls 1% per window: 30% lower after 5 minutes.
    values = [(3.0 * (1 - 0.01 * i) + rng.normal(0, 0.15), 0.8 + rng.normal(0, 0.04)) for i in range(60)]
    out = run(d, values, start=60)
    alarm_at = first(out, State.ALARM)
    assert alarm_at is not None and alarm_at <= 25
    assert first(out, State.WARNING) < alarm_at


def test_hyperactivity_also_alarms():
    rng = np.random.default_rng(4)
    d = AnomalyDetector()
    run(d, series(60, rng))
    out = run(d, series(20, rng, speed=4.2), start=60)
    alarm_at = first(out, State.ALARM)
    assert alarm_at is not None
    assert out[alarm_at].reason == "speed up"


def test_alarm_latches_until_reset():
    rng = np.random.default_rng(5)
    d = AnomalyDetector()
    run(d, series(60, rng))
    run(d, series(10, rng, speed=1.5), start=60)
    out = run(d, series(20, rng), start=70)  # water is clean again
    assert all(a.state == State.ALARM for a in out)
    d.reset()
    out = run(d, series(20, rng), start=90)
    assert first(out, State.ALARM) is None


def test_too_few_animals_is_no_data_not_alarm():
    rng = np.random.default_rng(6)
    d = AnomalyDetector()
    run(d, series(60, rng))
    a = d.update(window(60, 3.0, n_tracks=1))
    assert a.state == State.NO_DATA
    a = d.update(WindowMetrics(610, 620, 8, 8, math.nan, math.nan, 0.5))
    assert a.state == State.NO_DATA
