"use client";

import { translateReason, useLang } from "@/lib/i18n";
import type { DeviceEvent } from "@/lib/types";

function tone(type: string): string {
  if (type.includes("ALARM") || type.includes("FAILSAFE") || type === "MONITOR_LOST") return "alarm";
  if (type === "WARNING" || type === "TEMP_SENSOR_LOST" || type === "REMOTE_RESET_REFUSED") return "warning";
  if (type === "NORMAL" || type === "MCU_NORMAL" || type === "MONITOR_OK") return "ok";
  return "neutral";
}

export function EventLog({ events }: { events: DeviceEvent[] }) {
  const { t } = useLang();
  if (!events.length) return <p className="empty">{t.eventsEmpty}</p>;
  return (
    <ol className="events">
      {events.map((e) => (
        <li key={e.id} className={`event event-${tone(e.type)}`}>
          <time dateTime={e.ts}>
            {new Date(e.ts).toLocaleString(t.locale, { dateStyle: "short", timeStyle: "medium" })}
          </time>
          <span className="event-type">{t.eventLabels[e.type] ?? e.type}</span>
          {e.detail ? <span className="event-detail">{translateReason(e.detail, t)}</span> : null}
        </li>
      ))}
    </ol>
  );
}
