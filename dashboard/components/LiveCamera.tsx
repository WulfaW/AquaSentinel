"use client";

import { useEffect, useState } from "react";

import { useLang } from "@/lib/i18n";

const KEY = "aquasentinel.liveCameraUrl";

// Shows a phone or tablet camera's MJPEG stream straight from its address, nothing goes through a server.
export function LiveCamera() {
  const { t } = useLang();
  const [url, setUrl] = useState("");
  const [shown, setShown] = useState("");
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    let saved: string | null = null;
    try { saved = localStorage.getItem(KEY); } catch { /* private mode: no memory, fine */ }
    const start = saved ?? process.env.NEXT_PUBLIC_LIVE_CAMERA_URL ?? "";
    setUrl(start); // only prefilled: a phone app serves one viewer, so the stream starts when asked
  }, []);

  const blocked = shown.startsWith("http:") && typeof window !== "undefined" && location.protocol === "https:";

  function show(event: React.FormEvent) {
    event.preventDefault();
    try { localStorage.setItem(KEY, url.trim()); } catch { /* see above */ }
    setFailed(false);
    setShown(url.trim());
  }

  return (
    <section className="livecam">
      <h2>{t.liveCam.title}</h2>
      <form onSubmit={show}>
        <input value={url} onChange={(e) => setUrl(e.target.value)} placeholder={t.liveCam.url} aria-label={t.liveCam.url} />
        <button className="btn" type="submit">{t.liveCam.show}</button>
      </form>
      {shown && !blocked ? (
        <div className="camera">
          {/* eslint-disable-next-line @next/next/no-img-element -- a live MJPEG stream, not an optimisable image */}
          <img src={shown} alt={t.liveCam.title} onError={() => setFailed(true)} onLoad={() => setFailed(false)} />
        </div>
      ) : null}
      {blocked ? <p className="note">{t.liveCam.blocked}</p> : null}
      {failed && !blocked ? <p className="note">{t.liveCam.failed}</p> : <p className="note">{t.liveCam.hint}</p>}
    </section>
  );
}
