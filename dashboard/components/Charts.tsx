"use client";

import { useMemo, useState, type CSSProperties } from "react";
import {
  Area,
  CartesianGrid,
  ComposedChart,
  Line,
  ReferenceArea,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { useLang } from "@/lib/i18n";
import type { RangeKey, Reading } from "@/lib/types";
import { thresholdsOf } from "@/lib/types";

const MAX_POINTS = 1500;
const BAND_SIGMAS = 2;
const CUSUM_THRESHOLD_MAX = 15;
type CusumScaleMode = "threshold" | "full";

interface Point {
  t: number;
  speed: number | null;
  base: number | null;
  band: [number, number] | null;
  active: number | null;
  score: number | null;
  temp: number | null;
  tracked: number | null;
  visible: number | null;
  state?: Reading["state"];
  isGap?: boolean;
}

type NumKey = Exclude<keyof Point, "t" | "band" | "state" | "isGap">;
const NUM_KEYS: NumKey[] = ["speed", "base", "active", "score", "temp", "tracked", "visible"];

function toPoint(reading: Reading): Point {
  const hasBase = reading.speed_baseline !== null && Number.isFinite(reading.speed_baseline);
  const hasSpread = reading.speed_sigma !== null && Number.isFinite(reading.speed_sigma) && reading.speed_sigma >= 0;
  return {
    t: Date.parse(reading.ts),
    speed: reading.speed,
    base: hasBase ? reading.speed_baseline : null,
    band: hasBase && hasSpread
      ? [Math.max(0, reading.speed_baseline! - BAND_SIGMAS * reading.speed_sigma!), reading.speed_baseline! + BAND_SIGMAS * reading.speed_sigma!]
      : null,
    active: reading.active_fraction === null ? null : reading.active_fraction * 100,
    score: reading.score,
    temp: reading.temp_c,
    tracked: reading.n_tracks,
    visible: reading.n_detected,
    state: reading.state,
  };
}

function typicalInterval(readings: Reading[]): number {
  const intervals = readings.slice(1).map((reading, index) => Date.parse(reading.ts) - Date.parse(readings[index].ts)).filter((interval) => interval > 0);
  if (!intervals.length) return 10_000;
  intervals.sort((a, b) => a - b);
  return intervals[Math.floor(intervals.length / 2)];
}

/** Keep observed values intact; select actual samples for long ranges and retain gaps and event boundaries. */
function downsample(readings: Reading[]): Point[] {
  const sorted = [...readings].sort((a, b) => Date.parse(a.ts) - Date.parse(b.ts));
  const gapLimit = typicalInterval(sorted) * 2.5;
  const points: Point[] = [];

  sorted.forEach((reading, index) => {
    const previous = sorted[index - 1];
    const timestamp = Date.parse(reading.ts);
    if (previous && timestamp - Date.parse(previous.ts) > gapLimit) {
      points.push({
        t: (timestamp + Date.parse(previous.ts)) / 2,
        speed: null,
        base: null,
        band: null,
        active: null,
        score: null,
        temp: null,
        tracked: null,
        visible: null,
        isGap: true,
      });
    }
    points.push(toPoint(reading));
  });

  if (points.length <= MAX_POINTS) return points;
  const keep = new Set<number>([0, points.length - 1]);
  points.forEach((point, index) => {
    const previous = points[index - 1];
    const next = points[index + 1];
    if (point.isGap || point.state === "WARNING" || point.state === "ALARM") keep.add(index);
    if (previous && point.state !== previous.state) keep.add(index);
    if (next && point.state !== next.state) keep.add(index);
    for (const key of NUM_KEYS) {
      if (previous && (point[key] === null) !== (previous[key] === null)) keep.add(index);
    }
  });

  const step = Math.ceil(points.length / Math.max(1, MAX_POINTS - keep.size));
  for (let index = 0; index < points.length; index += step) keep.add(index);
  return [...keep].sort((a, b) => a - b).map((index) => points[index]);
}

/** Contiguous WARNING / ALARM periods, split whenever telemetry itself has a gap. */
function stateBands(readings: Reading[]): { from: number; to: number; state: "WARNING" | "ALARM" }[] {
  const sorted = [...readings].sort((a, b) => Date.parse(a.ts) - Date.parse(b.ts));
  const gapLimit = typicalInterval(sorted) * 2.5;
  const bands: { from: number; to: number; state: "WARNING" | "ALARM" }[] = [];

  sorted.forEach((reading, index) => {
    if (reading.state !== "WARNING" && reading.state !== "ALARM") return;
    const time = Date.parse(reading.ts);
    const previous = sorted[index - 1];
    const last = bands[bands.length - 1];
    const contiguous = previous?.state === reading.state && time - Date.parse(previous.ts) <= gapLimit;
    if (last && contiguous && last.state === reading.state) last.to = time;
    else bands.push({ from: time - (reading.window_s ?? 10) * 1000, to: time, state: reading.state });
  });
  return bands;
}

interface StateMarker {
  t: number;
  state: Reading["state"];
}

function stateTransitions(readings: Reading[]): StateMarker[] {
  const sorted = [...readings].sort((a, b) => Date.parse(a.ts) - Date.parse(b.ts));
  return sorted.flatMap((reading, index) => {
    const previous = sorted[index - 1];
    if (!previous || previous.state === reading.state) return [];
    return [{ t: Date.parse(reading.ts), state: reading.state }];
  });
}

function stateColour(state: Reading["state"]): string {
  if (state === "ALARM") return "var(--alarm)";
  if (state === "WARNING") return "var(--warning)";
  if (state === "NORMAL") return "var(--aqua)";
  return "var(--muted)";
}

function hasReferenceSpread(reading: Reading): boolean {
  return reading.speed_baseline !== null
    && Number.isFinite(reading.speed_baseline)
    && reading.speed_sigma !== null
    && Number.isFinite(reading.speed_sigma)
    && reading.speed_sigma >= 0;
}

interface Series {
  key: NumKey;
  name: string;
  colour: string;
  dashed?: boolean;
}

type ThresholdLine = { value: number; label: string; colour: string };

function numberText(value: number, locale: string, digits = 2): string {
  return new Intl.NumberFormat(locale, { maximumFractionDigits: digits }).format(value);
}

function rawScoreText(value: number, locale: string): string {
  return new Intl.NumberFormat(locale, { maximumFractionDigits: 20 }).format(value);
}

function scoreOverflow(readings: Reading[]): { count: number; maximum: number } | null {
  let count = 0;
  let maximum = 0;
  readings.forEach(({ score }) => {
    if (score !== null && Number.isFinite(score) && score > CUSUM_THRESHOLD_MAX) {
      count += 1;
      maximum = Math.max(maximum, score);
    }
  });
  return count ? { count, maximum } : null;
}

function Chart({
  title,
  data,
  series,
  unit,
  shading,
  stateMarkers = [],
  locale,
  range,
  domain,
  band,
  thresholds = [],
  height = 220,
  minimal = false,
  cusumScale,
}: {
  title: string;
  data: Point[];
  series: Series[];
  unit: string;
  shading: { from: number; to: number; state: "WARNING" | "ALARM" }[];
  stateMarkers?: StateMarker[];
  locale: string;
  range: RangeKey;
  domain?: [number | "auto", number | "auto"];
  band?: { name: string; colour: string };
  thresholds?: ThresholdLine[];
  height?: number;
  minimal?: boolean;
  cusumScale?: {
    value: CusumScaleMode;
    onChange: (value: CusumScaleMode) => void;
    overflow: { count: number; maximum: number } | null;
  };
}) {
  const { t } = useLang();
  const [chartWidth, setChartWidth] = useState(0);
  const timeOptions: Intl.DateTimeFormatOptions = range === "7d"
    ? { day: "2-digit", month: "short" }
    : range === "15m"
      ? { hour: "2-digit", minute: "2-digit", second: "2-digit" }
      : { hour: "2-digit", minute: "2-digit" };
  const time = (timestamp: number) => new Date(timestamp).toLocaleString(locale, timeOptions);
  const stamp = (timestamp: number) => new Date(timestamp).toLocaleString(locale, { dateStyle: "medium", timeStyle: "medium" });
  const tickLimit: Record<RangeKey, number> = { "15m": 8, "1h": 8, "6h": 7, "24h": 6, "7d": 6 };
  const tickCount = Math.max(3, Math.min(tickLimit[range], Math.floor((chartWidth || 620) / 105)));
  const decimals = unit === "" || unit === "count" ? 0 : 2;
  const eventStates = [...new Set(shading.map((event) => event.state))];
  const transitionStates = [...new Set(stateMarkers.map((marker) => marker.state))];
  const hasGaps = data.some((point) => point.isGap || series.some((item) => point[item.key] === null));
  const legendItems = [
    ...series.map((item) => ({ name: item.name, colour: item.colour, dashed: item.dashed })),
    ...(band ? [{ name: band.name, colour: band.colour, dashed: false, band: true }] : []),
    ...eventStates.map((state) => ({
      name: state === "ALARM" ? t.charts.alarmInterval : t.charts.warningInterval,
      colour: stateColour(state),
      dashed: false,
      band: true,
    })),
    ...transitionStates.map((state) => ({
      name: `${t.charts.stateTransitions} · ${t.states[state]}`,
      colour: stateColour(state),
      dashed: false,
      marker: true,
    })),
    ...(hasGaps ? [{ name: t.charts.missingDataGap, colour: "var(--muted)", dashed: false, gap: true }] : []),
    ...thresholds.map((item) => ({ name: `${item.label} ${numberText(item.value, locale, 8)}`, colour: item.colour, dashed: true })),
  ];

  return (
    <figure className={`chart${minimal ? " chart-minimal" : ""}`}>
      <figcaption className={minimal ? "sr-only" : undefined}>{title}</figcaption>
      {cusumScale ? (
        <div className="chart-control-row">
          <div className="range-control chart-scale-control" role="group" aria-label={t.charts.scaleSelect}>
            <button type="button" aria-pressed={cusumScale.value === "threshold"} className={cusumScale.value === "threshold" ? "is-selected" : ""} onClick={() => cusumScale.onChange("threshold")}>
              {t.charts.thresholdView}
            </button>
            <button type="button" aria-pressed={cusumScale.value === "full"} className={cusumScale.value === "full" ? "is-selected" : ""} onClick={() => cusumScale.onChange("full")}>
              {t.charts.fullRange}
            </button>
          </div>
          {cusumScale.value === "threshold" && cusumScale.overflow ? (
            <p className="chart-overflow-note" role="status">
              {t.charts.valuesAboveRange(cusumScale.overflow.count, rawScoreText(cusumScale.overflow.maximum, locale))}
            </p>
          ) : null}
        </div>
      ) : null}
      {legendItems.length > 1 || thresholds.length ? (
        <ul className="chart-legend" aria-label={t.charts.legend}>
          {legendItems.map((item, index) => (
            <li key={`${item.name}-${index}`}>
              <span className={`chart-legend-mark${item.dashed ? " is-dashed" : ""}${"band" in item && item.band ? " is-band" : ""}${"marker" in item && item.marker ? " is-marker" : ""}${"gap" in item && item.gap ? " is-gap" : ""}`} style={{ "--legend-colour": item.colour } as CSSProperties} aria-hidden="true" />
              <span>{item.name}</span>
            </li>
          ))}
        </ul>
      ) : null}
      {data.length ? (
        <ResponsiveContainer width="100%" height={height} onResize={(width) => setChartWidth((current) => Math.abs(current - width) > 16 ? width : current)}>
          <ComposedChart data={data} margin={{ top: 10, right: 12, bottom: 0, left: 0 }}>
            <CartesianGrid stroke="var(--grid)" vertical={false} />
            {shading.map((event) => (
              <ReferenceArea
                key={`${event.state}-${event.from}`}
                x1={event.from}
                x2={event.to}
                fill={event.state === "ALARM" ? "var(--alarm)" : "var(--warning)"}
                fillOpacity={0.08}
                ifOverflow="extendDomain"
              />
            ))}
            {stateMarkers.map((marker) => (
              <ReferenceLine
                key={`${marker.state}-${marker.t}`}
                x={marker.t}
                stroke={stateColour(marker.state)}
                strokeDasharray="2 4"
                strokeOpacity={0.85}
                label={{ value: t.states[marker.state], position: "insideTop", fill: stateColour(marker.state), fontSize: 8 }}
              />
            ))}
            {band ? (
              <Area
                dataKey="band"
                name={band.name}
                stroke="none"
                fill={band.colour}
                fillOpacity={0.12}
                isAnimationActive={false}
                connectNulls={false}
              />
            ) : null}
            {thresholds.map((threshold) => (
              <ReferenceLine
                key={threshold.label}
                y={threshold.value}
                stroke={threshold.colour}
                strokeDasharray="4 4"
                label={{ value: `${threshold.label} ${numberText(threshold.value, locale, 8)}`, position: "insideTopRight", fill: threshold.colour, fontSize: 10 }}
              />
            ))}
            <XAxis
              dataKey="t"
              type="number"
              scale="time"
              domain={["dataMin", "dataMax"]}
              tickFormatter={time}
              tickCount={tickCount}
              minTickGap={chartWidth < 560 ? 36 : 52}
              interval="preserveStartEnd"
              stroke="var(--muted)"
              fontSize={11}
            />
            <YAxis
              domain={domain ?? [0, "auto"]}
              allowDataOverflow={cusumScale?.value === "threshold"}
              stroke="var(--muted)"
              fontSize={11}
              width={48}
              tickFormatter={(value) => numberText(Number(value), locale, decimals)}
            />
            <Tooltip
              labelFormatter={(value) => stamp(Number(value))}
              formatter={(value, name) => {
                if (Array.isArray(value)) return [`${numberText(Number(value[0]), locale)}–${numberText(Number(value[1]), locale)} ${unit}`.trim(), name];
                const formatted = typeof value === "number"
                  ? String(name) === t.facts.score ? rawScoreText(value, locale) : numberText(value, locale, Math.max(decimals, 2))
                  : "—";
                return [`${formatted} ${unit}`.trim(), name];
              }}
              contentStyle={{ background: "var(--panel-raised)", border: "1px solid var(--line)", borderRadius: 7, fontSize: 11 }}
              labelStyle={{ color: "var(--text)", marginBottom: 4 }}
              itemStyle={{ color: "var(--secondary)" }}
            />
            {series.map((item) => (
              <Line
                key={item.key}
                type="linear"
                dataKey={item.key}
                name={item.name}
                stroke={item.colour}
                strokeWidth={item.dashed ? 1.4 : 2}
                strokeDasharray={item.dashed ? "5 4" : undefined}
                dot={false}
                isAnimationActive={false}
                connectNulls={false}
              />
            ))}
          </ComposedChart>
        </ResponsiveContainer>
      ) : <p className="empty">{t.charts.empty}</p>}
    </figure>
  );
}

const OVERVIEW_METRICS = ["cusum", "speed", "active", "organisms"] as const;
type OverviewMetric = (typeof OVERVIEW_METRICS)[number];

function metricLabel(metric: OverviewMetric, t: ReturnType<typeof useLang>["t"]): string {
  return t.charts.metricTabs[metric];
}

function metricValue(reading: Reading | undefined, metric: OverviewMetric): number | null {
  if (!reading) return null;
  if (metric === "cusum") return reading.score;
  if (metric === "speed") return reading.speed;
  if (metric === "active") return reading.active_fraction === null ? null : reading.active_fraction * 100;
  return reading.n_tracks;
}

function formatMetric(value: number | null, locale: string, unit = "", digits = 2): string {
  return value === null || !Number.isFinite(value) ? "—" : `${numberText(value, locale, digits)}${unit ? ` ${unit}` : ""}`;
}

export function OverviewAnalytics({ readings, range }: { readings: Reading[]; range: RangeKey }) {
  const { t } = useLang();
  const [metric, setMetric] = useState<OverviewMetric>("cusum");
  const [cusumScale, setCusumScale] = useState<CusumScaleMode>("threshold");
  const limits = useMemo(() => thresholdsOf(readings), [readings]);
  const overflow = useMemo(() => scoreOverflow(readings), [readings]);
  const data = useMemo(() => downsample(readings), [readings]);
  const shading = useMemo(() => stateBands(readings), [readings]);
  const transitions = useMemo(() => stateTransitions(readings), [readings]);
  const hasSpread = readings.some(hasReferenceSpread);
  const latest = readings[readings.length - 1];
  const unit = latest?.unit ?? "mm";
  const values = readings.map((reading) => metricValue(reading, metric)).filter((value): value is number => value !== null && Number.isFinite(value));
  const extrema = values.reduce<{ minimum: number | null; maximum: number | null }>((result, value) => ({
    minimum: result.minimum === null ? value : Math.min(result.minimum, value),
    maximum: result.maximum === null ? value : Math.max(result.maximum, value),
  }), { minimum: null, maximum: null });
  const { minimum, maximum } = extrema;
  const current = metricValue(latest, metric);
  const activeSeries: Series[] = metric === "cusum"
    ? [{ key: "score", name: t.facts.score, colour: "var(--series-3)" }]
    : metric === "speed"
      ? [
          { key: "speed", name: t.charts.observedMedian, colour: "var(--series-1)" },
          { key: "base", name: t.charts.cleanWaterReference, colour: "var(--muted)", dashed: true },
        ]
      : metric === "active"
        ? [{ key: "active", name: t.facts.active, colour: "var(--series-2)" }]
        : [
            { key: "tracked", name: t.charts.tracked, colour: "var(--series-5)" },
            { key: "visible", name: t.charts.visible, colour: "var(--muted)", dashed: true },
          ];
  const title = metric === "cusum"
    ? t.charts.score
    : metric === "speed"
      ? t.charts.speed(unit)
      : metric === "active"
        ? t.charts.active
        : t.charts.animals;
  const chartUnit = metric === "speed" ? `${unit}/s` : metric === "active" ? "%" : "";
  const selectedDomain: [number | "auto", number | "auto"] = metric === "active"
    ? [0, 100]
    : metric === "cusum"
      ? [0, cusumScale === "threshold" ? CUSUM_THRESHOLD_MAX : Math.max(maximum ?? 0, 0.001)]
      : [0, "auto"];
  const summary = metric === "cusum"
    ? [
        { label: t.charts.current, value: formatMetric(current, t.locale) },
        { label: t.charts.warningThreshold, value: numberText(limits.warning, t.locale, 8) },
        { label: t.charts.alarmThreshold, value: numberText(limits.alarm, t.locale, 8) },
        { label: t.charts.samples, value: values.length.toLocaleString(t.locale) },
      ]
    : metric === "speed"
      ? [
          { label: t.charts.current, value: formatMetric(current, t.locale, chartUnit) },
          { label: t.charts.baseline, value: formatMetric(latest?.speed_baseline ?? null, t.locale, chartUnit) },
          { label: t.charts.minimum, value: formatMetric(minimum, t.locale, chartUnit) },
          { label: t.charts.maximum, value: formatMetric(maximum, t.locale, chartUnit) },
        ]
      : metric === "active"
        ? [
            { label: t.charts.current, value: formatMetric(current, t.locale, "%", 1) },
            { label: t.charts.minimum, value: formatMetric(minimum, t.locale, "%", 1) },
            { label: t.charts.maximum, value: formatMetric(maximum, t.locale, "%", 1) },
            { label: t.charts.samples, value: values.length.toLocaleString(t.locale) },
          ]
        : [
            { label: t.charts.current, value: `${t.charts.tracked} ${formatMetric(latest?.n_tracks ?? null, t.locale, "", 0)} · ${t.charts.visible} ${formatMetric(latest?.n_detected ?? null, t.locale, "", 0)}` },
            { label: t.charts.minimumTracked, value: formatMetric(minimum, t.locale, "", 0) },
            { label: t.charts.maximumTracked, value: formatMetric(maximum, t.locale, "", 0) },
            { label: t.charts.samples, value: values.length.toLocaleString(t.locale) },
          ];

  return (
    <div className="overview-analytics">
      <div className="analytics-metric-tabs" role="group" aria-label={t.charts.metricSelect}>
        {OVERVIEW_METRICS.map((item) => (
          <button key={item} type="button" aria-pressed={metric === item} className={metric === item ? "is-selected" : ""} onClick={() => setMetric(item)}>
            {metricLabel(item, t)}
          </button>
        ))}
      </div>
      <dl className="analytics-metric-summary" aria-label={t.charts.summary}>
        {summary.map((item) => (
          <div key={item.label}>
            <dt>{item.label}</dt>
            <dd>{item.value}</dd>
          </div>
        ))}
      </dl>
      <div key={`${metric}-${range}`} className="overview-chart-stage">
        <Chart
          title={title}
          data={data}
          series={activeSeries}
          unit={chartUnit}
          shading={shading}
          locale={t.locale}
          range={range}
          domain={selectedDomain}
          band={metric === "speed" && hasSpread ? { name: t.charts.referenceRange, colour: "var(--series-1)" } : undefined}
          stateMarkers={metric === "speed" ? transitions : undefined}
          thresholds={metric === "cusum" ? [
            { value: limits.warning, label: t.charts.warning, colour: "var(--warning)" },
            { value: limits.alarm, label: t.charts.alarm, colour: "var(--alarm)" },
          ] : []}
          cusumScale={metric === "cusum" ? { value: cusumScale, onChange: setCusumScale, overflow } : undefined}
          height={300}
          minimal
        />
      </div>
    </div>
  );
}

export function Charts({ readings, range = "6h" }: { readings: Reading[]; range?: RangeKey }) {
  const limits = useMemo(() => thresholdsOf(readings), [readings]);
  const [cusumScale, setCusumScale] = useState<CusumScaleMode>("threshold");
  const overflow = useMemo(() => scoreOverflow(readings), [readings]);
  const data = useMemo(() => downsample(readings), [readings]);
  const shading = useMemo(() => stateBands(readings), [readings]);
  const transitions = useMemo(() => stateTransitions(readings), [readings]);
  const hasReferenceRange = readings.some(hasReferenceSpread);
  const hasTemp = useMemo(() => readings.some((reading) => reading.temp_c !== null), [readings]);
  const unit = readings[readings.length - 1]?.unit ?? "mm";
  const { t } = useLang();
  const common = { data, shading, locale: t.locale, range };
  const scoreMaximum = readings.reduce((maximum, reading) => Math.max(maximum, reading.score ?? 0), 0);

  if (!readings.length) return <p className="empty">{t.charts.empty}</p>;
  return (
    <div className="charts">
      <Chart
        title={t.charts.speed(unit)}
        unit={`${unit}/s`}
        series={[
          { key: "speed", name: t.charts.observedMedian, colour: "var(--series-1)" },
          { key: "base", name: t.charts.cleanWaterReference, colour: "var(--muted)", dashed: true },
        ]}
        band={hasReferenceRange ? { name: t.charts.referenceRange, colour: "var(--series-1)" } : undefined}
        stateMarkers={transitions}
        height={240}
        {...common}
      />
      <Chart
        title={t.charts.active}
        unit="%"
        series={[{ key: "active", name: t.facts.active, colour: "var(--series-2)" }]}
        domain={[0, 100]}
        {...common}
      />
      <Chart
        title={t.charts.score}
        unit=""
        series={[{ key: "score", name: t.facts.score, colour: "var(--series-3)" }]}
        domain={[0, cusumScale === "threshold" ? CUSUM_THRESHOLD_MAX : scoreMaximum || CUSUM_THRESHOLD_MAX]}
        thresholds={[
          { value: limits.warning, label: t.charts.warning, colour: "var(--warning)" },
          { value: limits.alarm, label: t.charts.alarm, colour: "var(--alarm)" },
        ]}
        cusumScale={{ value: cusumScale, onChange: setCusumScale, overflow }}
        height={300}
        {...common}
      />
      {hasTemp ? (
        <Chart
          title={t.charts.temp}
          unit="°C"
          series={[{ key: "temp", name: t.facts.temp, colour: "var(--series-4)" }]}
          domain={["auto", "auto"]}
          height={180}
          {...common}
        />
      ) : null}
      <Chart
        title={t.charts.animals}
        unit="count"
        series={[
          { key: "tracked", name: t.charts.tracked, colour: "var(--series-5)" },
          { key: "visible", name: t.charts.visible, colour: "var(--muted)", dashed: true },
        ]}
        height={180}
        {...common}
      />
    </div>
  );
}

/** The readings in view as a CSV file download. */
export function downloadCsv(readings: Reading[], filename: string) {
  const columns: (keyof Reading)[] = [
    "ts", "state", "score", "reason", "speed", "unit", "speed_baseline", "speed_sigma", "active_fraction",
    "n_tracks", "n_detected", "mean_y", "temp_c", "fps", "window_s", "mcu_state", "h_warning", "h_alarm", "received_at",
  ];
  const cell = (v: unknown) => {
    if (v === null || v === undefined) return "";
    const s = String(v);
    return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  };
  const csv = [columns.join(","), ...readings.map((r) => columns.map((c) => cell(r[c])).join(","))].join("\n");
  const url = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}
