"use client";

import type { ReactNode } from "react";
import { useId } from "react";

import { useCopy } from "@/lib/copy";
import { useDashboard } from "@/lib/dashboard-context";
import { useLang } from "@/lib/i18n";
import { pumpDisplayState, valveDisplayState } from "@/lib/presentation";

type Tone = "active" | "safe" | "unknown";

function statusLabel(state: string, ui: ReturnType<typeof useCopy>["ui"]) {
  if (state === "OPEN") return ui.open;
  if (state === "CLOSED") return ui.closed;
  if (state === "RUNNING") return ui.running;
  if (state === "STOPPED") return ui.stopped;
  if (state === "MONITORING") return ui.monitoringState;
  if (state === "TRACKING UNAVAILABLE") return ui.trackingUnavailable;
  return ui.unknown;
}

function TwinNode({
  label,
  state,
  note,
  x,
  labelY,
  stateY,
  tone = "unknown",
  className = "",
  children,
}: {
  label: string;
  state: string;
  note: string;
  x: number;
  labelY: number;
  stateY: number;
  tone?: Tone;
  className?: string;
  children: ReactNode;
}) {
  const accessibleLabel = `${label}. ${state}. ${note}`;

  return (
    <g
      className={`twin-node ${className}`}
      role="img"
      tabIndex={0}
      aria-label={accessibleLabel}
    >
      <title>{accessibleLabel}</title>
      {children}
      <text className="twin-node-label" x={x} y={labelY} textAnchor="middle">{label}</text>
      <text className={`twin-node-state tone-${tone}`} x={x} y={stateY} textAnchor="middle">{state}</text>
    </g>
  );
}

function GlassReservoir({
  x,
  y,
  width,
  height,
  port,
}: {
  x: number;
  y: number;
  width: number;
  height: number;
  port: "left" | "right" | "top" | "bottom";
}) {
  const waterY = y + height * 0.52;
  const centerX = x + width / 2;
  const centerY = y + height / 2;
  const portPath = {
    left: `M ${x - 12} ${centerY} H ${x}`,
    right: `M ${x + width} ${centerY} H ${x + width + 12}`,
    top: `M ${centerX} ${y - 12} V ${y}`,
    bottom: `M ${centerX} ${y + height} V ${y + height + 12}`,
  }[port];

  return (
    <g>
      <rect className="twin-water-fill" x={x + 4} y={waterY} width={width - 8} height={height - (waterY - y) - 4} rx="2" />
      <path className="twin-waterline" d={`M ${x + 5} ${waterY} Q ${x + width * 0.28} ${waterY - 4} ${x + width * 0.52} ${waterY} T ${x + width - 5} ${waterY}`} />
      <rect className="twin-glass" x={x} y={y} width={width} height={height} rx="7" />
      <path className="twin-tank-rim" d={`M ${x - 4} ${y + 3} H ${x + width + 4} M ${x + 8} ${y + 9} H ${x + width - 8}`} />
      <path className="twin-tank-ticks" d={`M ${x + 10} ${y + height * 0.39} h 8 M ${x + 10} ${y + height * 0.54} h 5 M ${x + 10} ${y + height * 0.69} h 8`} />
      <path className="twin-port" d={portPath} />
    </g>
  );
}

function Daphnia({ x, y, scale = 1, angle = 0 }: { x: number; y: number; scale?: number; angle?: number }) {
  return (
    <g className="twin-organism" transform={`translate(${x} ${y}) rotate(${angle}) scale(${scale})`} aria-hidden="true">
      <path className="twin-organism-body" d="M -13 2 C -12 -8 -4 -13 5 -10 C 12 -8 16 -1 12 6 C 8 12 -2 13 -9 9 C -13 7 -15 5 -13 2 Z" />
      <circle className="twin-organism-eye" cx="5" cy="-5" r="1.3" />
      <path className="twin-organism-detail" d="M -8 -8 Q -14 -16 -19 -15 M -4 -10 Q -7 -17 -12 -19 M 10 7 Q 17 11 21 15 M 8 8 L 5 16 M 3 10 L 1 17 M -2 10 L -4 16" />
    </g>
  );
}

