"""Analyse clean-water baseline runs and suggest anomaly-detector thresholds.

Input: one or more metrics CSVs from clean water, either the board's
data/metrics.csv or replay.py's *_metrics.csv. Several files are joined in
order, as one continuous run.

    python vision/baseline_report.py data/raw/lab1_day1.csv data/raw/lab1_day2.csv --out data/processed/baseline
    python vision/baseline_report.py --demo        # 48 h of simulated data, to try it out

It reports:
  * how much data there is, how many animals were tracked, camera FPS
  * the noise of swimming speed and active fraction, and how correlated it is
    from one window to the next (correlated noise causes false alarms)
  * how much speed depends on water temperature (Q10), if temp_c is logged
  * how the current detector behaves on this clean data (false alarms per day)
  * suggested thresholds, and how fast they catch a 20% / 30% speed drop
    injected into the same data

Output: baseline_report.md plus plots in --out, and a summary on screen.
"""

import argparse
import copy
import csv
import math
import sys
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app" / "python"))

from aquasentinel import AnomalyConfig, AnomalyDetector, State, WindowMetrics  # noqa: E402

DROPS = (0.2, 0.3)  # injected speed drops for the detection-delay check
INJECTIONS = 8  # positions per drop
MAX_DELAY_WINDOWS = 180  # give up after this long (30 min at 10 s windows)
SAFETY = 1.5  # suggested alarm threshold = SAFETY x highest clean-water score


@dataclass
class Run:
    names: list
    unit: str
    window_s: float
    t: np.ndarray  # window end, seconds since the start of the first file
    speed: np.ndarray
    active: np.ndarray
    n_tracks: np.ndarray
    n_detected: np.ndarray
    mean_y: np.ndarray
    temp: np.ndarray  # nan where not logged
    fps: np.ndarray  # nan where not logged

    def __len__(self):
        return len(self.t)

    @property
    def hours(self) -> float:
        return len(self) * self.window_s / 3600

    def windows(self, speed=None) -> list[WindowMetrics]:
        speed = self.speed if speed is None else speed
        return [
            WindowMetrics(t - self.window_s, t, nd, int(nt), s, a, y)
            for t, nd, nt, s, a, y in zip(self.t, self.n_detected, self.n_tracks, speed, self.active, self.mean_y)
        ]


# --- loading -------------------------------------------------------------------

def _num(value) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return math.nan


def load(paths: list[Path]) -> Run:
    cols = {k: [] for k in ("t", "speed", "active", "n_tracks", "n_detected", "mean_y", "temp", "fps")}
    unit, offset = None, 0.0
    for path in paths:
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        if not rows:
            continue
        speed_col = next((c for c in rows[0] if c.startswith("speed_") and c.endswith("_s")), None)
        if speed_col is None:
            raise ValueError(f"{path}: no speed_mm_s / speed_px_s column")
        file_unit = speed_col[len("speed_"):-len("_s")]
        if unit and file_unit != unit:
            raise ValueError(f"{path}: speeds in {file_unit}/s, earlier files in {unit}/s")
        unit = file_unit
        t = np.array([_num(r["t_end_s"]) for r in rows])
        t = t - t[0]
        cols["t"].extend(t + offset)
        cols["speed"].extend(_num(r[speed_col]) for r in rows)
        cols["active"].extend(_num(r.get("active_fraction")) for r in rows)
        cols["n_tracks"].extend(_num(r.get("n_tracks")) for r in rows)
        cols["n_detected"].extend(_num(r.get("n_detected")) for r in rows)
        cols["mean_y"].extend(_num(r.get("mean_y")) for r in rows)
        cols["temp"].extend(_num(r.get("temp_c")) for r in rows)
        cols["fps"].extend(_num(r.get("fps")) for r in rows)
        step = float(np.median(np.diff(t))) if len(t) > 1 else 10.0
        offset = cols["t"][-1] + step
    if not cols["t"]:
        raise ValueError("no data rows")
    arrays = {k: np.asarray(v, dtype=float) for k, v in cols.items()}
    arrays["n_tracks"] = np.nan_to_num(arrays["n_tracks"], nan=0)
    window_s = float(np.median(np.diff(arrays["t"]))) if len(arrays["t"]) > 1 else 10.0
    return Run(names=[p.name for p in paths], unit=unit, window_s=window_s, **arrays)


