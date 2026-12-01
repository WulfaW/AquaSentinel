"use client";

import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";

import { useLang } from "./i18n";
import type { DemoScenario } from "./demo";
import { RANGES, type Device, type RangeKey, type Reading } from "./types";
import { useAlerts } from "./useAlerts";
import { presentationRequested, supabase } from "./supabase";
import { useDashboardData, useDevices, useSnapshot } from "./useDashboardData";
import { useTeam } from "./useTeam";

const STALE_AFTER_MS = 60_000;

interface DashboardContextValue {
  devices: Device[];
  deviceError: string | null;
  device: Device | null;
  deviceId: string | null;
  setDeviceId: (id: string) => void;
  range: RangeKey;
  setRange: (range: RangeKey) => void;
  now: number;
  data: ReturnType<typeof useDashboardData>;
  snapshot: ReturnType<typeof useSnapshot>;
  alerts: ReturnType<typeof useAlerts>;
  team: ReturnType<typeof useTeam>;
  latest: Reading | null;
  seenAt: string | null;
  isTelemetryFresh: boolean;
  isRealtimeConnected: boolean;
  online: boolean;
  demoScenario: DemoScenario;
  setDemoScenario: (scenario: DemoScenario) => void;
  presentation: boolean; // simulated demo on the live site (?demo), see presentationRequested()
}

const DashboardContext = createContext<DashboardContextValue | null>(null);

export function DashboardProvider({ children }: { children: ReactNode }) {
  const { t } = useLang();
  // Decided before the first render, so presentation mode never starts a request to the database.
  // The prerendered page is the live one; with ?demo React re-renders it on the client.
  const [presentation] = useState(() => typeof window !== "undefined" && presentationRequested());
  const client = presentation ? null : supabase;
  const { devices, error: deviceError } = useDevices(client);
  const [deviceId, setDeviceId] = useState<string | null>(null);
  const [range, setRange] = useState<RangeKey>("6h");
  const [demoScenario, setDemoScenario] = useState<DemoScenario>("alarm");
  const [now, setNow] = useState(() => Date.now());

  useEffect(() => {
    // Also when switching between live data and the demo: the old device is not in the new list.
    if (devices.length && !devices.some((candidate) => candidate.id === deviceId)) setDeviceId(devices[0].id);
  }, [devices, deviceId]);

  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), 5_000);
    return () => clearInterval(timer);
  }, []);

  const data = useDashboardData(deviceId, range, demoScenario, client);
  const snapshot = useSnapshot(deviceId, demoScenario, client);
  const alerts = useAlerts(data.mode === "demo" ? [] : data.events, data.status === "ready", t);
  const team = useTeam(client);
  const device = devices.find((candidate) => candidate.id === deviceId) ?? null;
  const latest = data.readings[data.readings.length - 1] ?? null;
  const seenAt = latest?.ts ?? device?.last_seen ?? null;
  const ageMs = seenAt ? now - Date.parse(seenAt) : Number.POSITIVE_INFINITY;
  const isTelemetryFresh = data.status === "ready" && Number.isFinite(ageMs) && ageMs >= -STALE_AFTER_MS && ageMs < STALE_AFTER_MS;
  const isRealtimeConnected = data.mode === "live" && data.live && isTelemetryFresh;
  const online = isTelemetryFresh && (data.mode === "demo" || data.live);

  const value = useMemo<DashboardContextValue>(() => ({
    devices,
    deviceError,
    device,
    deviceId,
    setDeviceId,
    range,
    setRange,
    now,
    data,
    snapshot,
    alerts,
    team,
    latest,
    seenAt,
    isTelemetryFresh,
    isRealtimeConnected,
    online,
    demoScenario,
    setDemoScenario,
    presentation,
  }), [devices, deviceError, device, deviceId, range, now, data, snapshot, alerts, team, latest, seenAt, isTelemetryFresh, isRealtimeConnected, online, demoScenario, presentation]);

  return <DashboardContext.Provider value={value}>{children}</DashboardContext.Provider>;
}

export function useDashboard() {
  const value = useContext(DashboardContext);
  if (!value) throw new Error("useDashboard must be used inside DashboardProvider");
  return value;
}

export const dashboardRanges = Object.keys(RANGES) as RangeKey[];
