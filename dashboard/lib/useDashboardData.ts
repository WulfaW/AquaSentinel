"use client";

import { useEffect, useState } from "react";

import { demoHistory, DEMO_DEVICE, type DemoScenario } from "./demo";
import type { SupabaseClient } from "@supabase/supabase-js";

import { supabase as liveClient } from "./supabase";
import type { Device, DeviceEvent, RangeKey, Reading, Snapshot } from "./types";
import { RANGES } from "./types";

const byTs = (a: Reading, b: Reading) => Date.parse(a.ts) - Date.parse(b.ts);

/** Newest events first, each once (a reload and realtime can both deliver the same row). */
function newestEvents(list: DeviceEvent[]): DeviceEvent[] {
  const seen = new Set<number>();
  return list
    .filter((e) => !seen.has(e.id) && seen.add(e.id))
    .sort((a, b) => Date.parse(b.ts) - Date.parse(a.ts) || b.id - a.id)
    .slice(0, MAX_EVENTS);
}

const PAGE = 1000; // Supabase returns at most 1000 rows per request
const MAX_EVENTS = 100;

export interface DashboardData {
  mode: "demo" | "live";
  readings: Reading[];
  events: DeviceEvent[];
  status: "loading" | "ready" | "error";
  error: string | null;
  live: boolean; // realtime subscription connected
}

async function fetchReadings(supabase: SupabaseClient, deviceId: string, sinceIso: string): Promise<Reading[]> {
  const rows: Reading[] = [];
  for (let from = 0; ; from += PAGE) {
    const { data, error } = await supabase
      .from("readings")
      .select("*")
      .eq("device_id", deviceId)
      .gte("ts", sinceIso)
      .order("ts", { ascending: true })
      .range(from, from + PAGE - 1);
    if (error) throw error;
    rows.push(...(data as Reading[]));
    if (!data || data.length < PAGE) return rows;
  }
}

// Each hook takes the client to use; null means the simulated demo (no Supabase configured,
// or presentation mode on the live site).
export function useDevices(supabase: SupabaseClient | null = liveClient): { devices: Device[]; error: string | null } {
  const [devices, setDevices] = useState<Device[]>(supabase ? [] : [DEMO_DEVICE]);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    if (!supabase) {
      setDevices([DEMO_DEVICE]);
      setError(null);
      return;
    }
    let cancelled = false;
    supabase
      .from("devices")
      .select("id, name, location, last_seen")
      .order("name")
      .then(({ data, error }) => {
        if (cancelled) return;
        if (error) setError(error.message);
        else setDevices(data as Device[]);
      });
    return () => {
      cancelled = true;
    };
  }, [supabase]);
  return { devices, error };
}

