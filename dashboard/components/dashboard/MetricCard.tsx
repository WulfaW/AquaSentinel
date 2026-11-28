import type { ReactNode } from "react";

function Sparkline({ values, label }: { values: (number | null | undefined)[]; label: string }) {
  const valid = values.filter((value): value is number => value != null && Number.isFinite(value));
  if (valid.length < 2) return <span className="sparkline-empty" aria-hidden="true" />;
  const min = Math.min(...valid);
  const max = Math.max(...valid);
  const span = Math.max(max - min, 0.0001);
  const segments: string[][] = [];
  let segment: string[] = [];
  values.forEach((value, index) => {
    if (value == null || !Number.isFinite(value)) {
      if (segment.length > 1) segments.push(segment);
      segment = [];
      return;
    }
    const x = (index / Math.max(values.length - 1, 1)) * 100;
    const y = 30 - ((value - min) / span) * 26;
    segment.push(`${x},${y}`);
  });
  if (segment.length > 1) segments.push(segment);

  return (
    <svg className="metric-sparkline" viewBox="0 0 100 34" role="img" aria-label={label} preserveAspectRatio="none">
      {segments.map((points, index) => <polyline key={index} points={points.join(" ")} fill="none" stroke="currentColor" strokeWidth="2" vectorEffect="non-scaling-stroke" strokeLinecap="round" strokeLinejoin="round" />)}
    </svg>
  );
}

export function MetricCard({
  label,
  value,
  unit,
  detail,
  values,
  sparkLabel,
  accent = "aqua",
  icon,
  progress,
}: {
  label: string;
  value: string;
  unit?: string;
  detail?: ReactNode;
  values?: (number | null | undefined)[];
  sparkLabel?: string;
  accent?: "aqua" | "blue" | "amber" | "red" | "violet";
  icon: ReactNode;
  progress?: number | null;
}) {
  return (
    <article className={`metric-card metric-${accent}`}>
      <div className="metric-card-head">
        <span>{label}</span>
        <span className="metric-icon" aria-hidden="true">{icon}</span>
      </div>
      <div className="metric-card-value-row">
        <strong className="metric-value">{value}</strong>
        {unit ? <span className="metric-unit">{unit}</span> : null}
      </div>
      {progress != null ? (
        <div className="metric-progress" role="progressbar" aria-label={label} aria-valuenow={Math.round(progress * 100)} aria-valuemin={0} aria-valuemax={100}>
          <span style={{ width: `${Math.max(0, Math.min(progress, 1)) * 100}%` }} />
        </div>
      ) : (
        <div className="metric-sparkline-wrap">
          <Sparkline values={values ?? []} label={sparkLabel ?? `${label} trend`} />
        </div>
      )}
      <div className="metric-card-detail">{detail ?? <span className="metric-no-detail">&nbsp;</span>}</div>
    </article>
  );
}
