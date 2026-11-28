"use client";

import { useMemo } from "react";
import Link from "next/link";
import { Activity, ArrowUpRight, Camera, Download, Gauge, HeartPulse, Thermometer } from "lucide-react";

import { CameraPanel } from "@/components/CameraPanel";
import { downloadCsv, OverviewAnalytics } from "@/components/Charts";
import { EventLog } from "@/components/EventLog";
import { ResetControl } from "@/components/ResetControl";
import { useCopy } from "@/lib/copy";
import { useDashboard } from "@/lib/dashboard-context";
import { translateReason, useLang } from "@/lib/i18n";
import { formatScore, formatValue } from "@/lib/presentation";
import { thresholdsOf } from "@/lib/types";
import { FluidSystemDiagram } from "./FluidSystemDiagram";
import { MetricCard } from "./MetricCard";
import { RangeControl } from "./RangeControl";

export function OverviewPage() {
  const { ui } = useCopy();
  const { t } = useLang();
  const { device, latest, data, snapshot, now, range, deviceId, team, online, isTelemetryFresh } = useDashboard();
  const thresholds = useMemo(() => thresholdsOf(data.readings), [data.readings]);
  const scoreProgress = latest?.score == null ? null : Math.min(1, latest.score / thresholds.displayMax);
  const baselineDelta = latest?.speed != null && latest.speed_baseline != null && latest.speed_baseline > 0
    ? ((latest.speed - latest.speed_baseline) / latest.speed_baseline) * 100
    : null;
  const csvName = `aquasentinel_${device?.name ?? "device"}_${range}_${new Date().toISOString().slice(0, 10)}.csv`;
  const recentEvents = useMemo(() => [...data.events].sort((a, b) => Date.parse(b.ts) - Date.parse(a.ts)).slice(0, 4), [data.events]);

  return (
    <>
      <div className="page-heading-row">
        <div className="page-heading">
          <p className="page-eyebrow">{device?.location ? translateReason(device.location, t) : "AquaSentinel / monitoring"}</p>
          <h2>{ui.overviewTitle}</h2>
          <p>{ui.overviewSubtitle}</p>
        </div>
        <div className="page-heading-actions">
          <RangeControl />
          {data.readings.length ? (
            <button className="action-button" type="button" onClick={() => downloadCsv(data.readings, csvName)}>
              <Download size={15} aria-hidden="true" />{ui.exportCsv}
            </button>
          ) : null}
        </div>
      </div>

      {team.status === "member" ? <ResetControl deviceId={deviceId} latest={latest} events={data.events} online={online} now={now} /> : null}

      <section className="metric-grid" aria-label={ui.latestMetrics}>
        <MetricCard
          label={ui.score}
          value={formatScore(latest?.score, thresholds.displayMax)}
          detail={<span>{ui.warning} {thresholds.warning} <i aria-hidden="true">·</i> {ui.alarm} {thresholds.alarm}</span>}
          values={data.readings.slice(-24).map((reading) => reading.score)}
          progress={scoreProgress}
          accent={latest?.state === "ALARM" ? "red" : latest?.state === "WARNING" ? "amber" : "aqua"}
          icon={<Activity size={17} />}
        />
        <MetricCard
          label={ui.velocity}
          value={formatValue(latest?.speed, 2)}
          unit={latest?.unit ? `${latest.unit}/s` : undefined}
          detail={<span>{ui.baseline} {formatValue(latest?.speed_baseline, 2, latest?.unit ? ` ${latest.unit}/s` : "")}{baselineDelta == null ? "" : ` · ${baselineDelta > 0 ? "+" : ""}${baselineDelta.toFixed(0)}%`}</span>}
          values={data.readings.slice(-24).map((reading) => reading.speed)}
          accent="aqua"
          icon={<Gauge size={17} aria-hidden="true" />}
        />
        <MetricCard
          label={ui.activeRatio}
          value={latest?.active_fraction == null ? "—" : `${Math.round(latest.active_fraction * 100)}%`}
          detail={<span>{ui.tracked}: {latest?.n_tracks ?? "—"}</span>}
          values={data.readings.slice(-24).map((reading) => reading.active_fraction == null ? null : reading.active_fraction * 100)}
          accent="blue"
          icon={<HeartPulse size={17} />}
        />
        <MetricCard
          label={ui.tracked}
          value={formatValue(latest?.n_tracks, 0)}
          detail={<span>{ui.visible}: {formatValue(latest?.n_detected, 0)}</span>}
          values={data.readings.slice(-24).map((reading) => reading.n_tracks)}
          accent="violet"
          icon={<Camera size={17} />}
        />
        <MetricCard
          label={ui.temperature}
          value={formatValue(latest?.temp_c, 1)}
          unit={latest?.temp_c == null ? undefined : "°C"}
          detail={<span>{latest?.temp_c == null ? ui.unavailable : `${ui.lastTelemetry} · ${isTelemetryFresh ? ui.current : ui.staleValue}`}</span>}
          values={data.readings.slice(-24).map((reading) => reading.temp_c)}
          accent="blue"
          icon={<Thermometer size={17} />}
        />
        <MetricCard
          label={ui.cameraRate}
          value={formatValue(latest?.fps, 0)}
          unit={latest?.fps == null ? undefined : "FPS"}
          detail={<span>{latest ? new Date(latest.ts).toLocaleTimeString(t.locale, { hour: "2-digit", minute: "2-digit", second: "2-digit" }) : ui.noTelemetry}</span>}
          values={data.readings.slice(-24).map((reading) => reading.fps)}
          accent="amber"
          icon={<Camera size={17} aria-hidden="true" />}
        />
      </section>

      <div className="overview-grid">
        <section className="panel-card overview-chart-panel">
          <div className="panel-heading">
            <div><p className="panel-eyebrow">{ui.analyticsTitle}</p><h2>{t.behaviour}</h2></div>
            <span className="panel-range-label">{ui.ranges[range]}</span>
          </div>
          {data.status === "loading" ? <div className="loading-panel" role="status">{ui.loading}</div> : <OverviewAnalytics readings={data.readings} range={range} />}
        </section>
        <div className="overview-side-column">
          <section className="panel-card overview-camera-panel">
            <div className="panel-heading">
              <div><p className="panel-eyebrow">{ui.cameraConnection}</p><h2>{ui.liveTitle}</h2></div>
              <span className={`camera-fps${isTelemetryFresh ? " is-fresh" : ""}`}>{formatValue(latest?.fps, 0)} <small>FPS</small></span>
            </div>
            <CameraPanel snapshot={snapshot} demo={data.mode === "demo"} now={now} />
            <Link className="panel-inline-link" href="/dashboard/live">
              {ui.openLiveVision}<ArrowUpRight size={13} aria-hidden="true" />
            </Link>
          </section>
          <section className="panel-card overview-events-panel">
            <div className="panel-heading">
              <div><p className="panel-eyebrow">{ui.system}</p><h2>{t.events}</h2></div>
              <Link className="panel-inline-link" href="/dashboard/logs">
                {ui.viewAllEvents}<ArrowUpRight size={13} aria-hidden="true" />
              </Link>
            </div>
            <EventLog events={recentEvents} />
          </section>
        </div>
      </div>
      <FluidSystemDiagram />
      <p className="scientific-footnote"><span aria-hidden="true">i</span>{ui.withinBaseline}</p>
    </>
  );
}