function DesktopSchematic({
  ui,
  valveState,
  pumpState,
  cellState,
  trackCount,
  valveNote,
  pumpNote,
  chamberNote,
  flowActive,
}: {
  ui: ReturnType<typeof useCopy>["ui"];
  valveState: string;
  pumpState: string;
  cellState: string;
  trackCount: string;
  valveNote: string;
  pumpNote: string;
  chamberNote: string;
  flowActive: boolean;
}) {
  return (
    <svg className="twin-schematic twin-schematic-desktop" viewBox="0 0 1080 390" role="group" aria-label={ui.schematicDescription}>
      <title>{ui.digitalTwin}</title>
      <desc>{ui.schematicDescription}</desc>
      <path className="twin-tube-base" d="M 160 215 H 218 C 221 191 233 176 249 171 C 264 166 285 168 299 176 C 313 185 322 198 324 215 H 898" />
      <path className={`twin-flow-particles${flowActive ? " is-flowing" : ""}`} d="M 160 215 H 218 C 221 191 233 176 249 171 C 264 166 285 168 299 176 C 313 185 322 198 324 215 H 898" />
      <path className="twin-direction-mark" d="M 355 209 L 365 215 L 355 221 Z M 590 209 L 600 215 L 590 221 Z M 855 209 L 865 215 L 855 221 Z" />

      <TwinNode label={ui.flowComponents[0]} state={ui.feedbackUnavailable} note={ui.reservoirTooltip} x={102} labelY={306} stateY={326}>
        <GlassReservoir x={44} y={158} width={116} height={114} port="right" />
      </TwinNode>

      <TwinNode label={ui.flowComponents[1]} state={pumpState} note={pumpNote} x={270} labelY={306} stateY={326} tone={pumpState === statusLabel("RUNNING", ui) ? "active" : pumpState === statusLabel("STOPPED", ui) ? "safe" : "unknown"} className="twin-pump">
        <circle className="twin-pump-housing" cx="270" cy="215" r="48" />
        <circle className="twin-pump-inner" cx="270" cy="215" r="36" />
        <g transform="translate(270 215)">
          <g className={`twin-rotor${pumpState === statusLabel("RUNNING", ui) ? " is-running" : ""}`}>
            <path className="twin-rotor-arm" d="M 0 0 V -27 M 0 0 L 23 13.3 M 0 0 L -23 13.3" />
            <circle className="twin-roller" cx="0" cy="-27" r="6" />
            <circle className="twin-roller" cx="23" cy="13.3" r="6" />
            <circle className="twin-roller" cx="-23" cy="13.3" r="6" />
            <circle className="twin-rotor-hub" r="6" />
          </g>
        </g>
        <path className="twin-pump-fastener" d="M 270 158 v 4 M 270 268 v 4 M 213 215 h 4 M 323 215 h 4" />
      </TwinNode>

      <TwinNode label={ui.flowComponents[2]} state={cellState} note={chamberNote} x={478} labelY={306} stateY={326} tone={cellState === statusLabel("MONITORING", ui) ? "active" : "unknown"} className="twin-chamber">
        <rect className="twin-chamber-water" x="400" y="220" width="156" height="45" rx="2" />
        <path className="twin-waterline" d="M 402 220 Q 420 216 439 220 T 476 220 T 513 220 T 554 220" />
        <rect className="twin-chamber-glass" x="394" y="159" width="168" height="112" rx="8" />
        <path className="twin-chamber-edge" d="M 401 169 H 555 M 401 261 H 555" />
        <Daphnia x={430} y={197} scale={0.82} angle={-13} />
        <Daphnia x={476} y={192} scale={0.94} angle={8} />
        <Daphnia x={523} y={202} scale={0.74} angle={-4} />
        <text className="twin-track-count" x="478" y="251" textAnchor="middle">{ui.tracked}: {trackCount}</text>
      </TwinNode>

      <TwinNode label={ui.flowComponents[3]} state={valveState} note={valveNote} x={721} labelY={306} stateY={326} tone={valveState === statusLabel("CLOSED", ui) ? "safe" : valveState === statusLabel("OPEN", ui) ? "active" : "unknown"} className={`twin-valve ${valveState === statusLabel("CLOSED", ui) ? "is-closed" : valveState === statusLabel("OPEN", ui) ? "is-open" : "is-unknown"}`}>
        <circle className="twin-valve-housing" cx="721" cy="215" r="21" />
        <rect className="twin-solenoid" x="702" y="171" width="38" height="23" rx="4" />
        <path className="twin-solenoid-coil" d="M 707 183 q 4 -9 8 0 t 8 0 t 8 0 t 5 0 M 721 194 V 205" />
        <path className="twin-valve-seat" d="M 704 215 L 717 208 V 222 Z M 738 215 L 725 208 V 222 Z" />
        <rect className="twin-valve-gate" x="717" y="207" width="8" height="16" rx="2" />
      </TwinNode>

      <TwinNode label={ui.flowComponents[4]} state={ui.feedbackUnavailable} note={ui.reservoirTooltip} x={956} labelY={306} stateY={326}>
        <GlassReservoir x={898} y={158} width={116} height={114} port="left" />
      </TwinNode>
      <text className="twin-diagram-index" x="44" y="365">01</text>
      <text className="twin-diagram-index" x="1014" y="365" textAnchor="end">05</text>
    </svg>
  );
}

