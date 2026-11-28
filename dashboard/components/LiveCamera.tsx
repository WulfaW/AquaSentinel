"use client";

import { useEffect, useState } from "react";

import { useLang } from "@/lib/i18n";

const KEY = "aquasentinel.liveCameraUrl";
type StreamStatus = "idle" | "connecting" | "live" | "unavailable";

// Shows a phone or tablet camera's MJPEG stream straight from its address, nothing goes through a server.
export function LiveCamera() {
  const { t } = useLang();
  const [url, setUrl] = useState("");
  const [shown, setShown] = useState("");
  const [status, setStatus] = useState<StreamStatus>("idle");

  useEffect(() => {
    let saved: string | null = null;
    try { saved = localStorage.getItem(KEY); } catch { /* private mode: no memory, fine */ }
    const start = saved ?? process.env.NEXT_PUBLIC_LIVE_CAMERA_URL ?? "";
    setUrl(start);
  }, []);

  const blocked = shown.startsWith("http:") && typeof window !== "undefined" && location.protocol === "https:";

  function show(event: React.FormEvent) {
    event.preventDefault();
    const nextUrl = url.trim();
    try { localStorage.setItem(KEY, nextUrl); } catch { /* private mode: no memory, fine */ }
    setShown(nextUrl);
    setStatus(nextUrl ? "connecting" : "idle");
  }

  const liveStatus = blocked || status === "unavailable"
    ? t.liveCam.statusUnavailable
    : status === "connecting"
      ? t.liveCam.statusConnecting
      : status === "live"
        ? t.liveCam.statusLive
        : null;

  return (
    <section className="livecam">
      <h2>{t.liveCam.title}</h2>
      <form onSubmit={show}>
        <input value={url} onChange={(event) => setUrl(event.target.value)} placeholder={t.liveCam.url} aria-label={t.liveCam.url} />
        <button className="btn" type="submit">{t.liveCam.show}</button>
      </form>
      {liveStatus ? <p className={`livecam-status${status === "live" && !blocked ? " is-live" : " is-unavailable"}`}>{liveStatus}</p> : null}
      {shown && !blocked ? (
        <div className="camera">
          {/* eslint-disable-next-line @next/next/no-img-element -- a live MJPEG stream, not an optimisable image */}
          <img src={shown} alt={t.liveCam.title} onError={() => setStatus("unavailable")} onLoad={() => setStatus("live")} />
        </div>
      ) : null}
      {blocked ? <p className="note">{t.liveCam.blocked}</p> : null}
      {status === "unavailable" && !blocked ? <p className="note">{t.liveCam.failed}</p> : <p className="note">{t.liveCam.hint}</p>}
    </section>
  );
}
