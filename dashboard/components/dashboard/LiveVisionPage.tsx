"use client";

import { Camera, CircleDashed, Focus, ScanLine } from "lucide-react";

import { CameraPanel } from "@/components/CameraPanel";
import { LiveCamera } from "@/components/LiveCamera";
import { useCopy } from "@/lib/copy";
import { useDashboard } from "@/lib/dashboard-context";
import { formatValue } from "@/lib/presentation";

export function LiveVisionPage() {
  const { ui } = useCopy();
  const { data, device, latest, snapshot, now, isTelemetryFresh } = useDashboard();

  return (
    <>
      <div className="page-heading"><p className="page-eyebrow">{device?.name ?? "AquaSentinel"}</p><h2>{ui.liveTitle}</h2><p>{ui.liveSubtitle}</p></div>
      <div className="live-vision-grid">
        <section className="panel-card live-image-card">
          <div className="panel-heading"><div><p className="panel-eyebrow">{ui.cameraConnection}</p><h2>{ui.liveTitle}</h2></div><span className={`connection-pill${isTelemetryFresh ? " is-connected" : ""}`}><span className="connection-dot" aria-hidden="true" />{isTelemetryFresh ? ui.reported : ui.unknown}</span></div>
          <CameraPanel snapshot={snapshot} demo={data.mode === "demo"} now={now} />
          <p className="panel-note">{ui.cameraUnavailable}</p>
        </section>
        <section className="panel-card live-metrics-card">
          <div className="panel-heading"><div><p className="panel-eyebrow">{ui.lastFrame}</p><h2>{ui.current}</h2></div><CircleDashed size={18} aria-hidden="true" /></div>
          <div className="live-metric-list">
            <div><span><Camera size={16} aria-hidden="true" />{ui.cameraRate}</span><strong>{formatValue(latest?.fps, 0)} <small>{latest?.fps == null ? "" : "FPS"}</small></strong></div>
            <div><span><ScanLine size={16} aria-hidden="true" />{ui.tracked}</span><strong>{formatValue(latest?.n_tracks, 0)}</strong></div>
            <div><span><Focus size={16} aria-hidden="true" />{ui.visible}</span><strong>{formatValue(latest?.n_detected, 0)}</strong></div>
            <div><span><CircleDashed size={16} aria-hidden="true" />{ui.lastTelemetry}</span><strong>{latest ? new Date(latest.ts).toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit", second: "2-digit" }) : "—"}</strong></div>
          </div>
          <div className="overlay-unavailable"><strong>{ui.unavailableFeatures}</strong><p>{ui.overlayUnavailable}</p></div>
        </section>
      </div>
      <section className="panel-card live-stream-panel">
        <div className="panel-heading"><div><p className="panel-eyebrow">NETWORK STREAM</p><h2>{ui.cameraConnection}</h2></div><span className="panel-tag">DIRECT · NO PROXY</span></div>
        <p className="panel-note">The browser can display a local stream only when it is reachable from this browser. No public proxy is added; mixed-content browser rules still apply.</p>
        <LiveCamera />
      </section>
    </>
  );
}
