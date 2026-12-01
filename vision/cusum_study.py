"""How often does the anomaly detector raise a false alarm, and how fast does it catch a real change?

A simulation study of the detector in app/python/aquasentinel/anomaly.py on synthetic window
metrics with known properties, to see what the CUSUM settings (k, h_warning, h_alarm) mean in
practice. It does not use or replace real data: thresholds are set from clean-water baseline
runs with vision/baseline_report.py.

Two parts:

1. Known baseline (the textbook case): z-scores are exact, so this isolates the effect of
   window-to-window correlation (AR(1), coefficient phi) and of the correlation between the two
   metrics (speed and active fraction) on the false-alarm rate (ARL0, windows between false
   alarms) and on the delay to detect a sustained shift (ARL1).
2. The real detector: learns its baseline from learn_windows correlated windows (median and
   MAD, with its floors) and then runs on clean data, so the error of a short baseline counts too.

    python vision/cusum_study.py                      # tables on screen
    python vision/cusum_study.py --out docs/cusum-study.md

Windows are 10 s, so 360 windows = 1 hour and 8640 = 1 day.
"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app" / "python"))

from aquasentinel import AnomalyConfig, AnomalyDetector, State, WindowMetrics  # noqa: E402

WINDOWS_PER_DAY = 8640


def correlated_noise(rng, n_rep: int, n: int, phi: float, rho: float) -> np.ndarray:
    """Standard normal noise, shape (n_rep, n, 2): AR(1) in time with coefficient phi, and the two
    metrics correlated with each other by rho. Unit variance at every step (stationary start)."""
    cov = np.array([[1.0, rho], [rho, 1.0]])
    chol = np.linalg.cholesky(cov)
    e = rng.standard_normal((n_rep, n, 2)) @ chol.T
    x = np.empty_like(e)
    x[:, 0] = e[:, 0]
    s = np.sqrt(1 - phi**2)
    for i in range(1, n):
        x[:, i] = phi * x[:, i - 1] + s * e[:, i]
    return x


def run_length_known(z: np.ndarray, k: float, h: float) -> np.ndarray:
    """Windows until the largest of the four one-sided CUSUMs (two metrics, up and down) first
    reaches h, per replicate; n + 1 where it never does. z has shape (n_rep, n, 2)."""
    n_rep, n, _ = z.shape
    up = np.zeros((n_rep, 2))
    down = np.zeros((n_rep, 2))
    hit = np.full(n_rep, n + 1)
    alive = np.ones(n_rep, bool)
    for i in range(n):
        up = np.maximum(0.0, up + z[:, i] - k)
        down = np.maximum(0.0, down - z[:, i] - k)
        now = alive & ((up.max(axis=1) >= h) | (down.max(axis=1) >= h))
        hit[now] = i + 1
        alive &= ~now
        if not alive.any():
            break
    return hit


def false_alarm_rate(phi: float, rho: float, k: float, h: float, n: int, n_rep: int, seed: int = 0) -> float:
    """False alarms per day with an exactly known baseline: replicates that alarm within n windows,
    turned into a rate (a run that alarms is restarted, so alarms per window ~ hits / exposure)."""
    rng = np.random.default_rng(seed)
    hits = run_length_known(correlated_noise(rng, n_rep, n, phi, rho), k, h)
    alarms = (hits <= n).sum()
    exposure = np.minimum(hits, n).sum()
    return alarms / exposure * WINDOWS_PER_DAY


def detection_delay(phi: float, rho: float, k: float, h: float, shift: float, n_rep: int = 2000,
                    n: int = 400, seed: int = 1, both: bool = False) -> float:
    """Median windows to reach h after a sustained shift (in baseline SDs) of speed, or of both
    metrics when both is set. Starts from zero evidence (the worst case for a fresh reset)."""
    rng = np.random.default_rng(seed)
    z = correlated_noise(rng, n_rep, n, phi, rho)
    z[:, :, 0] += shift
    if both:
        z[:, :, 1] += shift
    return float(np.median(run_length_known(z, k, h)))


def clean_windows(rng, n: int, phi: float, rho: float, speed=5.0, speed_sd=0.5, active=0.75,
                  active_sd=0.08, n_tracks=20) -> list[WindowMetrics]:
    """Window metrics with the given noise, means and spreads (defaults roughly at the scale of the
    28 Nov 2026 board run; they are an illustration, not a measured baseline)."""
    x = correlated_noise(rng, 1, n, phi, rho)[0]
    sp = speed + speed_sd * x[:, 0]
    ac = np.clip(active + active_sd * x[:, 1], 0.0, 1.0)
    return [WindowMetrics(10.0 * i, 10.0 * (i + 1), float(n_tracks), n_tracks, float(s), float(a), 0.5)
            for i, (s, a) in enumerate(zip(sp, ac))]


def real_detector_false_alarms(phi: float, rho: float, learn_windows: int, days: float, n_rep: int,
                               config: AnomalyConfig | None = None, seed: int = 2) -> dict:
    """Run the real detector (learning included) on clean correlated data. Returns how many of the
    replicates raised WARNING / ALARM within the period after learning, and the first-alarm times."""
    base = config or AnomalyConfig()
    rng = np.random.default_rng(seed)
    n = learn_windows + round(days * WINDOWS_PER_DAY)
    warned = alarmed = 0
    first = []
    for _ in range(n_rep):
        cfg = AnomalyConfig(**{**vars(base), "learn_windows": learn_windows})
        det = AnomalyDetector(cfg)
        w = a = False
        for i, m in enumerate(clean_windows(rng, n, phi, rho)):
            s = det.update(m).state
            w |= s in (State.WARNING, State.ALARM)
            if s == State.ALARM:
                a = True
                first.append(i - learn_windows)
                break
        warned += w
        alarmed += a
    return {"replicates": n_rep, "warned": warned, "alarmed": alarmed, "first_alarm_windows": first}


def tables(n_rep: int = 400, n: int = 20000) -> str:
    k, hw, ha = 1.0, 4.0, 7.0
    lines = ["# CUSUM simulation study (synthetic data, not a measurement)", "",
             "Generated by `python vision/cusum_study.py`. Settings as on the board: k = 1, "
             "warning 4, alarm 7, two metrics (speed, active fraction), each with an up and a down CUSUM. "
             "Window 10 s, so 8640 windows = 1 day.", "",
             "## 1. False alarms per day with an exactly known baseline", "",
             "phi: correlation of one window with the next (AR(1)). rho: correlation between speed and "
             "active fraction. The 28 Nov 2026 run had phi about 0.2 to 0.5 after removing the trend and "
             "rho about 0.6 to 0.8 (vision/cusum_study.py does not read that file; see docs/bilim/algoritma-denetimi.md).", "",
             "| phi | rho | warnings (h=4) / day | alarms (h=7) / day |", "|---|---|---|---|"]
    for phi in (0.0, 0.3, 0.5, 0.7):
        for rho in (0.0, 0.7):
            w = false_alarm_rate(phi, rho, k, hw, n, n_rep)
            a = false_alarm_rate(phi, rho, k, ha, n, n_rep)
            lines.append(f"| {phi:.1f} | {rho:.1f} | {w:.3g} | {a:.3g} |")
    lines += ["", "## 2. Windows to ALARM after a sustained shift (median, from zero evidence)", "",
              "Shift in baseline standard deviations, of speed only.", "",
              "| phi | 1 SD | 1.5 SD | 2 SD | 3 SD |", "|---|---|---|---|---|"]
    for phi in (0.0, 0.3, 0.5):
        cells = [detection_delay(phi, 0.7, k, ha, s) for s in (1.0, 1.5, 2.0, 3.0)]
        lines.append(f"| {phi:.1f} | " + " | ".join(f"{c:.0f}" for c in cells) + " |")
    lines += ["", "## 3. The real detector, learning included (2 days of clean data after learning)", "",
              "| phi | learn windows | replicates | any WARNING | any ALARM |", "|---|---|---|---|---|"]
    for phi in (0.0, 0.3, 0.5):
        for learn in (30, 180):
            r = real_detector_false_alarms(phi, 0.7, learn, 2.0, 20)
            lines.append(f"| {phi:.1f} | {learn} | {r['replicates']} | {r['warned']} | {r['alarmed']} |")
    return "\n".join(lines) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--out", type=Path, help="write the tables as Markdown here")
    p.add_argument("--reps", type=int, default=400)
    a = p.parse_args(argv)
    text = tables(a.reps)
    print(text)
    if a.out:
        a.out.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
