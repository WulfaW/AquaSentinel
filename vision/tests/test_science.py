"""Scientific checks of the measurement chain: frame timing, repeated and dropped frames, still
animals under sensor noise, and what the CUSUM settings mean statistically.

Synthetic ground truth only. Nothing here is a measurement of real Daphnia; see
docs/bilim/algoritma-denetimi.md for what still needs real recordings."""

import cv2
import numpy as np
import pytest

import cusum_study
import synthetic
from aquasentinel import AnomalyConfig, AnomalyDetector, Pipeline, PipelineConfig, State, WindowMetrics
from aquasentinel.detect import Detection
from aquasentinel.metrics import MetricsWindow
from aquasentinel.track import Tracker

SIZE = (320, 240)
MM_PER_PX = 0.05


def frames(fps=30.0, seconds=6.0, **kw):
    kw = {"n_moving": 4, "n_still": 0, "speed_px_s": 60.0, "size": SIZE, "seed": 11, **kw}
    return [f for f, _ in synthetic.render(fps=fps, seconds=seconds, **kw)]


def pipeline(**kw):
    return Pipeline(synthetic.background_frame(SIZE), PipelineConfig(mm_per_px=MM_PER_PX, window_s=5.0, **kw))


def feed(p, stamped):
    return [r for t, f in stamped if (r := p.process(t, f))]


# --- frame timing ------------------------------------------------------------------------------

def test_repeated_frames_do_not_look_like_immobility():
    """A stream that repeats its last picture for 0.8 s (shorter than max_frame_gap_s, so the window
    is kept) must not drag the speed down: without the guard every animal gets speed 0 for those
    frames."""
    fs = frames()
    stamped = []
    for i, f in enumerate(fs):
        t = i / 30.0
        stamped.append((t, fs[45] if 45 <= i < 69 else f))  # 1.5 s to 2.3 s repeat one picture
    guarded = pipeline()
    r_guarded = feed(guarded, stamped)
    unguarded = feed(pipeline(skip_repeated_frames=False), stamped)
    truth = 60.0 * MM_PER_PX
    assert guarded.skipped_repeats == 23 and guarded.gaps == 0
    assert r_guarded[0].speed == pytest.approx(truth, rel=0.1)
    # Without the guard: zeros pull the speed down and the jump after the freeze breaks the tracks.
    assert unguarded[0].speed < 0.95 * truth and unguarded[0].n_tracks > r_guarded[0].n_tracks == 4


def test_irregular_frame_rate_keeps_speed():
    """Speeds use timestamps, so dropping 40% of frames at random changes nothing systematic."""
    rng = np.random.default_rng(3)
    fs = frames(seconds=11.0)
    kept = [(i / 30.0, f) for i, f in enumerate(fs) if i == 0 or rng.random() > 0.4]
    full = feed(pipeline(), [(i / 30.0, f) for i, f in enumerate(fs)])
    sparse = feed(pipeline(), kept)
    for a, b in zip(full, sparse):
        assert b.speed == pytest.approx(a.speed, rel=0.05)
        assert b.n_frames < a.n_frames


def test_gap_in_frames_ends_tracks_and_window():
    fs = frames(seconds=12.0)
    stamped = [(i / 30.0 + (3.0 if i >= 60 else 0.0), f) for i, f in enumerate(fs)]  # 3 s stall at 2 s
    p = pipeline()
    results = feed(p, stamped)
    assert p.gaps == 1
    # The window in progress at the stall was dropped: the first one starts after it.
    assert results and results[0].t_start_s >= 2.0 + 3.0
    assert all(r.max_gap_s < 0.1 for r in results)
    assert all(r.speed == pytest.approx(60.0 * MM_PER_PX, rel=0.1) for r in results)


def test_window_reports_horizontal_position():
    r = feed(pipeline(), [(i / 30.0, f) for i, f in enumerate(frames())])[0]
    assert 0.0 < r.mean_x < 1.0


def test_out_of_order_timestamps_are_skipped():
    fs = frames(seconds=1.0)
    p = pipeline()
    p.process(0.5, fs[0])
    assert p.process(0.4, fs[1]) is None and p.process(0.5, fs[2]) is None
    assert p.skipped_out_of_order == 2


def test_window_reports_frame_coverage():
    w = MetricsWindow(window_s=1.0, frame_height=100)
    for t in (0.0, 0.1, 0.2, 0.8, 1.0):
        out = w.add(t, [], [])
    assert out.n_frames == 5 and out.max_gap_s == pytest.approx(0.6)


# --- still animals under realistic noise --------------------------------------------------------

