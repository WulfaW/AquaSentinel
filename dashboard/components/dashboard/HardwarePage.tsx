"use client";

import { Activity, ArrowRight, Cpu, Radio, ShieldCheck } from "lucide-react";

import { EventLog } from "@/components/EventLog";
import { ResetControl } from "@/components/ResetControl";
import { useCopy } from "@/lib/copy";
import { useDashboard } from "@/lib/dashboard-context";
import { eventSource } from "@/lib/presentation";
import { FluidSystemDiagram } from "./FluidSystemDiagram";
import { ProcessorHealthCard } from "./ProcessorHealthCard";

export function HardwarePage() {
  const { ui } = useCopy();
  const { data, latest, isTelemetryFresh, isRealtimeConnected, deviceId, now, team, online } = useDashboard();
  const hardwareEvents = data.events.filter((event) => eventSource(event.type) === "mcu" || event.type.includes("MONITOR"));

  return (
    <>
      <div className="page-heading"><p className="page-eyebrow">{ui.board} / TELEMETRY-BASED</p><h2>{ui.hardwareTitle}</h2><p>{ui.hardwareSubtitle}</p></div>
      <div className="processor-grid">
        <ProcessorHealthCard title={ui.linuxProcessor} model="Qualcomm QRB2210" kind="linux" latest={latest} fresh={isTelemetryFresh} connected={isRealtimeConnected} demo={data.mode === "demo"} ui={ui} />
        <ProcessorHealthCard title={ui.microcontroller} model="STM32U585" kind="mcu" latest={latest} fresh={isTelemetryFresh} connected={isRealtimeConnected} demo={data.mode === "demo"} ui={ui} />
      </div>
      <section className="architecture-link-card">
        <div className="architecture-link-node"><Cpu size={20} aria-hidden="true" /><div><span>LINUX MPU</span><strong>Vision pipeline</strong></div></div>
        <div className="architecture-link"><span /><span className="architecture-link-caption"><Radio size={14} aria-hidden="true" /> HEARTBEAT / STATE</span><span /></div>
        <div className="architecture-link-node architecture-link-mcu"><ShieldCheck size={20} aria-hidden="true" /><div><span>MCU</span><strong>Safety controller</strong></div></div>
        <ArrowRight className="architecture-direction" size={16} aria-hidden="true" />
      </section>
      <FluidSystemDiagram />
      {team.status === "member" ? <ResetControl deviceId={deviceId} latest={latest} events={data.events} online={online} now={now} /> : null}
      <section className="panel-card hardware-events">
        <div className="panel-heading"><div><p className="panel-eyebrow">{ui.system}</p><h2>{ui.alertsTitle}</h2></div><Activity size={18} aria-hidden="true" /></div>
        <EventLog events={hardwareEvents.slice(0, 8)} />
      </section>
      <p className="scientific-footnote"><span aria-hidden="true">i</span>{ui.controllerNote} {ui.unavailableFeatures}: CPU, memory, uptime, firmware version, watchdog, and actuator position feedback.</p>
    </>
  );
}
