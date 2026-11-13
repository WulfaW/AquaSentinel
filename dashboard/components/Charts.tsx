"use client";

import { useMemo } from "react";
import {
  Area,
  CartesianGrid,
  ComposedChart,
  Legend,
  Line,
  ReferenceArea,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { useLang } from "@/lib/i18n";
import type { Reading } from "@/lib/types";
import { thresholdsOf } from "@/lib/types";

const MAX_POINTS = 1500;
const BAND_SIGMAS = 2; // the shaded normal range is baseline ± 2 standard deviations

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
}

type NumKey = Exclude<keyof Point, "t" | "band">;
const NUM_KEYS: NumKey[] = ["speed", "base", "active", "score", "temp", "tracked", "visible"];

function toPoint(r: Reading, scoreMax: number): Point {
  const hasBase = r.speed_baseline !== null && r.speed_sigma !== null;
  return {
    t: Date.parse(r.ts),
    speed: r.speed,
    base: hasBase ? r.speed_baseline : null,
    band: hasBase
      ? [Math.max(0, r.speed_baseline! - BAND_SIGMAS * r.speed_sigma!), r.speed_baseline! + BAND_SIGMAS * r.speed_sigma!]
      : null,
    active: r.active_fraction === null ? null : r.active_fraction * 100,
    score: r.score === null ? null : Math.min(r.score, scoreMax),
    temp: r.temp_c,
    tracked: r.n_tracks,
    visible: r.n_detected,
  };
}

function mean(values: (number | null)[]): number | null {
  const v = values.filter((x): x is number => x !== null && !Number.isNaN(x));
  return v.length ? v.reduce((a, b) => a + b, 0) / v.length : null;
}

/** Average into at most MAX_POINTS buckets so long ranges stay fast to draw. */
function downsample(readings: Reading[], scoreMax: number): Point[] {
  const points = readings.map((r) => toPoint(r, scoreMax));
  if (points.length <= MAX_POINTS) return points;
  const size = Math.ceil(points.length / MAX_POINTS);
  const out: Point[] = [];
  for (let i = 0; i < points.length; i += size) {
    const chunk = points.slice(i, i + size);
    const p = { t: chunk[chunk.length - 1].t } as Point;
    for (const k of NUM_KEYS) p[k] = mean(chunk.map((c) => c[k]));
    const lo = mean(chunk.map((c) => c.band?.[0] ?? null));
    const hi = mean(chunk.map((c) => c.band?.[1] ?? null));
    p.band = lo !== null && hi !== null ? [lo, hi] : null;
    out.push(p);
  }
  return out;
}

/** Contiguous WARNING / ALARM periods, drawn as shaded bands. */
function stateBands(readings: Reading[]): { from: number; to: number; state: string }[] {
  const out: { from: number; to: number; state: string }[] = [];
  for (const r of readings) {
    const t = Date.parse(r.ts);
    const last = out[out.length - 1];
    if (r.state === "WARNING" || r.state === "ALARM") {
      if (last && last.state === r.state && t - last.to < 60_000) last.to = t;
      else out.push({ from: t - (r.window_s ?? 10) * 1000, to: t, state: r.state });
    }
  }
  return out;
}

interface Series {
  key: keyof Point;
  name: string;
  colour: string;
  dashed?: boolean;
}

