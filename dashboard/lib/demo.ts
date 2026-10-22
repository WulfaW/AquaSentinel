// Simulated data for demo mode (no Supabase configured): a calm baseline,
// then a pollutant that slows the animals and trips the alarm.

import type { Device, DeviceEvent, Reading, DetectorState } from "./types";

export const DEMO_DEVICE: Device = {
  id: "demo",
  name: "demo-cell",
  location: "Simulated data",
  last_seen: null,
};

const WINDOW_MS = 10_000;

function noise(seed: number): number {
  // Deterministic pseudo-random in [-1, 1], so the demo looks the same each load.
  const x = Math.sin(seed * 12.9898) * 43758.5453;
  return 2 * (x - Math.floor(x)) - 1;
}

/** Readings for the last `hours`, with a pollutant arriving 40 minutes ago. */
export function demoHistory(hours = 6, now = Date.now()): { readings: Reading[]; events: DeviceEvent[] } {
  const n = Math.floor((hours * 3600e3) / WINDOW_MS);
  const start = now - n * WINDOW_MS;
  const toxicAt = now - 40 * 60e3;
  const readings: Reading[] = [];
  const events: DeviceEvent[] = [];
  let score = 0;
  let state: DetectorState = "LEARNING";
  let mcu = "NORMAL";
  const push = (ts: number, type: string, detail: string) =>
    events.push({ id: events.length + 1, device_id: "demo", ts: new Date(ts).toISOString(), type, detail });

  push(start, "START", "640x480, window 10 s");
  push(start + 2_000, "MCU_FAILSAFE", "");
  push(start + 60_000, "MCU_NORMAL", "");

  for (let i = 0; i < n; i++) {
    const ts = start + (i + 1) * WINDOW_MS;
    const exposure = Math.max(0, Math.min(1, (ts - toxicAt) / (15 * 60e3)));
    const daily = 0.08 * Math.sin((2 * Math.PI * ts) / (24 * 3600e3));
    const speed = Math.max(0, 3.4 * (1 + daily) * (1 - 0.65 * exposure) + 0.15 * noise(i));
    const active = Math.max(0, Math.min(1, 0.88 - 0.5 * exposure + 0.04 * noise(i + 7)));

    let next: DetectorState;
    if (i < 30) {
      next = "LEARNING";
    } else {
      const z = Math.min((3.4 * (1 + daily) - speed) / 0.17, 40);
      score = Math.max(0, score + z - 1);
      next = state === "ALARM" || score >= 7 ? "ALARM" : score >= 4 ? "WARNING" : "NORMAL";
    }
    if (next !== state) {
      push(ts, next, next === "NORMAL" ? "" : "speed down");
      if (next === "ALARM") {
        push(ts + 200, "ALARM_SENT", "valve closing (speed down)");
        push(ts + 2_000, "MCU_ALARM", "");
        mcu = "ALARM";
      }
      state = next;
    }

    readings.push({
      id: i + 1,
      device_id: "demo",
      ts: new Date(ts).toISOString(),
      window_s: 10,
      fps: 18 + noise(i + 3),
      n_detected: 12,
      n_tracks: 11 + Math.round(noise(i + 5)),
      speed,
      unit: "mm",
      active_fraction: active,
      mean_y: 0.5 + 0.05 * noise(i + 9),
      temp_c: 20.5 + 1.2 * Math.sin((2 * Math.PI * ts) / (24 * 3600e3)) + 0.05 * noise(i + 11),
      speed_baseline: i < 30 ? null : 3.4 * (1 + daily),
      speed_sigma: i < 30 ? null : 0.17,
      state,
      score: state === "LEARNING" ? 0 : score,
      reason: score > 0 ? "speed down" : "",
      mcu_state: mcu,
    });
  }
  return { readings, events };
}
