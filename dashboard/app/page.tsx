"use client";

import { useEffect, useState } from "react";

import { Charts } from "@/components/Charts";
import { EventLog } from "@/components/EventLog";
import { StatusPanel } from "@/components/StatusPanel";
import { useDashboardData, useDevices } from "@/lib/useDashboardData";
import { RANGES, type RangeKey } from "@/lib/types";

export default function Dashboard() {
  const { devices, error: deviceError } = useDevices();
  const [deviceId, setDeviceId] = useState<string | null>(null);
  const [range, setRange] = useState<RangeKey>("6h");
  const [now, setNow] = useState(() => Date.now());

  useEffect(() => {
    if (!deviceId && devices.length) setDeviceId(devices[0].id);
  }, [devices, deviceId]);
  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), 5_000);
    return () => clearInterval(timer);
  }, []);

  const data = useDashboardData(deviceId, range);
  const device = devices.find((d) => d.id === deviceId) ?? null;
  const latest = data.readings[data.readings.length - 1] ?? null;
  const error = deviceError ?? data.error;

  return (
    <main>
      <header className="top">
        <div>
          <h1>AquaSentinel</h1>
          <p className="subtitle">Live water toxicity monitoring with <em>Daphnia magna</em> on Arduino UNO Q</p>
        </div>
        <div className="controls">
          {devices.length > 1 ? (
            <select value={deviceId ?? ""} onChange={(e) => setDeviceId(e.target.value)} aria-label="Device">
              {devices.map((d) => (
                <option key={d.id} value={d.id}>{d.name}</option>
              ))}
            </select>
          ) : null}
          <div className="range" role="group" aria-label="Time range">
            {(Object.keys(RANGES) as RangeKey[]).map((r) => (
              <button key={r} className={r === range ? "on" : ""} onClick={() => setRange(r)}>{r}</button>
            ))}
          </div>
          <span className={`live ${data.live ? "live-on" : ""}`}>{data.live ? "● live" : "○ connecting"}</span>
        </div>
      </header>

      {data.mode === "demo" ? (
        <p className="banner">
          Demo mode: simulated data. Set <code>NEXT_PUBLIC_SUPABASE_URL</code> and <code>NEXT_PUBLIC_SUPABASE_KEY</code> to
          show the real device.
        </p>
      ) : null}
      {error ? <p className="banner banner-error">Could not load data: {error}</p> : null}
      {data.mode === "live" && !devices.length && !error ? (
        <p className="banner">No devices registered yet. See dashboard/README.md.</p>
      ) : null}

      <StatusPanel device={device} latest={latest} now={now} />

      <div className="grid">
        <section>
          <h2>Behaviour</h2>
          {data.status === "loading" ? <p className="empty">Loading…</p> : <Charts readings={data.readings} />}
        </section>
        <section>
          <h2>Events</h2>
          <EventLog events={data.events} />
        </section>
      </div>

      <footer>
        {device ? `${device.name}${device.location ? ` · ${device.location}` : ""} · ` : ""}
        Readings every {latest?.window_s ?? 10} s · Speeds are medians over all tracked animals
      </footer>
    </main>
  );
}
