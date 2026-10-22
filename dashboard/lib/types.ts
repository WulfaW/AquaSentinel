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
  state: DetectorState;
  score: number | null;
  reason: string | null;
  mcu_state: string | null;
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
  "1h": 3600e3,
  "6h": 6 * 3600e3,
  "24h": 24 * 3600e3,
} as const;
export type RangeKey = keyof typeof RANGES;

// Must match AnomalyConfig in app/python/aquasentinel/anomaly.py.
export const WARNING_SCORE = 4;
export const ALARM_SCORE = 7;
// The score keeps growing during an alarm; beyond this it's shown as "15+" so the
// thresholds stay readable on the chart.
export const SCORE_DISPLAY_MAX = 15;