# --- statistics ----------------------------------------------------------------

def robust(x: np.ndarray) -> tuple[float, float]:
    """Median and MAD-based standard deviation of the finite values."""
    x = x[np.isfinite(x)]
    if not len(x):
        return math.nan, math.nan
    med = float(np.median(x))
    return med, 1.4826 * float(np.median(np.abs(x - med)))


def lag1(x: np.ndarray) -> float:
    """Correlation between consecutive windows (0 = independent, 1 = strongly linked)."""
    a, b = x[:-1], x[1:]
    ok = np.isfinite(a) & np.isfinite(b)
    if ok.sum() < 10 or np.std(a[ok]) == 0 or np.std(b[ok]) == 0:
        return math.nan
    return float(np.corrcoef(a[ok], b[ok])[0, 1])


def temperature_effect(run: Run) -> dict | None:
    ok = np.isfinite(run.temp) & np.isfinite(run.speed) & (run.speed > 0)
    if ok.sum() < 30:
        return None
    temp, speed = run.temp[ok], run.speed[ok]
    spread = float(np.percentile(temp, 95) - np.percentile(temp, 5))
    if spread < 0.5:
        return {"spread": spread, "too_narrow": True}
    slope, _ = np.polyfit(temp, speed, 1)
    log_slope, _ = np.polyfit(temp, np.log(speed), 1)
    return {
        "spread": spread,
        "too_narrow": False,
        "min": float(temp.min()),
        "max": float(temp.max()),
        "slope": float(slope),  # unit/s per degree C
        "pct_per_c": float(100 * (math.exp(log_slope) - 1)),
        "q10": float(math.exp(10 * log_slope)),
    }


# --- detector replay -----------------------------------------------------------

def temperatures(run: Run) -> list:
    """Per-window water temperature for the detector, None where not logged."""
    return [None if math.isnan(t) else float(t) for t in run.temp]


def clean_pass(run: Run, base: AnomalyConfig, every: int):
    """Feed the clean data through a detector that never alarms. Returns the
    score per window, the state per window, and detector snapshots taken every
    `every` windows (for the injection test)."""
    det = AnomalyDetector(replace(base, h_warning=math.inf, h_alarm=math.inf))
    scores, states, snapshots = [], [], {}
    for i, (w, temp) in enumerate(zip(run.windows(), temperatures(run))):
        if every and i % every == 0 and det.learned:
            snapshots[i] = copy.deepcopy(det)
        a = det.update(w, temp)
        scores.append(a.score)
        states.append(a.state)
    return np.array(scores), states, snapshots


def false_alarms(run: Run, config: AnomalyConfig) -> tuple[int, int]:
    """Alarm and warning episodes on clean data. After an alarm the detector is
    reset, as a person would after checking the cell."""
    det = AnomalyDetector(config)
    alarms = warnings = 0
    previous = None
    for w, temp in zip(run.windows(), temperatures(run)):
        a = det.update(w, temp)
        if a.state == State.ALARM:
            alarms += 1
            det.reset()
        elif a.state == State.WARNING and previous != State.WARNING:
            warnings += 1
        previous = a.state
    return alarms, warnings


def detection_delays(run: Run, snapshots: dict, config: AnomalyConfig, drop: float) -> list[float | None]:
    """Seconds from an injected sustained speed drop to ALARM, one per snapshot (None = missed)."""
    windows = run.windows(speed=run.speed * (1 - drop))
    temps = temperatures(run)
    delays = []
    for start, snap in sorted(snapshots.items()):
        det = copy.deepcopy(snap)
        det.config = config
        det.reset()  # judge the drop alone, not leftover evidence
        delay = None
        stop = start + MAX_DELAY_WINDOWS
        for k, (w, temp) in enumerate(zip(windows[start:stop], temps[start:stop])):
            if det.update(w, temp).state == State.ALARM:
                delay = (k + 1) * run.window_s
                break
        delays.append(delay)
    return delays


def summarise_delays(delays: list) -> str:
    hits = [d for d in delays if d is not None]
    missed = len(delays) - len(hits)
    if not hits:
        return f"missed all {len(delays)}"
    text = f"median {np.median(hits):.0f} s, worst {max(hits):.0f} s"
    return text + (f", missed {missed}/{len(delays)}" if missed else "")


