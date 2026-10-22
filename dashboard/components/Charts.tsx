"use client";

import { useMemo } from "react";
import {
  CartesianGrid,
  Line,
  LineChart,
  ReferenceArea,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { useLang } from "@/lib/i18n";
import type { Reading } from "@/lib/types";
import { ALARM_SCORE, SCORE_DISPLAY_MAX, WARNING_SCORE } from "@/lib/types";

const MAX_POINTS = 1500;

interface Point {
  t: number;
  speed: number | null;
  active: number | null;
  score: number | null;
}

/** Average into at most MAX_POINTS buckets so long ranges stay fast to draw. */
function downsample(readings: Reading[]): Point[] {
  const points = readings.map((r) => ({
    t: Date.parse(r.ts),
    speed: r.speed,
    active: r.active_fraction === null ? null : r.active_fraction * 100,
    score: r.score === null ? null : Math.min(r.score, SCORE_DISPLAY_MAX),
  }));
  if (points.length <= MAX_POINTS) return points;
  const size = Math.ceil(points.length / MAX_POINTS);
  const out: Point[] = [];
  for (let i = 0; i < points.length; i += size) {
    const chunk = points.slice(i, i + size);
    const mean = (k: "speed" | "active" | "score") => {
      const vals = chunk.map((p) => p[k]).filter((v): v is number => v !== null);
      return vals.length ? vals.reduce((a, b) => a + b, 0) / vals.length : null;
    };
    out.push({ t: chunk[chunk.length - 1].t, speed: mean("speed"), active: mean("active"), score: mean("score") });
  }
  return out;
}

/** Contiguous WARNING / ALARM periods, drawn as shaded bands. */
function bands(readings: Reading[]): { from: number; to: number; state: string }[] {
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


function Chart({
  title,
  data,
  dataKey,
  unit,
  colour,
  shading,
  domain,
  thresholds = [],
  locale,
}: {
  title: string;
  data: Point[];
  dataKey: keyof Point;
  unit: string;
  colour: string;
  shading: { from: number; to: number; state: string }[];
  domain?: [number, number | "auto"];
  thresholds?: { value: number; label: string; colour: string }[];
  locale: string;
}) {
  const time = (t: number) => new Date(t).toLocaleTimeString(locale, { hour: "2-digit", minute: "2-digit" });
  const stamp = (t: number) => new Date(t).toLocaleString(locale, { dateStyle: "short", timeStyle: "medium" });
  return (
    <figure className="chart">
      <figcaption>{title}</figcaption>
      <ResponsiveContainer width="100%" height={200}>
        <LineChart data={data} margin={{ top: 8, right: 16, bottom: 0, left: 0 }}>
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
            formatter={(v) => [typeof v === "number" ? `${v.toFixed(2)} ${unit}` : "–", title]}
            contentStyle={{ background: "var(--panel)", border: "1px solid var(--border)" }}
          />
          <Line
            type="monotone"
            dataKey={dataKey}
            stroke={colour}
            strokeWidth={1.6}
            dot={false}
            isAnimationActive={false}
            connectNulls
          />
        </LineChart>
      </ResponsiveContainer>
    </figure>
  );
}

export function Charts({ readings }: { readings: Reading[] }) {
  const data = useMemo(() => downsample(readings), [readings]);
  const shading = useMemo(() => bands(readings), [readings]);
  const unit = readings[readings.length - 1]?.unit ?? "mm";
  const { t } = useLang();
  const common = { data, shading, locale: t.locale };

  if (!readings.length) return <p className="empty">{t.charts.empty}</p>;
  return (
    <div className="charts">
      <Chart title={t.charts.speed(unit)} dataKey="speed" unit={`${unit}/s`} colour="var(--series-1)" {...common} />
      <Chart title={t.charts.active} dataKey="active" unit="%" colour="var(--series-2)" domain={[0, 100]}
             {...common} />
      <Chart title={t.charts.score(SCORE_DISPLAY_MAX)} dataKey="score" unit="" colour="var(--series-3)"
             domain={[0, SCORE_DISPLAY_MAX]} {...common}
             thresholds={[
               { value: WARNING_SCORE, label: t.charts.warning, colour: "var(--warning)" },
               { value: ALARM_SCORE, label: t.charts.alarm, colour: "var(--alarm)" },
             ]} />
    </div>
  );
}