def test_still_small_animals_stay_inactive_with_noise_and_jpeg():
    """At the board's estimated scale (0.25 mm/px, active above 1 mm/s = 4 px/s) a still animal
    must not read as active from sensor noise and MJPEG compression alone. Synthetic only: real
    animals also twitch, so this must be repeated on a recording of anaesthetised/dead animals."""
    size = (320, 240)
    base = synthetic.background_frame(size)
    rng = np.random.default_rng(5)
    spots = [(60, 60), (160, 120), (250, 70), (90, 190)]
    p = Pipeline(base, PipelineConfig(mm_per_px=0.25, window_s=5.0, min_area_px=8))
    results = []
    for i in range(int(10.5 * 15)):
        f = base.astype(np.float32)
        for x, y in spots:
            cv2.ellipse(f, (x * 16, y * 16), (4 * 16, 40), 30, 0, 360, 70, -1, lineType=cv2.LINE_AA, shift=4)
        g = np.clip(f + rng.normal(0, 8, f.shape), 0, 255).astype(np.uint8)
        g = cv2.imdecode(cv2.imencode(".jpg", g, [cv2.IMWRITE_JPEG_QUALITY, 70])[1], cv2.IMREAD_GRAYSCALE)
        if r := p.process(i / 15.0, cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)):
            results.append(r)
    assert results
    for r in results:
        assert r.n_detected == 4
        assert r.active_fraction == 0.0 and r.speed < 0.5


# --- speed estimator ----------------------------------------------------------------------------

def _jittered_speed(fps, interval, jitter=0.3, true_speed=20.0, seconds=10.5):
    rng = np.random.default_rng(0)
    tr = Tracker(900.0, speed_interval_s=interval)
    w = MetricsWindow(10.0, 600)
    out = None
    for i in range(int(seconds * fps)):
        t = i / fps
        dets = [Detection(50 + 200 * k + true_speed * t + rng.normal(0, jitter), 300 + rng.normal(0, jitter), 30, None)
                for k in range(3)]
        out = w.add(t, dets, tr.update(t, dets)) or out
    return out.speed


def test_frame_to_frame_speed_rises_with_frame_rate_under_jitter():
    """Characterisation of the current estimator: 0.3 px of centroid jitter adds a bias that grows
    with FPS (why speed should be compared at a steady frame rate)."""
    assert _jittered_speed(30, 0.0) > 1.15 * _jittered_speed(10, 0.0)


def test_chord_speed_is_nearly_frame_rate_independent():
    s10, s30 = _jittered_speed(10, 0.5), _jittered_speed(30, 0.5)
    assert s10 == pytest.approx(20.0, rel=0.03) and s30 == pytest.approx(20.0, rel=0.03)


def test_chord_speed_of_a_still_point_is_near_zero():
    assert _jittered_speed(15, 0.5, true_speed=0.0) < 1.5
    assert _jittered_speed(15, 0.0, true_speed=0.0) > 4.0  # frame to frame: ~6 px/s from jitter alone


# --- detector input quality ---------------------------------------------------------------------

def _learned_detector(**kw):
    det = AnomalyDetector(AnomalyConfig(learn_windows=10, **kw))
    rng = np.random.default_rng(1)
    for i in range(10):
        det.update(WindowMetrics(i * 10.0, i * 10.0 + 10, 10, 10, 3 + rng.normal(0, 0.1), 0.8, 0.5, 150, 0.1))
    return det


def test_sparse_frames_are_not_judged():
    det = _learned_detector()
    slow = WindowMetrics(200, 210, 10, 10, 0.5, 0.1, 0.5, n_frames=30, max_gap_s=0.5)  # 3 FPS
    holed = WindowMetrics(210, 220, 10, 10, 0.5, 0.1, 0.5, n_frames=120, max_gap_s=2.5)
    for m in (slow, holed):
        a = det.update(m)
        assert a.state == State.NO_DATA and a.reason == "camera frames too sparse"
    assert det.update(WindowMetrics(220, 230, 10, 10, 0.5, 0.1, 0.5)).state != State.NO_DATA  # 0 = unknown


# --- CUSUM statistics ---------------------------------------------------------------------------

def test_cusum_detection_delay_matches_design():
    # k = 1 is tuned for a 2 SD shift: about 7 windows (70 s) to ALARM, fewer for larger shifts.
    assert cusum_study.detection_delay(0.0, 0.7, 1.0, 7.0, 2.0, n_rep=400) <= 8
    assert cusum_study.detection_delay(0.0, 0.7, 1.0, 7.0, 3.0, n_rep=400) <= 5
    # A 1 SD shift is near the slack and takes far longer.
    assert cusum_study.detection_delay(0.0, 0.7, 1.0, 7.0, 1.0, n_rep=400) > 25


def test_correlated_windows_multiply_false_warnings():
    iid = cusum_study.false_alarm_rate(0.0, 0.7, 1.0, 4.0, 4000, 100)
    ar = cusum_study.false_alarm_rate(0.5, 0.7, 1.0, 4.0, 4000, 100)
    assert ar > 10 * iid


def test_real_detector_catches_a_30_percent_speed_drop():
    rng = np.random.default_rng(4)
    det = AnomalyDetector(AnomalyConfig(learn_windows=180))
    clean = cusum_study.clean_windows(rng, 400, phi=0.0, rho=0.7)
    states = []
    for i, m in enumerate(clean):
        if i >= 300:  # pollutant: speed and activity drop 30%
            m = WindowMetrics(m.t_start_s, m.t_end_s, m.n_detected, m.n_tracks, m.speed * 0.7,
                              m.active_fraction * 0.7, m.mean_y)
        states.append(det.update(m).state)
    first_alarm = states.index(State.ALARM)
    assert 300 <= first_alarm <= 305
