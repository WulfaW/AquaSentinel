"use client";

import { useId } from "react";
import { Activity, Container, Droplets, Gauge, Waves } from "lucide-react";

import { useCopy } from "@/lib/copy";
import { useDashboard } from "@/lib/dashboard-context";
import { pumpDisplayState, valveDisplayState } from "@/lib/presentation";

function statusLabel(state: string, ui: ReturnType<typeof useCopy>["ui"]) {
  if (state === "OPEN") return ui.open;
  if (state === "CLOSED") return ui.closed;
  if (state === "RUNNING") return ui.running;
  if (state === "STOPPED") return ui.stopped;
  if (state === "MONITORING") return ui.monitoringState;
  if (state === "TRACKING UNAVAILABLE") return ui.trackingUnavailable;
  return ui.unknown;
}

function FluidNode({
  title,
  state,
  note,
  icon,
  freshness,
}: {
  title: string;
  state: string;
  note: string;
  icon: React.ReactNode;
  freshness: string;
}) {
  return (
    <details className={`fluid-node node-${state.toLowerCase().replaceAll(" ", "-")}`}>
      <summary>
        <span className="fluid-node-icon">{icon}</span>
        <span className="fluid-node-title">{title}</span>
        <span className="fluid-node-status">{state}</span>
      </summary>
      <div className="fluid-node-details">
        <strong>{title}</strong>
        <span>{note}</span>
        <small>{freshness}</small>
      </div>
    </details>
  );
}

export function FluidSystemDiagram() {
  const titleId = useId();
  const { ui } = useCopy();
  const { latest, isTelemetryFresh, seenAt, data, now } = useDashboard();
  const valve = valveDisplayState(latest?.mcu_state, isTelemetryFresh);
  const pump = pumpDisplayState(latest?.mcu_state, isTelemetryFresh);
  const cell = !isTelemetryFresh ? "UNKNOWN" : latest?.n_tracks == null || latest.n_tracks < 1 ? "TRACKING UNAVAILABLE" : "MONITORING";
  const flowActive = valve === "OPEN" && pump === "RUNNING" && isTelemetryFresh;
  const freshness = seenAt
    ? `${ui.lastTelemetry}: ${new Date(seenAt).toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit", second: "2-digit" })}`
    : ui.noTelemetry;
  const mcuNote = latest?.mcu_state ? `${ui.controllerState}: ${latest.mcu_state}` : ui.unavailable;
  const formatState = (value: string) => statusLabel(value, ui);
  const reservoir = <Container size={17} strokeWidth={1.7} aria-hidden="true" />;

  return (
    <section className="panel-card fluid-panel" aria-labelledby={titleId}>
      <div className="panel-heading">
        <div>
          <p className="panel-eyebrow">{ui.prototypeFlow}</p>
          <h2 id={titleId}>{ui.prototypeFlow}</h2>
        </div>
        <span className={`flow-state${flowActive ? " is-flowing" : ""}`}><span aria-hidden="true" />{flowActive ? ui.flow : ui.flowStopped}</span>
      </div>
      <div className="fluid-path" aria-label={ui.topologyDisclaimer}>
        <FluidNode title={ui.flowComponents[0]} state={formatState("UNKNOWN")} note={ui.feedbackUnavailable} freshness={ui.unavailable} icon={reservoir} />
        <span className={`fluid-connector${flowActive ? " is-flowing" : ""}`} aria-hidden="true"><span /></span>
        <FluidNode title={ui.flowComponents[1]} state={formatState(valve)} note={ui.notDeviceVerified} freshness={freshness} icon={<Activity size={17} strokeWidth={1.7} aria-hidden="true" />} />
        <span className={`fluid-connector${flowActive ? " is-flowing" : ""}`} aria-hidden="true"><span /></span>
        <FluidNode title={ui.flowComponents[2]} state={formatState(pump)} note={ui.notDeviceVerified} freshness={freshness} icon={<Gauge size={17} strokeWidth={1.7} aria-hidden="true" />} />
        <span className={`fluid-connector${flowActive ? " is-flowing" : ""}`} aria-hidden="true"><span /></span>
        <FluidNode title={ui.flowComponents[3]} state={formatState(cell)} note={latest?.n_tracks == null ? ui.unavailable : `${latest.n_tracks} ${ui.tracked.toLowerCase()}`} freshness={freshness} icon={<Waves size={17} strokeWidth={1.7} aria-hidden="true" />} />
        <span className={`fluid-connector${flowActive ? " is-flowing" : ""}`} aria-hidden="true"><span /></span>
        <FluidNode title={ui.flowComponents[4]} state={formatState("UNKNOWN")} note={ui.feedbackUnavailable} freshness={ui.unavailable} icon={<Droplets size={17} strokeWidth={1.7} aria-hidden="true" />} />
      </div>
      <div className="fluid-panel-footer">
        <p>{ui.topologyDisclaimer}</p>
        <p>{ui.controllerNote}</p>
        {data.status === "ready" && seenAt ? <time dateTime={seenAt} title={new Date(seenAt).toLocaleString()}>{ui.lastTelemetry} · {Math.max(0, Math.round((now - Date.parse(seenAt)) / 1000))}s</time> : null}
      </div>
    </section>
  );
}