export function useDashboardData(deviceId: string | null, range: RangeKey, demoScenario: DemoScenario = "alarm", supabase: SupabaseClient | null = liveClient): DashboardData {
  const [readings, setReadings] = useState<Reading[]>([]);
  const [events, setEvents] = useState<DeviceEvent[]>([]);
  const [status, setStatus] = useState<DashboardData["status"]>("loading");
  const [error, setError] = useState<string | null>(null);
  const [live, setLive] = useState(false);

  useEffect(() => {
    if (!deviceId) return;
    const since = Date.now() - RANGES[range];

    // Demo mode: simulated history plus a new reading every 10 s.
    if (!supabase) {
      const { readings: all, events: ev } = demoHistory(24, Date.now(), demoScenario);
      setReadings(all.filter((r) => Date.parse(r.ts) >= since));
      setEvents(ev.slice(-MAX_EVENTS).reverse());
      setStatus("ready");
      setLive(true);
      const timer = setInterval(() => {
        setReadings((prev) => {
          if (!prev.length) return prev;
          const last = prev[prev.length - 1];
          const ts = new Date(Date.parse(last.ts) + 10_000).toISOString();
          const speed = Math.max(0, (last.speed ?? 0) * (0.97 + 0.06 * Math.random()));
          return [...prev.slice(1), { ...last, id: last.id + 1, ts, speed }];
        });
      }, 10_000);
      return () => clearInterval(timer);
    }

    let cancelled = false;
    setStatus("loading");
    setError(null);

    // Realtime only delivers rows inserted while connected, so after each (re)subscribe the whole
    // range is loaded again: otherwise readings and alarm events from the gap would be missing.
    const load = () => {
      const from = new Date(Date.now() - RANGES[range]).toISOString();
      return Promise.all([
        fetchReadings(supabase, deviceId, from),
        supabase
          .from("events")
          .select("*")
          .eq("device_id", deviceId)
          .order("ts", { ascending: false })
          .limit(MAX_EVENTS),
      ])
        .then(([rows, ev]) => {
          if (cancelled) return;
          if (ev.error) throw ev.error;
          const fetched = ev.data as DeviceEvent[];
          // Keep what realtime delivered while the request was running (rows the query did not
          // see yet), but only for this device and range; ids decide what is a duplicate.
          const since = Date.parse(from);
          setReadings((prev) => {
            const ids = new Set(rows.map((r) => r.id));
            const extra = prev.filter((r) => r.device_id === deviceId && !ids.has(r.id) && Date.parse(r.ts) >= since);
            return extra.length ? [...rows, ...extra].sort(byTs) : rows;
          });
          setEvents((prev) => newestEvents([...fetched, ...prev.filter((e) => e.device_id === deviceId)]));
          setError(null);
          setStatus("ready");
        })
        .catch((err) => {
          if (cancelled) return;
          setError(err.message ?? String(err));
          setStatus("error");
        });
    };
    load();

    const channel = supabase
      .channel(`device-${deviceId}`)
      .on(
        "postgres_changes",
        { event: "INSERT", schema: "public", table: "readings", filter: `device_id=eq.${deviceId}` },
        (payload) => {
          const row = payload.new as Reading;
          const cutoff = Date.now() - RANGES[range];
          // Readings buffered on the board during an outage can arrive after newer ones:
          // keep the list in time order so the last one is really the latest.
          setReadings((prev) => {
            const kept = prev.filter((r) => Date.parse(r.ts) >= cutoff && r.id !== row.id);
            if (Date.parse(row.ts) < cutoff) return kept;
            const last = kept[kept.length - 1];
            return !last || byTs(last, row) <= 0 ? [...kept, row] : [...kept, row].sort(byTs);
          });
        },
      )
      .on(
        "postgres_changes",
        { event: "INSERT", schema: "public", table: "events", filter: `device_id=eq.${deviceId}` },
        (payload) => setEvents((prev) => newestEvents([payload.new as DeviceEvent, ...prev])),
      )
      .subscribe((s) => {
        setLive(s === "SUBSCRIBED");
        if (s !== "SUBSCRIBED") return;
        // Also on the first subscribe: rows inserted between the first query and the channel
        // going live are in neither, and a failed first load gets a second try.
        load();
      });

    return () => {
      cancelled = true;
      supabase.removeChannel(channel);
    };
  }, [deviceId, range, demoScenario, supabase]);

  return {
    mode: supabase ? "live" : "demo",
    readings,
    events,
    status,
    error,
    live,
  };
}

const SNAPSHOT_POLL_MS = 5_000; // near-live; a hidden tab skips it, so a forgotten tab costs no data

/** Latest annotated camera image. Polled: images are too big for realtime messages. */
export function useSnapshot(deviceId: string | null, demoScenario: DemoScenario = "alarm", supabase: SupabaseClient | null = liveClient): Snapshot | null {
  const [snapshot, setSnapshot] = useState<Snapshot | null>(null);
  useEffect(() => {
    if (!deviceId) return;
    if (!supabase) {
      setSnapshot(demoScenario === "camera" ? null : { ts: new Date().toISOString(), src: "/demo-snapshot.jpg" });
      return;
    }
    let cancelled = false;
    const load = async () => {
      if (document.visibilityState !== "visible") return;
      const { data } = await supabase
        .from("snapshots")
        .select("ts, jpeg")
        .eq("device_id", deviceId)
        .maybeSingle();
      if (!cancelled && data) setSnapshot({ ts: data.ts, src: `data:image/jpeg;base64,${data.jpeg}` });
    };
    load();
    const timer = setInterval(load, SNAPSHOT_POLL_MS);
    return () => {
      cancelled = true;
      clearInterval(timer);
    };
  }, [deviceId, demoScenario, supabase]);
  return snapshot;
}
