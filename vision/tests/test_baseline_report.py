"""Baseline report on simulated clean-water runs with known properties."""

import csv

import pytest

import baseline_report as br


@pytest.fixture(scope="module")
def day(tmp_path_factory):
    path = tmp_path_factory.mktemp("baseline") / "day.csv"
    br.simulate_baseline(path, hours=24, q10=2.0, seed=3)
    return path


@pytest.fixture(scope="module")
def findings(day):
    return br.analyse(br.load([day]))


def test_loads_board_format(day):
    run = br.load([day])
    assert len(run) == 8640 and run.window_s == pytest.approx(10.0) and run.unit == "mm"
    assert run.hours == pytest.approx(24.0)


def test_recovers_temperature_effect(findings):
    assert findings.temp["q10"] == pytest.approx(2.0, abs=0.25)


def test_suggested_thresholds_are_quiet_on_clean_water(findings):
    assert findings.suggested.h_alarm >= findings.current.h_alarm
    assert findings.suggested.h_alarm >= br.SAFETY * findings.max_score - 1
    assert findings.suggested_fa[0] == 0


def test_suggested_thresholds_still_catch_a_30_percent_drop(findings):
    delays = findings.suggested_delays[0.3]
    assert len(delays) == br.INJECTIONS
    assert all(d is not None and d <= 180 for d in delays)


def test_report_and_plots_are_written(day, tmp_path):
    br.main([str(day), "--out", str(tmp_path)])
    report = (tmp_path / "baseline_report.md").read_text(encoding="utf-8")
    assert "## Detector on this clean water" in report and "Q10" in report
    assert (tmp_path / "baseline_timeseries.png").stat().st_size > 0
    assert (tmp_path / "baseline_speed_vs_temp.png").stat().st_size > 0


def _replay_csv(path, rows, unit="px"):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["window", "t_start_s", "t_end_s", "n_detected", "n_tracks", f"speed_{unit}_s",
                    "active_fraction", "mean_y", "state", "score", "reason"])
        for i in range(rows):
            w.writerow([i, i * 10, (i + 1) * 10, 8, 8, 60 + (i % 5), 0.8, 0.5, "NORMAL", 0, ""])


def test_replay_format_without_temperature_and_several_files(tmp_path):
    a, b = tmp_path / "a.csv", tmp_path / "b.csv"
    _replay_csv(a, 200)
    _replay_csv(b, 100)
    run = br.load([a, b])
    assert len(run) == 300 and run.unit == "px"
    assert run.t[200] > run.t[199]  # second file continues the first
    f = br.analyse(run)
    assert f.temp is None and f.compensated is None
    assert "No temperature logged." in br.markdown(f)
    assert any("Only" in n for n in f.notes)  # warns that 50 min is too short


def test_mixed_units_are_rejected(tmp_path):
    a, b = tmp_path / "a.csv", tmp_path / "b.csv"
    _replay_csv(a, 50, unit="px")
    _replay_csv(b, 50, unit="mm")
    with pytest.raises(ValueError, match="px/s"):
        br.load([a, b])


def test_compensation_is_compared_when_temperature_matters(findings):
    c = findings.compensated
    assert c is not None and c.current.q10 == pytest.approx(2.0, abs=0.25)
    assert c.max_score < findings.max_score  # the temperature swing no longer looks like evidence
    assert c.suggested.h_alarm <= findings.suggested.h_alarm
    assert all(d is not None for d in c.suggested_delays[0.3])
    assert "## With temperature compensation" in br.markdown(findings)
