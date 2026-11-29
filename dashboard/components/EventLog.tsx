"use client";

import { Activity, Cable, Info, ShieldAlert } from "lucide-react";

import { translateReason, useLang } from "@/lib/i18n";
import type { DeviceEvent } from "@/lib/types";

function category(type: string): "biological" | "safety" | "connection" | "info" {
  if (type.includes("FAILSAFE") || type.startsWith("MCU_") || ["ALARM_SENT", "RESET", "REMOTE_RESET", "REMOTE_RESET_ACK", "REMOTE_RESET_REFUSED"].includes(type)) return "safety";
  if (["ALARM", "WARNING", "NORMAL", "LEARNING", "NO_DATA"].includes(type)) return "biological";
  if (type.startsWith("MONITOR_") || type.startsWith("TEMP_SENSOR_") || type.includes("CONNECTION")) return "connection";
  return "info";
}

function tone(type: string): string {
  if (type.includes("ALARM") || type.includes("FAILSAFE") || type === "MONITOR_LOST") return "alarm";
  if (type === "WARNING" || type === "TEMP_SENSOR_LOST" || type === "REMOTE_RESET_REFUSED") return "warning";
  if (type === "NORMAL" || type === "MCU_NORMAL" || type === "MONITOR_OK") return "ok";
  return "neutral";
}

const icons = {
  biological: Activity,
  safety: ShieldAlert,
  connection: Cable,
  info: Info,
};

export function EventLog({ events }: { events: DeviceEvent[] }) {
  const { t } = useLang();
  const recent = [...events].sort((a, b) => Date.parse(b.ts) - Date.parse(a.ts));
  if (!recent.length) return <p className="empty">{t.eventsEmpty}</p>;
  return (
    <ol className="events" aria-label={t.events}>
      {recent.map((event) => {
        const eventCategory = category(event.type);
        const Icon = icons[eventCategory];
        const timestamp = new Date(event.ts);
        return (
          <li key={event.id} className={`event event-${eventCategory} event-${tone(event.type)}`}>
            <span className="event-marker" aria-hidden="true"><Icon size={14} strokeWidth={1.8} /></span>
            <div className="event-body">
              <div className="event-meta">
                <span className="event-category">{t.eventCategories[eventCategory]}</span>
                <time dateTime={event.ts}>
                  <span>{timestamp.toLocaleDateString(t.locale, { dateStyle: "short" })}</span>
                  <span>{timestamp.toLocaleTimeString(t.locale, { hour: "2-digit", minute: "2-digit" })}</span>
                </time>
              </div>
              <strong className="event-type">{t.eventLabels[event.type] ?? event.type}</strong>
              {event.detail ? <span className="event-detail">{translateReason(event.detail, t)}</span> : null}
            </div>
          </li>
        );
      })}
    </ol>
  );
}