function MobileSchematic({
  ui,
  valveState,
  pumpState,
  cellState,
  trackCount,
  valveNote,
  pumpNote,
  chamberNote,
  flowActive,
}: {
  ui: ReturnType<typeof useCopy>["ui"];
  valveState: string;
  pumpState: string;
  cellState: string;
  trackCount: string;
  valveNote: string;
  pumpNote: string;
  chamberNote: string;
  flowActive: boolean;
}) {
  return (
    <svg className="twin-schematic twin-schematic-mobile" viewBox="0 0 390 875" role="group" aria-label={ui.schematicDescription}>
      <title>{ui.digitalTwin}</title>
      <desc>{ui.schematicDescription}</desc>
      <path className="twin-tube-base" d="M 195 145 V 188 C 150 198 150 273 195 284 C 195 319 76 316 76 370 V 426 H 314 V 482 C 314 573 195 543 195 650 V 755" />
      <path className={`twin-flow-particles${flowActive ? " is-flowing" : ""}`} d="M 195 145 V 188 C 150 198 150 273 195 284 C 195 319 76 316 76 370 V 426 H 314 V 482 C 314 573 195 543 195 650 V 755" />
      <path className="twin-direction-mark" d="M 70 388 L 76 398 L 82 388 Z M 186 420 L 196 426 L 186 432 Z M 189 697 L 195 707 L 201 697 Z" />

      <TwinNode label={ui.flowComponents[0]} state={ui.feedbackUnavailable} note={ui.reservoirTooltip} x={195} labelY={24} stateY={41}>
        <GlassReservoir x={139} y={52} width={112} height={93} port="bottom" />
      </TwinNode>

      <TwinNode label={ui.flowComponents[1]} state={pumpState} note={pumpNote} x={265} labelY={232} stateY={250} tone={pumpState === statusLabel("RUNNING", ui) ? "active" : pumpState === statusLabel("STOPPED", ui) ? "safe" : "unknown"} className="twin-pump">
        <circle className="twin-pump-housing" cx="195" cy="236" r="48" />
        <circle className="twin-pump-inner" cx="195" cy="236" r="36" />
        <g transform="translate(195 236)">
          <g className={`twin-rotor${pumpState === statusLabel("RUNNING", ui) ? " is-running" : ""}`}>
            <path className="twin-rotor-arm" d="M 0 0 V -27 M 0 0 L 23 13.3 M 0 0 L -23 13.3" />
            <circle className="twin-roller" cx="0" cy="-27" r="6" />
            <circle className="twin-roller" cx="23" cy="13.3" r="6" />
            <circle className="twin-roller" cx="-23" cy="13.3" r="6" />
            <circle className="twin-rotor-hub" r="6" />
          </g>
        </g>
        <path className="twin-pump-fastener" d="M 195 179 v 4 M 195 289 v 4 M 138 236 h 4 M 248 236 h 4" />
      </TwinNode>

      <TwinNode label={ui.flowComponents[2]} state={cellState} note={chamberNote} x={195} labelY={348} stateY={366} tone={cellState === statusLabel("MONITORING", ui) ? "active" : "unknown"} className="twin-chamber">
        <rect className="twin-chamber-water" x="82" y="418" width="226" height="62" rx="2" />
        <path className="twin-waterline" d="M 84 418 Q 108 414 132 418 T 180 418 T 228 418 T 276 418 T 306 418" />
        <rect className="twin-chamber-glass" x="76" y="370" width="238" height="112" rx="8" />
        <path className="twin-chamber-edge" d="M 83 380 H 307 M 83 473 H 307" />
        <Daphnia x={145} y={402} scale={0.9} angle={-12} />
        <Daphnia x={196} y={398} scale={1} angle={9} />
        <Daphnia x={247} y={406} scale={0.82} angle={-4} />
        <text className="twin-track-count" x="195" y="461" textAnchor="middle">{ui.tracked}: {trackCount}</text>
      </TwinNode>

      <TwinNode label={ui.flowComponents[3]} state={valveState} note={valveNote} x={265} labelY={646} stateY={664} tone={valveState === statusLabel("CLOSED", ui) ? "safe" : valveState === statusLabel("OPEN", ui) ? "active" : "unknown"} className={`twin-valve is-vertical ${valveState === statusLabel("CLOSED", ui) ? "is-closed" : valveState === statusLabel("OPEN", ui) ? "is-open" : "is-unknown"}`}>
        <circle className="twin-valve-housing" cx="195" cy="650" r="20" />
        <rect className="twin-solenoid" x="216" y="633" width="24" height="34" rx="4" />
        <path className="twin-solenoid-coil" d="M 222 638 q -7 4 0 8 t 0 8 t 0 8 M 216 650 H 205" />
        <path className="twin-valve-seat" d="M 195 633 L 188 646 H 202 Z M 195 667 L 188 654 H 202 Z" />
        <rect className="twin-valve-gate" x="182" y="646" width="26" height="8" rx="2" />
      </TwinNode>

      <TwinNode label={ui.flowComponents[4]} state={ui.feedbackUnavailable} note={ui.reservoirTooltip} x={195} labelY={728} stateY={745}>
        <GlassReservoir x={143} y={755} width={104} height={92} port="top" />
      </TwinNode>
      <text className="twin-diagram-index" x="22" y="864">01</text>
      <text className="twin-diagram-index" x="368" y="864" textAnchor="end">05</text>
    </svg>
  );
}