# --- report --------------------------------------------------------------------

@dataclass
class Findings:
    run: Run
    speed: tuple
    active: tuple
    speed_lag1: float
    active_lag1: float
    temp: dict | None
    max_score: float
    learning: int
    no_data: int
    current: AnomalyConfig
    suggested: AnomalyConfig
    current_fa: tuple
    suggested_fa: tuple
    current_delays: dict
    suggested_delays: dict
    notes: list
    scores: np.ndarray
    compensated: "Findings | None" = None  # the same analysis with temperature compensation on


Q10_RANGE = (1.2, 6.0)  # outside this a measured Q10 is more likely noise than biology


def analyse(run: Run, current: AnomalyConfig | None = None, compare_compensation: bool = True) -> Findings:
    current = current or AnomalyConfig()
    usable = len(run) - current.learn_windows
    every = max(1, (usable - MAX_DELAY_WINDOWS) // INJECTIONS) if usable > MAX_DELAY_WINDOWS else 0
    scores, states, snapshots = clean_pass(run, current, every)
    judged = np.array([s not in (State.LEARNING, State.NO_DATA) for s in states])
    max_score = float(scores[judged].max()) if judged.any() else math.nan

    alarm = max(current.h_alarm, math.ceil(SAFETY * max_score)) if math.isfinite(max_score) else current.h_alarm
    suggested = replace(current, h_alarm=float(alarm), h_warning=float(round(alarm * current.h_warning
                                                                              / current.h_alarm, 1)))
    days = max(run.hours / 24, 1e-9)
    current_fa = false_alarms(run, current)
    suggested_fa = false_alarms(run, suggested)
    current_delays = {d: detection_delays(run, snapshots, current, d) for d in DROPS} if snapshots else {}
    suggested_delays = {d: detection_delays(run, snapshots, suggested, d) for d in DROPS} if snapshots else {}

    speed, active = robust(run.speed), robust(run.active)
    findings = Findings(run, speed, active, lag1(run.speed), lag1(run.active), temperature_effect(run),
                        max_score, states.count(State.LEARNING), states.count(State.NO_DATA),
                        current, suggested, current_fa, suggested_fa, current_delays, suggested_delays, [],
                        scores)

    notes = findings.notes
    if run.hours < 24:
        notes.append(f"Only {run.hours:.1f} h of data. Day/night changes need at least 24 h, ideally 48 h.")
    if current_fa[0]:
        notes.append(f"The current thresholds raised {current_fa[0]} false alarm(s) "
                     f"({current_fa[0] / days:.1f} per day) on clean water: use the suggested thresholds.")
    rel = speed[1] / speed[0] if speed[0] else math.nan
    if math.isfinite(rel) and rel < current.rel_sigma_floor:
        notes.append(f"Speed noise ({100 * rel:.1f}%) is below the detector's {100 * current.rel_sigma_floor:.0f}% "
                     "floor, so the floor sets the sensitivity.")
    if math.isfinite(findings.speed_lag1) and findings.speed_lag1 > 0.5:
        notes.append(f"Speed is strongly correlated between windows (lag-1 {findings.speed_lag1:.2f}): slow "
                     "drifts look like evidence to the CUSUM. Expect higher thresholds than for independent noise.")
    t = findings.temp
    if t and not t["too_narrow"] and abs(t["pct_per_c"]) >= 2:
        notes.append(f"Speed changes {t['pct_per_c']:+.1f}% per °C (Q10 ≈ {t['q10']:.1f}). Temperature "
                     "compensation would remove this from the signal.")
    if t and t["too_narrow"]:
        notes.append(f"Temperature varied only {t['spread']:.1f} °C, too little to measure its effect.")
    if (compare_compensation and not current.q10 and t and not t["too_narrow"]
            and Q10_RANGE[0] <= t["q10"] <= Q10_RANGE[1]):
        q10 = round(t["q10"], 2)
        comp = analyse(run, replace(current, q10=q10), compare_compensation=False)
        findings.compensated = comp
        if math.isfinite(comp.max_score) and comp.max_score < 0.8 * max_score:
            notes.append(f"Temperature compensation (Q10 {q10:g}) lowers the highest clean score from "
                         f"{max_score:.1f} to {comp.max_score:.1f}. Turn it on with \"q10\": {q10:g} in "
                         "config.json and use the thresholds suggested *with* compensation.")
    med_tracks = float(np.median(run.n_tracks))
    if med_tracks < 6:
        notes.append(f"Median of {med_tracks:.0f} animals tracked per window: more animals make the "
                     "median speed steadier.")
    if findings.no_data > 0.05 * len(run):
        notes.append(f"{100 * findings.no_data / len(run):.0f}% of windows had too few animals (NO_DATA): "
                     "check lighting and the detection threshold.")
    fps = run.fps[np.isfinite(run.fps)]
    if len(fps) and np.median(fps) < 8:
        notes.append(f"Median camera rate {np.median(fps):.1f} FPS: consider a lower resolution.")
    return findings


def fmt(x, digits=2):
    return "–" if x is None or (isinstance(x, float) and not math.isfinite(x)) else f"{x:.{digits}f}"


def compensation_section(f: Findings, days: float) -> list[str]:
    c = f.compensated
    if c is None:
        return []
    rows = [
        f"## With temperature compensation (Q10 {c.current.q10:g})",
        "",
        "The same detector replay, with speeds normalised to "
        f"{c.current.ref_temp_c:g} °C using the measured Q10.",
        "",
        "| | Without | With compensation |",
        "|---|---|---|",
        f"| Highest clean-water score | {fmt(f.max_score, 1)} | {fmt(c.max_score, 1)} |",
        f"| False alarms, current thresholds | {f.current_fa[0]} ({f.current_fa[0] / days:.1f}/day) | "
        f"{c.current_fa[0]} ({c.current_fa[0] / days:.1f}/day) |",
        f"| Suggested warning / alarm | {f.suggested.h_warning:g} / {f.suggested.h_alarm:g} | "
        f"{c.suggested.h_warning:g} / {c.suggested.h_alarm:g} |",
    ]
    for d in DROPS:
        if d in f.suggested_delays and d in c.suggested_delays:
            rows.append(f"| Time to alarm, {int(100 * d)}% drop (suggested thresholds) | "
                        f"{summarise_delays(f.suggested_delays[d])} | {summarise_delays(c.suggested_delays[d])} |")
    return rows + [""]


def markdown(f: Findings) -> str:
    r, u = f.run, f.run.unit
    days = max(r.hours / 24, 1e-9)
    lines = [
        "# Baseline report",
        "",
        f"Files: {', '.join(r.names)}  ",
        f"Duration: **{r.hours:.1f} h** · {len(r)} windows of {r.window_s:g} s · speeds in {u}/s",
        "",
        "## Data",
        "",
        "| | |",
        "|---|---|",
        f"| Animals tracked per window | median {np.median(r.n_tracks):.0f}, "
        f"5th–95th percentile {np.percentile(r.n_tracks, 5):.0f}–{np.percentile(r.n_tracks, 95):.0f} |",
        f"| Windows with too few animals (NO_DATA) | {f.no_data} ({100 * f.no_data / len(r):.1f}%) |",
    ]
    fps = r.fps[np.isfinite(r.fps)]
    if len(fps):
        lines.append(f"| Camera rate | median {np.median(fps):.1f} FPS, lowest {fps.min():.1f} |")
    lines += [
        "",
        "## Noise",
        "",
        "| Metric | Median | Robust std | Relative | Lag-1 correlation |",
        "|---|---|---|---|---|",
        f"| Speed ({u}/s) | {fmt(f.speed[0])} | {fmt(f.speed[1], 3)} | "
        f"{fmt(100 * f.speed[1] / f.speed[0], 1)}% | {fmt(f.speed_lag1)} |",
        f"| Active fraction | {fmt(f.active[0])} | {fmt(f.active[1], 3)} | "
        f"{fmt(100 * f.active[1] / f.active[0], 1)}% | {fmt(f.active_lag1)} |",
        "",
        "## Temperature",
        "",
    ]
    t = f.temp
    if t is None:
        lines.append("No temperature logged.")
    elif t["too_narrow"]:
        lines.append(f"Temperature varied only {t['spread']:.1f} °C: too little to measure its effect.")
    else:
        lines += [
            f"Range {t['min']:.1f}–{t['max']:.1f} °C. Speed changes **{t['pct_per_c']:+.1f}% per °C** "
            f"({t['slope']:+.3f} {u}/s per °C), **Q10 ≈ {t['q10']:.2f}**.",
        ]
    lines += [
        "",
        "## Detector on this clean water",
        "",
        f"Highest evidence score reached on clean water: **{fmt(f.max_score, 1)}**.",
        "",
        "| | Current | Suggested |",
        "|---|---|---|",
        f"| Warning / alarm threshold | {f.current.h_warning:g} / {f.current.h_alarm:g} | "
        f"{f.suggested.h_warning:g} / {f.suggested.h_alarm:g} |",
        f"| False alarms on this data | {f.current_fa[0]} ({f.current_fa[0] / days:.1f}/day) | "
        f"{f.suggested_fa[0]} ({f.suggested_fa[0] / days:.1f}/day) |",
        f"| Warning episodes | {f.current_fa[1]} | {f.suggested_fa[1]} |",
    ]
    for d in DROPS:
        if d in f.current_delays:
            lines.append(f"| Time to alarm, {int(100 * d)}% speed drop | {summarise_delays(f.current_delays[d])} | "
                         f"{summarise_delays(f.suggested_delays[d])} |")
    lines += [
        "",
        f"Suggested alarm threshold = max({f.current.h_alarm:g}, {SAFETY} × highest clean score). "
        "The drop test injects a sustained speed drop at "
        f"{INJECTIONS} points in this same data and measures the time to `ALARM`.",
        "",
        "To use the suggested thresholds, set `h_warning` and `h_alarm` in `AnomalyConfig` "
        "(app/python/aquasentinel/anomaly.py).",
        "",
        *compensation_section(f, days),
        "## Notes",
        "",
    ]
    lines += [f"- {n}" for n in f.notes] or ["- Nothing unusual."]
    lines += ["", "![Time series](baseline_timeseries.png)", ""]
    if t and not t["too_narrow"]:
        lines += ["![Speed vs temperature](baseline_speed_vs_temp.png)", ""]
    return "\n".join(lines)


def plots(f: Findings, out: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    r = f.run
    hours = r.t / 3600
    has_temp = np.isfinite(r.temp).any()
    rows = 4 if has_temp else 3
    fig, axes = plt.subplots(rows, 1, figsize=(11, 2.3 * rows), sharex=True)
    axes[0].plot(hours, r.speed, lw=0.7, color="#2f6fd1")
    axes[0].set_ylabel(f"speed ({r.unit}/s)")
    axes[1].plot(hours, 100 * r.active, lw=0.7, color="#12936f")
    axes[1].set_ylabel("active (%)")
    i = 2
    if has_temp:
        axes[i].plot(hours, r.temp, lw=0.9, color="#c0582a")
        axes[i].set_ylabel("temp (°C)")
        i += 1
    axes[i].plot(hours, f.scores, lw=0.7, color="#7a4fd0")
    axes[i].axhline(f.current.h_alarm, color="#d6342c", ls="--", lw=1, label=f"current alarm {f.current.h_alarm:g}")
    if f.suggested.h_alarm != f.current.h_alarm:
        axes[i].axhline(f.suggested.h_alarm, color="#d6342c", ls=":", lw=1.2,
                        label=f"suggested alarm {f.suggested.h_alarm:g}")
    axes[i].set_ylabel("score")
    axes[i].legend(loc="upper right", fontsize=8)
    axes[-1].set_xlabel("hours")
    for ax in axes:
        ax.grid(alpha=0.3)
    fig.suptitle(f"Clean-water baseline, {r.hours:.1f} h", fontsize=12)
    fig.tight_layout()
    fig.savefig(out / "baseline_timeseries.png", dpi=110)
    plt.close(fig)

    t = f.temp
    if t and not t["too_narrow"]:
        ok = np.isfinite(r.temp) & np.isfinite(r.speed)
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.scatter(r.temp[ok], r.speed[ok], s=3, alpha=0.3, color="#2f6fd1")
        xs = np.linspace(t["min"], t["max"], 20)
        ref = np.median(r.speed[ok]) / (t["q10"] ** ((np.median(r.temp[ok]) - xs) / 10))
        ax.plot(xs, ref, color="#d6342c", lw=1.5, label=f"Q10 ≈ {t['q10']:.2f}")
        ax.set_xlabel("water temperature (°C)")
        ax.set_ylabel(f"speed ({r.unit}/s)")
        ax.legend()
        ax.grid(alpha=0.3)
        fig.tight_layout()
        fig.savefig(out / "baseline_speed_vs_temp.png", dpi=110)
        plt.close(fig)


# --- simulated data --------------------------------------------------------------

def simulate_baseline(path: Path, hours=48.0, window_s=10.0, seed=0, q10=2.0, temp_swing=1.5, ar=0.6) -> None:
    """Write a board-format metrics.csv of clean water: a daily temperature
    cycle, speed following it with the given Q10, and correlated noise."""
    rng = np.random.default_rng(seed)
    n = int(hours * 3600 / window_s)
    t = np.arange(1, n + 1) * window_s
    temp = 20 + temp_swing * np.sin(2 * np.pi * t / 86400) + rng.normal(0, 0.05, n)

    def ar1(sigma):
        e = np.empty(n)
        e[0] = rng.normal()
        for i in range(1, n):
            e[i] = ar * e[i - 1] + math.sqrt(1 - ar * ar) * rng.normal()
        return sigma * e

    speed = 3.4 * q10 ** ((temp - 20) / 10) * (1 + ar1(0.04))
    active = np.clip(0.85 + ar1(0.03), 0, 1)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["wall_time", "t_end_s", "fps", "n_detected", "n_tracks", "speed_mm_s", "active_fraction",
                    "mean_y", "temp_c", "state", "score", "reason", "mcu_state"])
        for i in range(n):
            w.writerow(["", f"{t[i]:.1f}", f"{18 + rng.normal(0, 0.5):.1f}", 12, 10 + int(rng.integers(-1, 2)),
                        f"{speed[i]:.3f}", f"{active[i]:.3f}", f"{0.5 + rng.normal(0, 0.03):.3f}",
                        f"{temp[i]:.2f}", "", "", "", "NORMAL"])


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv", nargs="*", type=Path, help="clean-water metrics CSVs, in time order")
    p.add_argument("--out", type=Path, help="output folder (default: next to the first CSV)")
    p.add_argument("--demo", action="store_true", help="analyse 48 h of simulated data instead")
    p.add_argument("--no-plots", action="store_true", help="skip the PNG plots (no matplotlib needed)")
    args = p.parse_args(argv)

    if args.demo:
        out = args.out or Path("data/processed/baseline_demo")
        out.mkdir(parents=True, exist_ok=True)
        demo_csv = out / "demo_baseline.csv"
        simulate_baseline(demo_csv)
        paths = [demo_csv]
    elif args.csv:
        paths = args.csv
        out = args.out or paths[0].parent / "baseline_report"
        out.mkdir(parents=True, exist_ok=True)
    else:
        p.error("give one or more CSV files, or --demo")

    findings = analyse(load(paths))
    (out / "baseline_report.md").write_text(markdown(findings), encoding="utf-8")
    if not args.no_plots:
        plots(findings, out)

    f = findings
    print(f"{f.run.hours:.1f} h, {len(f.run)} windows; speed {fmt(f.speed[0])} ± {fmt(f.speed[1], 3)} "
          f"{f.run.unit}/s; lag-1 {fmt(f.speed_lag1)}")
    if f.temp and not f.temp["too_narrow"]:
        print(f"temperature effect: {f.temp['pct_per_c']:+.1f}% per °C, Q10 {f.temp['q10']:.2f}")
    print(f"highest clean score {fmt(f.max_score, 1)}; false alarms: current {f.current_fa[0]}, "
          f"suggested {f.suggested_fa[0]}")
    print(f"suggested thresholds: warning {f.suggested.h_warning:g}, alarm {f.suggested.h_alarm:g}")
    if f.compensated:
        c = f.compensated
        print(f"with temperature compensation (Q10 {c.current.q10:g}): highest clean score "
              f"{fmt(f.max_score, 1)} -> {fmt(c.max_score, 1)}, suggested alarm {c.suggested.h_alarm:g}")
    for d in DROPS:
        if d in f.suggested_delays:
            print(f"{int(100 * d)}% drop -> alarm: {summarise_delays(f.suggested_delays[d])}")
    print(f"report -> {out / 'baseline_report.md'}")
    return findings


if __name__ == "__main__":
    main()
