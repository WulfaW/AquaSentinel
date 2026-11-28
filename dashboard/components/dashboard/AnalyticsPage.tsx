"use client";

import { useMemo } from "react";
import { Download } from "lucide-react";

import { Charts, downloadCsv } from "@/components/Charts";
import { useCopy } from "@/lib/copy";
import { useDashboard } from "@/lib/dashboard-context";
import { formatScore, formatValue } from "@/lib/presentation";
import { thresholdsOf } from "@/lib/types";
import { RangeControl } from "./RangeControl";
import { BiologicalResponseComparison } from "./BiologicalResponseComparison";

export function AnalyticsPage() {
  const { ui } = useCopy();
  const { device, data, latest, range, isTelemetryFresh } = useDashboard();
  const thresholds = useMemo(() => thresholdsOf(data.readings), [data.readings]);
  const filename = `aquasentinel_${device?.name ?? "device"}_${range}_${new Date().toISOString().slice(0, 10)}.csv`;

  return (
    <>
      <div className="page-heading-row">
        <div className="page-heading"><p className="page-eyebrow">{device?.name ?? "AquaSentinel"}</p><h2>{ui.analyticsTitle}</h2><p>{ui.analyticsSubtitle}</p></div>
        <div className="page-heading-actions"><RangeControl />{data.readings.length ? <button className="action-button" type="button" onClick={() => downloadCsv(data.readings, filename)}><Download size={15} aria-hidden="true" />{ui.exportCsv}</button> : null}</div>
      </div>
      <BiologicalResponseComparison reading={latest} isTelemetryFresh={isTelemetryFresh} />
      <section className="analytics-summary">
        <div><span>{ui.score}</span><strong>{formatScore(latest?.score, thresholds.displayMax)}</strong><small>{ui.warning} {thresholds.warning} / {ui.alarm} {thresholds.alarm}</small></div>
        <div><span>{ui.velocity}</span><strong>{formatValue(latest?.speed, 2)} <small>{latest?.unit ? `${latest.unit}/s` : ""}</small></strong><small>{ui.baseline} {formatValue(latest?.speed_baseline, 2)}</small></div>
        <div><span>{ui.activeRatio}</span><strong>{latest?.active_fraction == null ? "—" : `${Math.round(latest.active_fraction * 100)}%`}</strong><small>{ui.tracked}: {latest?.n_tracks ?? "—"}</small></div>
        <div><span>{ui.temperature}</span><strong>{formatValue(latest?.temp_c, 1)} <small>{latest?.temp_c == null ? "" : "°C"}</small></strong><small>{ui.lastTelemetry}</small></div>
      </section>
      <section className="panel-card analytics-chart-panel">
        <div className="panel-heading"><div><p className="panel-eyebrow">{ui.range} · {ui.ranges[range]}</p><h2>{ui.analyticsTitle}</h2></div><span className="data-count">{data.readings.length.toLocaleString()} {ui.readingRecords}</span></div>
        {data.status === "loading" ? <div className="loading-panel" role="status">{ui.loading}</div> : <Charts readings={data.readings} range={range} />}
      </section>
      <p className="scientific-footnote"><span aria-hidden="true">i</span>{ui.baselineCaveat}</p>
    </>
  );
}
