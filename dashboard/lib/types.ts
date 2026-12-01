export type DetectorState = "LEARNING" | "NORMAL" | "WARNING" | "ALARM" | "NO_DATA";

export interface Device {
  id: string;
  name: string;
  location: string | null;
  last_seen: string | null;
}

export interface Reading {
  id: number;
  device_id: string;
  ts: string;
  window_s: number | null;
  fps: number | null;
  n_detected: number | null;
  n_tracks: number | null;
  speed: number | null;
  unit: "mm" | "px";
  active_fraction: number | null;
  mean_y: number | null;
  temp_c: number | null;
  speed_baseline: number | null; // detector's learned normal speed, null while learning
  speed_sigma: number | null;
  h_warning?: number | null; // detector thresholds in use (config.json on the board); older rows: null
  h_alarm?: number | null;
  state: DetectorState;
  score: number | null;
  reason: string | null;
  mcu_state: string | null;
  received_at?: string | null; // server receive time; null on rows from before it was recorded
}

export interface DeviceEvent {
  id: number;
  device_id: string;
  ts: string;
  type: string;
  detail: string | null;
}

export interface Snapshot {
  ts: string;
  src: string; // data URL or image path
}

export const RANGES = {
  "15m": 15 * 60e3,
  "1h": 3600e3,
  "6h": 6 * 3600e3,
  "24h": 24 * 3600e3,
  "7d": 7 * 24 * 3600e3,
} as const;
export type RangeKey = keyof typeof RANGES;

// Defaults of AnomalyConfig in app/python/aquasentinel/anomaly.py, for readings that don't
// carry the thresholds the board used (older rows, demo data).
export const WARNING_SCORE = 4;
export const ALARM_SCORE = 7;
// The score keeps growing during an alarm; beyond this it's shown as "15+" so the
// thresholds stay readable on the chart. Raised when the alarm threshold is higher.
export const SCORE_DISPLAY_MAX = 15;

export interface Thresholds {
  warning: number;
  alarm: number;
  displayMax: number;
}

/** The thresholds the board used for the latest reading that reports them. */
export function thresholdsOf(readings: (Reading | null)[]): Thresholds {
  for (let i = readings.length - 1; i >= 0; i--) {
    const r = readings[i];
    if (r && r.h_warning != null && r.h_alarm != null) {
      return { warning: r.h_warning, alarm: r.h_alarm, displayMax: Math.max(SCORE_DISPLAY_MAX, Math.ceil(r.h_alarm * 2)) };
    }
  }
  return { warning: WARNING_SCORE, alarm: ALARM_SCORE, displayMax: SCORE_DISPLAY_MAX };
}
