"use client";

import { useRef, useState } from "react";
import { Maximize2 } from "lucide-react";

import { useLang } from "@/lib/i18n";
import type { Snapshot } from "@/lib/types";

function age(iso: string, now: number, ago: { never: string; s: (n: number) => string; min: (n: number) => string;
  h: (n: number) => string; d: (n: number) => string }): string {
  const timestamp = Date.parse(iso);
  if (!Number.isFinite(timestamp)) return ago.never;
  const seconds = Math.max(0, Math.round((now - timestamp) / 1000));
  if (seconds < 60) return ago.s(seconds);
  if (seconds < 3600) return ago.min(Math.round(seconds / 60));
  if (seconds < 86400) return ago.h(Math.round(seconds / 3600));
  return ago.d(Math.round(seconds / 86400));
}

export function CameraPanel({ snapshot, demo, now }: { snapshot: Snapshot | null; demo: boolean; now: number }) {
  const { t } = useLang();
  const frameRef = useRef<HTMLDivElement>(null);
  const [failedSource, setFailedSource] = useState<string | null>(null);

  async function toggleFullscreen() {
    if (!frameRef.current) return;
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await frameRef.current.requestFullscreen();
    } catch {
      return;
    }
  }

  if (!snapshot || failedSource === snapshot.src) {
    return (
      <section className="camera" aria-label={t.camera.title}>
        <div className="camera-empty-state">
          <span className="camera-status is-unavailable">{t.camera.unavailable}</span>
          <p>{t.camera.empty}</p>
        </div>
      </section>
    );
  }

  const capturedAt = Date.parse(snapshot.ts);
  const imageAge = Number.isFinite(capturedAt) ? Math.max(0, now - capturedAt) : Number.POSITIVE_INFINITY;
  const status = demo
    ? t.camera.demo
    : imageAge >= 60 * 60 * 1000
      ? t.camera.lastCaptured
      : imageAge >= 2 * 60 * 1000
        ? t.camera.stale
        : t.camera.recent;

  return (
    <section className="camera" aria-label={t.camera.title}>
      <figure className="camera-figure">
        <div className="camera-frame" ref={frameRef}>
          {/* eslint-disable-next-line @next/next/no-img-element -- data URL from the database */}
          <img src={snapshot.src} alt={t.camera.alt} onError={() => setFailedSource(snapshot.src)} onLoad={() => setFailedSource(null)} />
          <button className="camera-fullscreen" type="button" onClick={toggleFullscreen} aria-label={t.camera.fullscreen} title={t.camera.fullscreen}>
            <Maximize2 size={15} aria-hidden="true" />
          </button>
        </div>
        <figcaption className="camera-caption">
          <span className={`camera-status${imageAge >= 2 * 60 * 1000 && !demo ? " is-stale" : ""}`}>{status}</span>
          {!demo ? <span className="camera-age">{age(snapshot.ts, now, t.ago)}</span> : null}
          <span className="camera-captured-at">
            {t.camera.capturedAt}: {Number.isFinite(capturedAt) ? new Date(capturedAt).toLocaleString(t.locale, { dateStyle: "medium", timeStyle: "medium" }) : "—"}
          </span>
        </figcaption>
      </figure>
    </section>
  );
}
