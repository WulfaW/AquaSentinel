"use client";

import { useEffect, useState } from "react";

import { Charts, downloadCsv } from "@/components/Charts";
import { CameraPanel } from "@/components/CameraPanel";
import { EventLog } from "@/components/EventLog";
import { HowItWorks } from "@/components/HowItWorks";
import { LiveCamera } from "@/components/LiveCamera";
import { Logo } from "@/components/Logo";
import { ResetControl } from "@/components/ResetControl";
import { StatusPanel } from "@/components/StatusPanel";
import { TeamLogin } from "@/components/TeamLogin";
import { translateReason, useLang, type Lang } from "@/lib/i18n";
import { useAlerts } from "@/lib/useAlerts";
import { useDashboardData, useDevices, useSnapshot } from "@/lib/useDashboardData";
import { useTeam } from "@/lib/useTeam";
import { RANGES, type RangeKey } from "@/lib/types";

export default function Dashboard() {
  const { t, lang, setLang } = useLang();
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
  const snapshot = useSnapshot(deviceId);
  const alerts = useAlerts(data.events, data.status === "ready", t);
  const team = useTeam();
  const device = devices.find((d) => d.id === deviceId) ?? null;
  const latest = data.readings[data.readings.length - 1] ?? null;
  const error = deviceError ?? data.error;
  const seen = latest?.ts ?? device?.last_seen ?? null;
  const online = seen !== null && now - Date.parse(seen) < 60_000;

  return (
    <main>
      <header className="top">
        <div className="brand">
          <Logo size={40} />
          <div>
            <h1>AquaSentinel</h1>
            <p className="subtitle">{t.subtitle}</p>
          </div>
        </div>
        <div className="controls">
          {devices.length > 1 ? (
            <select value={deviceId ?? ""} onChange={(e) => setDeviceId(e.target.value)} aria-label={t.facts.device}>
              {devices.map((d) => (
                <option key={d.id} value={d.id}>{d.name}</option>
              ))}
            </select>
          ) : null}
          <div className="seg" role="group" aria-label="Time range">
            {(Object.keys(RANGES) as RangeKey[]).map((r) => (
              <button key={r} className={r === range ? "on" : ""} onClick={() => setRange(r)}>{r}</button>
            ))}
          </div>
          <div className="seg" role="group" aria-label="Language">
            {(["tr", "en"] as Lang[]).map((l) => (
              <button key={l} className={l === lang ? "on" : ""} onClick={() => setLang(l)} lang={l}>
                {l.toUpperCase()}
              </button>
            ))}
          </div>
          {alerts.status !== "unsupported" ? (
            <button
              className={`btn ${alerts.status === "on" ? "btn-on" : ""}`}
              onClick={alerts.toggle}
              disabled={alerts.status === "blocked"}
              title={alerts.status === "blocked" ? t.alerts.blocked : t.alerts.hint}
              aria-pressed={alerts.status === "on"}
            >
              🔔 {alerts.status === "on" ? t.alerts.on : t.alerts.off}
            </button>
          ) : null}
          <TeamLogin team={team} />
          <span className={`live ${data.live ? "live-on" : ""}`}>{data.live ? t.live : t.connecting}</span>
        </div>
      </header>

      {data.mode === "demo" ? (
        <p className="banner">
          <strong>{t.demoBanner}</strong> {t.demoHint}
        </p>
      ) : null}
      {error ? <p className="banner banner-error">{t.loadError} {error}</p> : null}
      {data.mode === "live" && !devices.length && !error ? <p className="banner">{t.noDevices}</p> : null}

      <StatusPanel device={device} latest={latest} now={now} />
      {team.status === "member" ? (
        <ResetControl deviceId={deviceId} latest={latest} events={data.events} online={online} now={now} />
      ) : null}

      <div className="grid">
        <section>
          <div className="section-head">
            <h2>{t.behaviour}</h2>
            {data.readings.length ? (
              <button
                className="btn"
                onClick={() =>
                  downloadCsv(
                    data.readings,
                    `aquasentinel_${device?.name ?? "device"}_${range}_${new Date().toISOString().slice(0, 10)}.csv`,
                  )
                }
              >
                ⬇ {t.charts.download}
              </button>
            ) : null}
          </div>
          {data.status === "loading" ? <p className="empty">{t.loading}</p> : <Charts readings={data.readings} />}
        </section>
        <div className="side">
          <CameraPanel snapshot={snapshot} demo={data.mode === "demo"} now={now} />
          <LiveCamera />
          <section>
            <h2>{t.events}</h2>
            <EventLog events={data.events} />
          </section>
        </div>
      </div>

      <HowItWorks />

      <footer>
        {device ? `${device.name}${device.location ? ` · ${translateReason(device.location, t)}` : ""} · ` : ""}
        {t.footer(latest?.window_s ?? 10)}
      </footer>
    </main>
  );
}
