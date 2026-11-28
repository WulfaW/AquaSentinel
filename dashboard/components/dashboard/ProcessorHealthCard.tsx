import { Activity, Camera, Cpu, Database, HeartPulse, Thermometer } from "lucide-react";

import type { Reading } from "@/lib/types";
import { pumpDisplayState, valveDisplayState } from "@/lib/presentation";

export function ProcessorHealthCard({
  title,
  model,
  kind,
  latest,
  fresh,
  connected,
  demo,
  ui,
}: {
  title: string;
  model: string;
  kind: "linux" | "mcu";
  latest: Reading | null;
  fresh: boolean;
  connected: boolean;
  demo: boolean;
  ui: ReturnType<typeof import("@/lib/copy").useCopy>["ui"];
}) {
  const valve = valveDisplayState(latest?.mcu_state, fresh);
  const pump = pumpDisplayState(latest?.mcu_state, fresh);
  const items = kind === "linux"
    ? [
        { label: ui.connection, value: demo ? ui.demoConnection : connected ? ui.connected : fresh ? ui.reconnecting : ui.offline, icon: <Activity size={16} aria-hidden="true" /> },
        { label: ui.cameraRate, value: latest?.fps == null || !fresh ? "—" : `${latest.fps.toFixed(0)} FPS`, icon: <Camera size={16} aria-hidden="true" /> },
        { label: ui.realtimeChannel, value: demo ? ui.unavailable : connected ? ui.connected : ui.unavailable, icon: <Database size={16} aria-hidden="true" /> },
        { label: ui.applicationUptime, value: ui.uptimeUnavailable, icon: <Cpu size={16} aria-hidden="true" /> },
      ]
    : [
        { label: ui.heartbeat, value: latest?.mcu_state && fresh ? latest.mcu_state : ui.unknown, icon: <HeartPulse size={16} aria-hidden="true" /> },
        { label: ui.valve, value: valve === "OPEN" ? ui.open : valve === "CLOSED" ? ui.closed : ui.unknown, icon: <Activity size={16} aria-hidden="true" /> },
        { label: ui.temperatureSensor, value: latest?.temp_c != null && fresh ? `${latest.temp_c.toFixed(1)} °C` : ui.unavailable, icon: <Thermometer size={16} aria-hidden="true" /> },
        { label: ui.pump, value: pump === "RUNNING" ? ui.running : pump === "STOPPED" ? ui.stopped : ui.unknown, icon: <Cpu size={16} aria-hidden="true" /> },
      ];

  return (
    <article className="processor-card">
      <div className="processor-card-head">
        <span className={`processor-chip processor-chip-${kind}`}><Cpu size={19} aria-hidden="true" /></span>
        <div><p>{kind === "linux" ? "COMPUTE" : "SAFETY CONTROL"}</p><h3>{title}</h3><span>{model}</span></div>
        <span className={`processor-status${fresh ? " is-fresh" : ""}`}><span />{fresh ? ui.reported : ui.unknown}</span>
      </div>
      <div className="processor-metrics">
        {items.map((item) => (
          <div className="processor-metric" key={item.label}>
            <span className="processor-metric-icon">{item.icon}</span>
            <span className="processor-metric-label">{item.label}</span>
            <strong>{item.value}</strong>
          </div>
        ))}
      </div>
      <p className="processor-footnote">{kind === "mcu" ? ui.notDeviceVerified : ui.unavailableFeatures}</p>
    </article>
  );
}