export function FluidSystemDiagram() {
  const titleId = useId();
  const { ui, site } = useCopy();
  const { t } = useLang();
  const { latest, isTelemetryFresh, seenAt, data, now } = useDashboard();
  const valve = valveDisplayState(latest?.mcu_state, isTelemetryFresh);
  const pump = pumpDisplayState(latest?.mcu_state, isTelemetryFresh);
  const cell = !isTelemetryFresh ? "UNKNOWN" : latest?.n_tracks == null || latest.n_tracks < 1 ? "TRACKING UNAVAILABLE" : "MONITORING";
  const flowActive = isTelemetryFresh
    && latest?.mcu_state === "NORMAL"
    && latest.state !== "ALARM"
    && valve === "OPEN"
    && pump === "RUNNING";
  const freshness = seenAt
    ? `${ui.lastTelemetry}: ${new Date(seenAt).toLocaleTimeString(t.locale, { hour: "2-digit", minute: "2-digit", second: "2-digit" })}`
    : ui.noTelemetry;
  const freshnessNote = isTelemetryFresh ? freshness : `${ui.staleMessage} ${freshness}`;
  const controllerMode = latest?.mcu_state ?? ui.unknown;
  const valveNote = `${ui.valveTooltip} ${ui.controllerState}: ${controllerMode}. ${freshnessNote}`;
  const pumpNote = `${ui.pumpTooltip} ${ui.controllerState}: ${controllerMode}. ${freshnessNote}`;
  const trackCount = isTelemetryFresh && latest?.n_tracks != null ? String(latest.n_tracks) : "—";
  const chamberNote = `${ui.chamberTooltip} ${trackCount === "—" ? ui.unavailable : `${ui.tracked}: ${trackCount}.`} ${freshnessNote}`;
  const valveState = statusLabel(valve, ui);
  const pumpState = statusLabel(pump, ui);
  const cellState = statusLabel(cell, ui);

  return (
    <section className="panel-card fluid-panel" aria-labelledby={titleId}>
      <div className="panel-heading">
        <div>
          <p className="panel-eyebrow">{ui.prototypeFlow}</p>
          <h2 id={titleId}>{ui.digitalTwin}</h2>
        </div>
        <span className={`flow-state${flowActive ? " is-flowing" : ""}`} title={ui.flowExpectedTooltip}>
          <span aria-hidden="true" />{flowActive ? ui.flow : ui.flowStopped}
        </span>
      </div>

      <div className="twin-processor-link" aria-label={`${ui.linuxProcessor} to ${ui.microcontroller}: ${site.linkLabel}`}>
        <div className="twin-processor-node">
          <span>{ui.linuxProcessor}</span>
          <strong>QRB2210</strong>
        </div>
        <div className="twin-processor-bridge" aria-hidden="true">
          <span className="twin-bridge-wire" />
          <small>{site.linkLabel}</small>
          <span className="twin-bridge-wire" />
        </div>
        <div className="twin-processor-node is-right">
          <span>{ui.microcontroller}</span>
          <strong>STM32U585</strong>
        </div>
      </div>
      <p className="twin-controller-mode" title={ui.controllerNote}>
        <span aria-hidden="true" />{ui.controllerState}: {controllerMode}
      </p>

      <div className="twin-schematic-surface">
        <DesktopSchematic
          ui={ui}
          valveState={valveState}
          pumpState={pumpState}
          cellState={cellState}
          trackCount={trackCount}
          valveNote={valveNote}
          pumpNote={pumpNote}
          chamberNote={chamberNote}
          flowActive={flowActive}
        />
        <MobileSchematic
          ui={ui}
          valveState={valveState}
          pumpState={pumpState}
          cellState={cellState}
          trackCount={trackCount}
          valveNote={valveNote}
          pumpNote={pumpNote}
          chamberNote={chamberNote}
          flowActive={flowActive}
        />
      </div>

      <div className="twin-schematic-legend">
        <span><i className="twin-legend-organism" aria-hidden="true" />{ui.schematicOrganisms}</span>
        <span><i className={`twin-legend-flow${flowActive ? " is-flowing" : ""}`} aria-hidden="true" />{ui.flowExpectedTooltip}</span>
      </div>
      <div className="fluid-panel-footer">
        <p>{ui.topologyDisclaimer}</p>
        <p>{ui.controllerNote}</p>
        {data.status === "ready" && seenAt ? <time dateTime={seenAt} title={new Date(seenAt).toLocaleString(t.locale)}>{ui.lastTelemetry} · {Math.max(0, Math.round((now - Date.parse(seenAt)) / 1000))}s</time> : null}
      </div>
    </section>
  );
}
