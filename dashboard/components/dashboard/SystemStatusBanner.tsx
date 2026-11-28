"use client";

import { AlertTriangle, CheckCircle2, CircleDashed, CircleOff, ShieldAlert } from "lucide-react";

import { useCopy } from "@/lib/copy";
import { useDashboard } from "@/lib/dashboard-context";
import { valveDisplayState } from "@/lib/presentation";
import { useLang } from "@/lib/i18n";

function systemState(latestState: string | undefined, mcuState: string | null | undefined, fresh: boolean, loading: boolean) {
  if (loading) return "CONNECTING";
  if (!fresh) return "OFFLINE";
  if (mcuState === "FAILSAFE") return "FAILSAFE";
  return latestState ?? "NO_DATA";
}

export function SystemStatusBanner() {
  const { ui } = useCopy();
  const { t } = useLang();
  const { data, latest, seenAt, now, isTelemetryFresh, isRealtimeConnected } = useDashboard();
  const valve = valveDisplayState(latest?.mcu_state, isTelemetryFresh);
  const transition = data.events.find((event) => ["LEARNING", "NORMAL", "WARNING", "ALARM", "NO_DATA", "MCU_NORMAL", "MCU_ALARM", "MCU_FAILSAFE", "MONITOR_LOST", "MONITOR_OK"].includes(event.type));
  const valveLabel = valve === "OPEN" ? ui.open : valve === "CLOSED" ? ui.closed : ui.unknown;
  const state = systemState(latest?.state, latest?.mcu_state, isTelemetryFresh, data.status === "loading");
  const key = state.toLowerCase().replace(" ", "-");
  const Icon = state === "ALARM" || state === "FAILSAFE" ? ShieldAlert
    : state === "WARNING" ? AlertTriangle
      : state === "OFFLINE" || state === "NO_DATA" ? CircleOff
        : state === "CONNECTING" ? CircleDashed
          : CheckCircle2;
  const statusLabel = state === "NORMAL" ? ui.normal
    : state === "WARNING" ? ui.warning
      : state === "ALARM" ? ui.alarm
        : state === "FAILSAFE" ? ui.failsafe
          : state === "LEARNING" ? ui.learning
            : state === "OFFLINE" ? ui.offline
              : state === "CONNECTING" ? ui.reconnecting
                : ui.noDataState;
  const explanation = !isTelemetryFresh
    ? (data.status === "loading" ? ui.connectingMessage : ui.staleMessage)
    : latest?.mcu_state === "FAILSAFE"
      ? ui.failsafeMessage
      : latest?.state === "ALARM"
        ? ui.alarmMessage
        : latest?.state === "WARNING"
          ? ui.warningMessage
          : ui.withinBaseline;
  const seenText = seenAt
    ? new Date(seenAt).toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit", second: "2-digit" })
    : ui.noTelemetry;
  const ageSeconds = seenAt ? Math.max(0, Math.round((now - Date.parse(seenAt)) / 1000)) : null;

  return (
    <section className={`system-status system-status-${key}`} aria-label={ui.systemStatus} aria-live="polite">
      <div className="system-status-icon"><Icon size={20} strokeWidth={1.8} aria-hidden="true" /></div>
      <div className="system-status-copy">
        <div className="system-status-heading">
          <span className="system-status-kicker">{ui.systemStatus}</span>
          <span className={`system-status-state state-label-${key}`}>{statusLabel}</span>
          {latest ? <span className="biological-status-chip"><strong>{ui.biologicalState}</strong> {isTelemetryFresh ? t.states[latest.state] : `${ui.staleValue}: ${t.states[latest.state]}`}</span> : null}
        </div>
        <p>{explanation}</p>
      </div>
      <div className="system-status-meta">
        <span className={`connection-pill${isRealtimeConnected ? " is-connected" : ""}`}>
          <span className="connection-dot" aria-hidden="true" />
          {data.mode === "demo" ? ui.demoConnection : data.status === "loading" ? ui.reconnecting : isRealtimeConnected ? ui.connected : isTelemetryFresh ? ui.reconnecting : ui.offline}
        </span>
        <span className="system-status-actuator">{ui.valve} · {valveLabel}</span>
        <span className="system-status-time" title={seenAt ?? undefined}>
          {ui.lastTelemetry} · {ageSeconds === null ? ui.noTelemetry : `${seenText} · ${ageSeconds}s`}
        </span>
        <span className="system-status-time" title={transition?.ts}>
          {ui.lastTransition} · {transition ? new Date(transition.ts).toLocaleTimeString(t.locale, { hour: "2-digit", minute: "2-digit", second: "2-digit" }) : ui.notAvailable}
        </span>
      </div>
    </section>
  );
}
