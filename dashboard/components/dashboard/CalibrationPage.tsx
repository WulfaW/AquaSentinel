"use client";

import { useMemo } from "react";
import { AlertCircle, CheckCircle2, Crosshair, Ruler, Thermometer } from "lucide-react";

import { Charts } from "@/components/Charts";
import { useCopy } from "@/lib/copy";
import { useDashboard } from "@/lib/dashboard-context";
import { formatValue } from "@/lib/presentation";

export function CalibrationPage() {
  const { ui } = useCopy();
  const { latest, data } = useDashboard();
  const baselineReadings = useMemo(() => data.readings.filter((reading) => reading.speed_baseline != null), [data.readings]);
  const established = latest?.speed_baseline != null;

  return (
    <>
      <div className="page-heading"><p className="page-eyebrow">BASELINE INSPECTION</p><h2>{ui.calibrationTitle}</h2><p>{ui.calibrationSubtitle}</p></div>
      <div className="calibration-status panel-card">
        <span className={`calibration-status-icon${established ? " is-established" : ""}`}>{established ? <CheckCircle2 size={21} aria-hidden="true" /> : <AlertCircle size={21} aria-hidden="true" />}</span>
        <div><p className="panel-eyebrow">{ui.calibrationTitle}</p><h3>{established ? ui.baselineEstablished : ui.noBaseline}</h3><p>{ui.baselineCaveat}</p></div>
        <span className={`severity-badge ${established ? "severity-info" : "severity-warning"}`}>{established ? ui.reported : ui.unknown}</span>
      </div>
      <div className="calibration-grid">
        <article className="calibration-card panel-card"><span className="calibration-card-icon"><ActivityIcon /></span><span>{ui.velocity}</span><strong>{formatValue(latest?.speed_baseline, 2)} <small>{latest?.unit ? `${latest.unit}/s` : ""}</small></strong><small>{ui.baseline}</small></article>
        <article className="calibration-card panel-card"><span className="calibration-card-icon"><Crosshair size={18} aria-hidden="true" /></span><span>{ui.activeRatio}</span><strong>—</strong><small>{ui.unavailable}</small></article>
        <article className="calibration-card panel-card"><span className="calibration-card-icon"><Ruler size={18} aria-hidden="true" /></span><span>{ui.cameraScale}</span><strong>—</strong><small>{ui.unavailable}</small></article>
        <article className="calibration-card panel-card"><span className="calibration-card-icon"><CheckCircle2 size={18} aria-hidden="true" /></span><span>{ui.validWindows}</span><strong>—</strong><small>{ui.unavailable}</small></article>
        <article className="calibration-card panel-card"><span className="calibration-card-icon"><Thermometer size={18} aria-hidden="true" /></span><span>{ui.baselineTemperature}</span><strong>—</strong><small>{ui.unavailable}</small></article>
        <article className="calibration-card panel-card"><span className="calibration-card-icon"><AlertCircle size={18} aria-hidden="true" /></span><span>{ui.calibrationTimestamp}</span><strong>—</strong><small>{ui.unavailable}</small></article>
      </div>
      <section className="panel-card analytics-chart-panel">
        <div className="panel-heading"><div><p className="panel-eyebrow">{ui.baseline}</p><h2>{ui.velocity}</h2></div><span className="panel-range-label">{baselineReadings.length} {ui.visible.toLowerCase()}</span></div>
        <Charts readings={data.readings} />
      </section>
      <p className="scientific-footnote"><span aria-hidden="true">i</span>{ui.calibrationAdvice}</p>
    </>
  );
}

function ActivityIcon() {
  return <Crosshair size={18} aria-hidden="true" />;
}

