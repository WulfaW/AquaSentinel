"""Trends in a board metrics log (data/metrics.csv): per session, per 10 minutes.

Splits the file where t_end_s restarts (the app was restarted), then for each session prints
10-minute medians, the linear trend of every metric, the lag-1 autocorrelation after removing
that trend, and how speed relates to the number of animals seen. Optionally replays the windows
through the anomaly detector with another learn_windows, to see what that setting would have done.

    python vision/run_trends.py data/raw/2026-11-28_board_run1_colour_1130-1256.csv --learn 180

Descriptive only: it shows what changed, not why.
"""

import argparse
import csv
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app" / "python"))

from aquasentinel import AnomalyConfig, AnomalyDetector, State, WindowMetrics  # noqa: E402

METRICS = ("n_detected", "n_tracks", "speed", "active_fraction", "mean_y", "fps")


def _f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return math.nan


def load_sessions(path: Path) -> list[list[dict]]:
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    speed_col = next(c for c in rows[0] if c.startswith("speed_") and c.endswith("_s"))
    sessions, last = [], math.inf
    for r in rows:
        t = _f(r["t_end_s"])
        if t < last:
            sessions.append([])
        last = t
        sessions[-1].append({"wall": r.get("wall_time", ""), "t": t, "speed": _f(r[speed_col]),
                             **{m: _f(r.get(m)) for m in METRICS if m != "speed"}})
    return sessions


def trend_per_10min(t_s: np.ndarray, x: np.ndarray) -> float:
    ok = ~np.isnan(x)
    return float(np.polyfit(t_s[ok] / 600.0, x[ok], 1)[0]) if ok.sum() > 2 else math.nan


def detrended_lag1(t_s: np.ndarray, x: np.ndarray) -> float:
    ok = ~np.isnan(x)
    if ok.sum() < 10:
        return math.nan
    r = np.full(len(x), math.nan)
    r[ok] = x[ok] - np.polyval(np.polyfit(t_s[ok], x[ok], 1), t_s[ok])
    pair = ~np.isnan(r[:-1]) & ~np.isnan(r[1:])  # only windows that really follow each other
    return float(np.corrcoef(r[:-1][pair], r[1:][pair])[0, 1]) if pair.sum() > 2 else math.nan


def replay(session: list[dict], learn: int) -> list[tuple[int, str, str, float]]:
    """(window index, state, reason, score) at every state change."""
    det = AnomalyDetector(AnomalyConfig(learn_windows=learn))
    out, prev = [], None
    for i, r in enumerate(session):
        m = WindowMetrics(r["t"] - 10, r["t"], r["n_detected"], int(r["n_tracks"]), r["speed"],
                          r["active_fraction"], r["mean_y"])
        a = det.update(m)
        if a.state != prev:
            out.append((i, a.state.value, a.reason, a.score))
            prev = a.state
    return out


def report(path: Path, learn: int | None) -> str:
    lines = [f"# {path.name}"]
    for k, s in enumerate(load_sessions(path), 1):
        t = np.array([r["t"] for r in s])
        lines.append(f"\n## Session {k}: {len(s)} windows, {s[0]['wall']} to {s[-1]['wall']}\n")
        lines.append("| start | " + " | ".join(METRICS) + " |")
        lines.append("|---" * (len(METRICS) + 1) + "|")
        for b in range(0, len(s), 60):
            blk = s[b:b + 60]
            cells = [f"{np.nanmedian([r[m] for r in blk]):.3g}" for m in METRICS]
            lines.append(f"| {blk[0]['wall'][11:16]} | " + " | ".join(cells) + " |")
        lines.append("\n| metric | trend per 10 min | lag-1 autocorrelation (detrended) |\n|---|---|---|")
        for m in METRICS:
            x = np.array([r[m] for r in s])
            lines.append(f"| {m} | {trend_per_10min(t, x):+.3g} | {detrended_lag1(t, x):.2f} |")
        sp, nd = np.array([r["speed"] for r in s]), np.array([r["n_detected"] for r in s])
        X = np.column_stack([np.ones(len(s)), t / 600.0, nd])
        ok = ~np.isnan(sp)
        b = np.linalg.lstsq(X[ok], sp[ok], rcond=None)[0]
        lines.append(f"\nspeed = {b[0]:.3g} {b[1]:+.3g}·(10 min) {b[2]:+.3g}·n_detected "
                     f"(trend left after allowing for the number of animals seen)")
        if learn:
            changes = replay(s, learn)
            lines.append(f"\nDetector replay with learn_windows = {learn}: " + "; ".join(
                f"window {i} {st}" + (f" ({why}, {sc:.1f})" if why else "") for i, st, why, sc in changes))
            if not any(st == State.ALARM.value for _, st, _, _ in changes):
                lines.append(" (no ALARM)")
    return "\n".join(lines) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("csv", type=Path, nargs="+")
    p.add_argument("--learn", type=int, help="replay through the detector with this many learning windows")
    a = p.parse_args(argv)
    for path in a.csv:
        print(report(path, a.learn))


if __name__ == "__main__":
    main()
