"use client";

import { formatValue } from "@/lib/presentation";
import { useLang } from "@/lib/i18n";
import type { Reading } from "@/lib/types";

export function BiologicalResponseComparison({
  reading,
  isTelemetryFresh,
}: {
  reading: Reading | null;
  isTelemetryFresh: boolean;
}) {
  const { t } = useLang();
  const copy = t.comparison;
  const state = reading?.state ?? "NO_DATA";
  const unit = reading?.unit ?? "";
  const baselineValue = reading?.speed_baseline != null
    && Number.isFinite(reading.speed_baseline)
    && reading.speed_baseline > 0
    && state !== "LEARNING"
    ? reading.speed_baseline
    : null;
  const currentValue = reading?.speed != null && Number.isFinite(reading.speed) && reading.speed >= 0
    ? reading.speed
    : null;
  const baselineValid = baselineValue !== null;
  const deviation = baselineValue !== null && currentValue !== null ? currentValue - baselineValue : null;
  const absoluteDeviation = deviation === null ? null : Math.abs(deviation);
  const percentDeviation = deviation === null || baselineValue === null
    ? null
    : (deviation / baselineValue) * 100;
  const maximum = Math.max(baselineValue ?? 0, currentValue ?? 0);
  const scaleMaximum = maximum > 0 ? maximum * 1.1 : 1;
  const monitoringStateClass = state === "ALARM" ? "is-alarm" : state === "WARNING" ? "is-warning" : state === "NORMAL" ? "is-normal" : "is-neutral";
  const deviationStateClass = state === "ALARM" ? "is-alarm" : state === "WARNING" ? "is-warning" : "";
  const timestamp = reading && Number.isFinite(Date.parse(reading.ts))
    ? new Date(reading.ts).toLocaleString(t.locale, { dateStyle: "medium", timeStyle: "medium" })
    : "—";
  const freshness = !reading ? copy.noMeasurement : isTelemetryFresh ? copy.fresh : copy.stale;
  const direction = deviation === null
    ? null
    : deviation > 0
      ? copy.directionAbove
      : deviation < 0
        ? copy.directionBelow
        : copy.atReference;
  const percentageText = percentDeviation === null
    ? "—"
    : `${percentDeviation > 0 ? "+" : ""}${formatValue(percentDeviation, 1)}%`;
  const speedText = (value: number | null) => value === null ? "—" : formatValue(value, 2);

  return (
    <section className="panel-card biological-comparison" aria-labelledby="biological-comparison-title">
      <div className="biological-comparison-heading">
        <div>
          <p className="panel-eyebrow">{copy.eyebrow}</p>
          <h2 id="biological-comparison-title">{copy.title}</h2>
          <p>{copy.description}</p>
        </div>
        <div className="biological-monitoring-state">
          <span>{copy.monitoringState}</span>
          <strong className={monitoringStateClass}>{t.states[state]}</strong>
        </div>
      </div>

      <div className="biological-metric-grid">
        <article className="biological-metric-card is-reference">
          <h3>{copy.reference}</h3>
          <p className="biological-metric-value">{speedText(baselineValue)}{unit ? <small> {unit}/s</small> : null}</p>
          <p className="biological-metric-detail">
            {copy.baselineValidity}: <strong>{baselineValid ? copy.baselinePresent : copy.baselineUnavailable}</strong>
          </p>
        </article>
        <article className="biological-metric-card is-observed">
          <h3>{copy.current}</h3>
          <p className="biological-metric-value">{speedText(currentValue)}{unit ? <small> {unit}/s</small> : null}</p>
          <p className="biological-metric-detail">{copy.currentMedian}</p>
        </article>
        <article className={`biological-metric-card biological-deviation-card ${deviationStateClass}`}>
          <h3>{copy.absoluteDeviation}</h3>
          <p className="biological-metric-value">{speedText(absoluteDeviation)}{unit && absoluteDeviation !== null ? <small> {unit}/s</small> : null}</p>
          <p className="biological-metric-detail">{direction ?? copy.noMeasurement}</p>
        </article>
        <article className={`biological-metric-card biological-deviation-card ${deviationStateClass}`}>
          <h3>{copy.percentDeviation}</h3>
          <p className="biological-metric-value">{percentageText}</p>
          <p className="biological-metric-detail">{direction ?? copy.noMeasurement}</p>
        </article>
      </div>

      <div className="biological-reading-meta">
        <div>
          <span>{copy.measurementTimestamp}</span>
          <strong>{timestamp}</strong>
        </div>
        <div>
          <span>{copy.dataFreshness}</span>
          <strong className={isTelemetryFresh ? "is-fresh" : "is-stale"}>{freshness}</strong>
        </div>
      </div>

      <div className="biological-scale-section">
        <div className="biological-scale-heading">
          <h3>{copy.sharedScale}</h3>
          {unit ? <span>{unit}/s</span> : null}
        </div>
        {baselineValid || currentValue !== null ? (
          <div
            className="biological-scale"
            role="img"
            aria-label={`${copy.reference}: ${speedText(baselineValue)}${unit ? ` ${unit}/s` : ""}. ${copy.current}: ${speedText(currentValue)}${unit ? ` ${unit}/s` : ""}.`}
          >
            {[
              { label: copy.reference, value: baselineValue, className: "is-reference" },
              { label: copy.current, value: currentValue, className: "is-observed" },
            ].map((item) => (
              <div className={`biological-scale-row ${item.className}`} key={item.className}>
                <span className="biological-scale-label">{item.label}</span>
                <div className="biological-scale-track" aria-hidden="true">
                  <span className={item.className} style={{ width: `${((item.value ?? 0) / scaleMaximum) * 100}%` }} />
                </div>
                <span className="biological-scale-value">{speedText(item.value)}</span>
              </div>
            ))}
            <div className="biological-scale-ticks" aria-hidden="true">
              <span>0</span>
              <span>{formatValue(scaleMaximum / 2, 2)}</span>
              <span>{formatValue(scaleMaximum, 2)}</span>
            </div>
          </div>
        ) : (
          <p className="biological-scale-empty">{copy.noMeasurement}</p>
        )}
      </div>
    </section>
  );
}
