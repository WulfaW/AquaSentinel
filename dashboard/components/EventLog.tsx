import type { DeviceEvent } from "@/lib/types";

const LABELS: Record<string, string> = {
  START: "App started",
  LEARNING: "Learning baseline",
  NORMAL: "Behaviour normal",
  WARNING: "Warning",
  ALARM: "Toxicity alarm",
  NO_DATA: "Too few animals",
  ALARM_SENT: "Valve close command sent",
  RESET: "Detector reset",
  MCU_NORMAL: "Valve controller: normal (valve open)",
  MCU_ALARM: "Valve controller: alarm (valve closed)",
  MCU_FAILSAFE: "Valve controller: fail-safe (valve closed)",
  TEMP_SENSOR_OK: "Temperature sensor reading",
  TEMP_SENSOR_LOST: "Temperature sensor lost",
};

function tone(type: string): string {
  if (type.includes("ALARM") || type.includes("FAILSAFE")) return "alarm";
  if (type === "WARNING" || type === "TEMP_SENSOR_LOST") return "warning";
  if (type === "NORMAL" || type === "MCU_NORMAL") return "ok";
  return "neutral";
}

export function EventLog({ events }: { events: DeviceEvent[] }) {
  if (!events.length) return <p className="empty">No events yet.</p>;
  return (
    <ol className="events">
      {events.map((e) => (
        <li key={e.id} className={`event event-${tone(e.type)}`}>
          <time dateTime={e.ts}>{new Date(e.ts).toLocaleString([], { dateStyle: "short", timeStyle: "medium" })}</time>
          <span className="event-type">{LABELS[e.type] ?? e.type}</span>
          {e.detail ? <span className="event-detail">{e.detail}</span> : null}
        </li>
      ))}
    </ol>
  );
}
