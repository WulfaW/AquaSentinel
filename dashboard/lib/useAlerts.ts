"use client";

// Browser notifications for new WARNING / ALARM / fail-safe events while the
// page is open. (Telegram, sent by the board itself, covers closed pages.)

import { useCallback, useEffect, useRef, useState } from "react";

import { translateReason, type Dict } from "./i18n";
import type { DeviceEvent } from "./types";

const ALERT_TYPES = new Set(["ALARM", "WARNING", "MCU_FAILSAFE", "MONITOR_LOST"]);
const STORAGE_KEY = "aquasentinel-alerts";
// Events recovered after a lost connection are still announced if recent; an alert from long ago
// (laptop asleep for hours) would read as a new one.
const MAX_AGE_MS = 10 * 60_000;

export type AlertStatus = "unsupported" | "off" | "on" | "blocked";

export function useAlerts(events: DeviceEvent[], loaded: boolean, t: Dict) {
  const [status, setStatus] = useState<AlertStatus>("off");
  const seen = useRef<Set<number> | null>(null);

  useEffect(() => {
    if (typeof window === "undefined" || !("Notification" in window)) {
      setStatus("unsupported");
      return;
    }
    let wanted = false;
    try {
      wanted = window.localStorage.getItem(STORAGE_KEY) === "on";
    } catch {
      // storage blocked: alerts simply start off
    }
    if (Notification.permission === "denied") setStatus("blocked");
    else if (Notification.permission === "granted" && wanted) setStatus("on");
  }, []);

  // Notify only about events that arrive after the page loaded, never about history.
  useEffect(() => {
    if (seen.current === null) {
      // Everything present once loading finished is history (possibly nothing).
      if (loaded) seen.current = new Set(events.map((e) => e.id));
      return;
    }
    const fresh = events.filter((e) => !seen.current!.has(e.id));
    fresh.forEach((e) => seen.current!.add(e.id));
    if (status !== "on") return;
    for (const e of fresh) {
      if (!ALERT_TYPES.has(e.type) || Date.now() - Date.parse(e.ts) > MAX_AGE_MS) continue;
      new Notification(t.alerts.titles[e.type] ?? e.type, {
        body: e.detail ? translateReason(e.detail, t) : undefined,
        icon: "/icon.svg",
        tag: `aquasentinel-${e.type}`,
      });
    }
  }, [events, loaded, status, t]);

  const toggle = useCallback(async () => {
    if (status === "unsupported") return;
    const remember = (value: string) => {
      try {
        window.localStorage.setItem(STORAGE_KEY, value);
      } catch {
        // not remembered; still works for this visit
      }
    };
    if (status === "on") {
      setStatus("off");
      remember("off");
      return;
    }
    const permission = await Notification.requestPermission();
    if (permission === "granted") {
      setStatus("on");
      remember("on");
      new Notification(t.alerts.testTitle, { body: t.alerts.testBody, icon: "/icon.svg" });
    } else {
      setStatus(permission === "denied" ? "blocked" : "off");
    }
  }, [status, t]);

  return { status, toggle };
}
