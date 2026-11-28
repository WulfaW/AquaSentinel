"use client";

import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";

import { useLang } from "./i18n";
import type { DemoScenario } from "./demo";
import { RANGES, type Device, type RangeKey, type Reading } from "./types";
import { useAlerts } from "./useAlerts";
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
}

const DashboardContext = createContext<DashboardContextValue | null>(null);

export function DashboardProvider({ children }: { children: ReactNode }) {
  const { t } = useLang();
  const { devices, error: deviceError } = useDevices();
  const [deviceId, setDeviceId] = useState<string | null>(null);
  const [range, setRange] = useState<RangeKey>("6h");
  const [demoScenario, setDemoScenario] = useState<DemoScenario>("alarm");
  const [now, setNow] = useState(() => Date.now());

  useEffect(() => {
    if (!deviceId && devices.length) setDeviceId(devices[0].id);
  }, [devices, deviceId]);

  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), 5_000);
    return () => clearInterval(timer);
  }, []);

  const data = useDashboardData(deviceId, range, demoScenario);
  const snapshot = useSnapshot(deviceId, demoScenario);
  const alerts = useAlerts(data.mode === "demo" ? [] : data.events, data.status === "ready", t);
  const team = useTeam();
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
  }), [devices, deviceError, device, deviceId, range, now, data, snapshot, alerts, team, latest, seenAt, isTelemetryFresh, isRealtimeConnected, online, demoScenario]);

  return <DashboardContext.Provider value={value}>{children}</DashboardContext.Provider>;
}

export function useDashboard() {
  const value = useContext(DashboardContext);
  if (!value) throw new Error("useDashboard must be used inside DashboardProvider");
  return value;
}

export const dashboardRanges = Object.keys(RANGES) as RangeKey[];
