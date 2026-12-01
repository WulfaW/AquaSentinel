import type { DeviceEvent, Reading } from "./types";

export type ValveDisplayState = "OPEN" | "CLOSED" | "UNKNOWN";
export type PumpDisplayState = "RUNNING" | "STOPPED" | "UNKNOWN";

export function valveDisplayState(mcuState: string | null | undefined, fresh: boolean): ValveDisplayState {
  if (!fresh) return "UNKNOWN";
  if (mcuState === "NORMAL") return "OPEN";
  if (mcuState === "ALARM" || mcuState === "FAILSAFE") return "CLOSED";
  return "UNKNOWN";
}

export function pumpDisplayState(mcuState: string | null | undefined, fresh: boolean): PumpDisplayState {
  if (!fresh) return "UNKNOWN";
  if (mcuState === "NORMAL") return "RUNNING";
  if (mcuState === "ALARM" || mcuState === "FAILSAFE") return "STOPPED";
  return "UNKNOWN";
}

export function eventSeverity(type: string): "critical" | "warning" | "info" {
  if (type.includes("ALARM") || type.includes("FAILSAFE") || type.includes("MONITOR_LOST") || type.includes("REFUSED")) return "critical";
  if (type.includes("WARNING") || type.includes("LOST") || type.includes("NO_DATA") || type === "STREAM_UNUSABLE") return "warning";
  return "info";
}

export function eventSource(type: string): "mcu" | "linux" | "camera" | "telemetry" | "other" {
  if (type.startsWith("MCU_") || type.startsWith("REMOTE_RESET")) return "mcu";
  if (type.includes("CAMERA") || type.startsWith("STREAM_")) return "camera";
  if (type === "START" || type === "RESET" || type === "LEARNING" || type === "NORMAL" || type === "WARNING" || type === "ALARM" || type === "NO_DATA" || type === "MONITOR_LOST" || type === "MONITOR_OK") return "linux";
  if (type.includes("SENSOR")) return "telemetry";
  return "other";
}

export function nearestReading(event: DeviceEvent, readings: Reading[], toleranceMs = 60_000): Reading | null {
  let nearest: Reading | null = null;
  let distance = toleranceMs + 1;
  const timestamp = Date.parse(event.ts);
  for (const reading of readings) {
    const candidateDistance = Math.abs(Date.parse(reading.ts) - timestamp);
    if (candidateDistance < distance) {
      distance = candidateDistance;
      nearest = reading;
    }
  }
  return distance <= toleranceMs ? nearest : null;
}

export function formatValue(value: number | null | undefined, digits = 1, suffix = "") {
  return value == null || !Number.isFinite(value) ? "—" : `${value.toFixed(digits)}${suffix}`;
}

export function formatScore(value: number | null | undefined, max: number) {
  return value != null && Number.isFinite(value) && value > max ? `${max}+` : formatValue(value, 1);
}

export function relativeAge(iso: string | null, now: number, t: { ago: { never: string; s: (n: number) => string; min: (n: number) => string; h: (n: number) => string; d: (n: number) => string } }) {
  if (!iso) return t.ago.never;
  const seconds = Math.max(0, Math.round((now - Date.parse(iso)) / 1000));
  if (seconds < 60) return t.ago.s(seconds);
  if (seconds < 3600) return t.ago.min(Math.round(seconds / 60));
  if (seconds < 86400) return t.ago.h(Math.round(seconds / 3600));
  return t.ago.d(Math.round(seconds / 86400));
}