function Chart({
  title,
  data,
  series,
  unit,
  shading,
  locale,
  domain,
  band,
  thresholds = [],
  height = 200,
}: {
  title: string;
  data: Point[];
  series: Series[];
  unit: string;
  shading: { from: number; to: number; state: string }[];
  locale: string;
  domain?: [number | "auto", number | "auto"];
  band?: { name: string; colour: string };
  thresholds?: { value: number; label: string; colour: string }[];
  height?: number;
}) {
  const time = (t: number) => new Date(t).toLocaleTimeString(locale, { hour: "2-digit", minute: "2-digit" });
  const stamp = (t: number) => new Date(t).toLocaleString(locale, { dateStyle: "short", timeStyle: "medium" });
  const showLegend = series.length > 1 || band !== undefined;
  return (
    <figure className="chart">
      <figcaption>{title}</figcaption>
      <ResponsiveContainer width="100%" height={height}>
        <ComposedChart data={data} margin={{ top: 8, right: 16, bottom: 0, left: 0 }}>
          <CartesianGrid stroke="var(--grid)" vertical={false} />
          {shading.map((b) => (
            <ReferenceArea
              key={`${b.state}-${b.from}`}
              x1={b.from}
              x2={b.to}
              fill={b.state === "ALARM" ? "var(--alarm)" : "var(--warning)"}
              fillOpacity={0.15}
              ifOverflow="extendDomain"
            />
          ))}
          {band ? (
            <Area
              dataKey="band"
              name={band.name}
              stroke="none"
              fill={band.colour}
              fillOpacity={0.18}
              isAnimationActive={false}
              connectNulls={false}
            />
          ) : null}
          {thresholds.map((th) => (
            <ReferenceLine
              key={th.label}
              y={th.value}
              stroke={th.colour}
              strokeDasharray="4 4"
              label={{ value: th.label, position: "insideTopRight", fill: th.colour, fontSize: 11 }}
            />
          ))}
          <XAxis
            dataKey="t"
            type="number"
            scale="time"
            domain={["dataMin", "dataMax"]}
            tickFormatter={time}
            stroke="var(--muted)"
            fontSize={12}
          />
          <YAxis domain={domain ?? [0, "auto"]} stroke="var(--muted)" fontSize={12} width={44} />
          <Tooltip
            labelFormatter={(t) => stamp(Number(t))}
            formatter={(v, name) => {
              if (Array.isArray(v)) return [`${Number(v[0]).toFixed(2)}–${Number(v[1]).toFixed(2)} ${unit}`, name];
              return [typeof v === "number" ? `${v.toFixed(2)} ${unit}` : "–", name];
            }}
            contentStyle={{ background: "var(--panel)", border: "1px solid var(--border)" }}
          />
          {series.map((s) => (
            <Line
              key={s.key}
              type="monotone"
              dataKey={s.key}
              name={s.name}
              stroke={s.colour}
              strokeWidth={s.dashed ? 1.2 : 1.6}
              strokeDasharray={s.dashed ? "5 4" : undefined}
              dot={false}
              isAnimationActive={false}
              connectNulls={!s.dashed}
            />
          ))}
          {showLegend ? <Legend verticalAlign="top" height={22} iconSize={10} wrapperStyle={{ fontSize: 12 }} /> : null}
        </ComposedChart>
      </ResponsiveContainer>
    </figure>
  );
}

export function Charts({ readings }: { readings: Reading[] }) {
  const limits = useMemo(() => thresholdsOf(readings), [readings]);
  const data = useMemo(() => downsample(readings, limits.displayMax), [readings, limits.displayMax]);
  const shading = useMemo(() => stateBands(readings), [readings]);
  const hasTemp = useMemo(() => readings.some((r) => r.temp_c !== null), [readings]);
  const unit = readings[readings.length - 1]?.unit ?? "mm";
  const { t } = useLang();
  const common = { data, shading, locale: t.locale };

  if (!readings.length) return <p className="empty">{t.charts.empty}</p>;
  return (
    <div className="charts">
      <Chart
        title={t.charts.speed(unit)}
        unit={`${unit}/s`}
        series={[
          { key: "speed", name: t.facts.speed, colour: "var(--series-1)" },
          { key: "base", name: t.charts.baseline, colour: "var(--muted)", dashed: true },
        ]}
        band={{ name: t.charts.normalRange, colour: "var(--series-1)" }}
        height={220}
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
        title={t.charts.score(limits.displayMax)}
        unit=""
        series={[{ key: "score", name: t.facts.score, colour: "var(--series-3)" }]}
        domain={[0, limits.displayMax]}
        thresholds={[
          { value: limits.warning, label: t.charts.warning, colour: "var(--warning)" },
          { value: limits.alarm, label: t.charts.alarm, colour: "var(--alarm)" },
        ]}
        {...common}
      />
      {hasTemp ? (
        <Chart
          title={t.charts.temp}
          unit="°C"
          series={[{ key: "temp", name: t.facts.temp, colour: "var(--series-4)" }]}
          domain={["auto", "auto"]}
          height={160}
          {...common}
        />
      ) : null}
      <Chart
        title={t.charts.animals}
        unit=""
        series={[
          { key: "tracked", name: t.charts.tracked, colour: "var(--series-5)" },
          { key: "visible", name: t.charts.visible, colour: "var(--muted)", dashed: true },
        ]}
        height={160}
        {...common}
      />
    </div>
  );
}

/** The readings in view as a CSV file download. */
export function downloadCsv(readings: Reading[], filename: string) {
  const columns: (keyof Reading)[] = [
    "ts", "state", "score", "reason", "speed", "unit", "speed_baseline", "speed_sigma", "active_fraction",
    "n_tracks", "n_detected", "mean_y", "temp_c", "fps", "window_s", "mcu_state", "h_warning", "h_alarm",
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
