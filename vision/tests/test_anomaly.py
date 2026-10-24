"""Anomaly detector behaviour on generated metric sequences."""

import math

import numpy as np
import pytest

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


# --- temperature compensation -------------------------------------------------------

def warming_room(rng, q10=2.0):
    """1 h at 20 °C, then the water warms 3 °C over 20 min and stays warm for 1 h.
    Healthy animals speed up with temperature (Q10), nothing else changes."""
    temps = [20.0] * 360 + list(np.linspace(20, 23, 120)) + [23.0] * 360
    speeds = [3.0 * q10 ** ((t - 20) / 10) * (1 + rng.normal(0, 0.04)) for t in temps]
    return temps, speeds


def run_with_temp(detector, temps, speeds, active=0.8):
    return [detector.update(window(i, s, active), temp_c=t) for i, (t, s) in enumerate(zip(temps, speeds))]


def test_warming_water_alarms_without_compensation():
    temps, speeds = warming_room(np.random.default_rng(7))
    out = run_with_temp(AnomalyDetector(), temps, speeds)
    alarm_at = first(out, State.ALARM)
    assert alarm_at is not None and out[alarm_at].reason == "speed up"


def test_compensation_removes_the_temperature_effect():
    temps, speeds = warming_room(np.random.default_rng(7))
    d = AnomalyDetector(AnomalyConfig(q10=2.0))
    out = run_with_temp(d, temps, speeds)
    assert first(out, State.ALARM) is None
    assert max(a.score for a in out) < 4


def test_compensation_still_catches_a_real_slowdown_in_warm_water():
    rng = np.random.default_rng(8)
    d = AnomalyDetector(AnomalyConfig(q10=2.0))
    warm = 3.0 * 2.0 ** 0.4  # healthy speed at 24 °C
    run_with_temp(d, [24.0] * 60, [warm * (1 + rng.normal(0, 0.04)) for _ in range(60)])
    out = run_with_temp(d, [24.0] * 30, [0.7 * warm * (1 + rng.normal(0, 0.04)) for _ in range(30)])
    alarm_at = first(out, State.ALARM)
    assert alarm_at is not None and alarm_at <= 6 and out[alarm_at].reason == "speed down"


def test_missing_temperature_keeps_the_last_reading():
    d = AnomalyDetector(AnomalyConfig(q10=2.0))
    assert d.temperature_factor() == 1.0  # nothing seen yet: raw speed
    d.update(window(0, 3.0), temp_c=30.0)
    assert d.temperature_factor() == pytest.approx(0.5)
    d.update(window(1, 3.0), temp_c=None)
    d.update(window(2, 3.0), temp_c=float("nan"))
    assert d.temperature_factor() == pytest.approx(0.5)


def test_compensation_off_ignores_temperature():
    d = AnomalyDetector()
    d.update(window(0, 3.0), temp_c=30.0)
    assert d.temperature_factor() == 1.0
