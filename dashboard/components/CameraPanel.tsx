"use client";

import { useLang } from "@/lib/i18n";
import type { Snapshot } from "@/lib/types";

function age(iso: string, now: number, ago: { s: (n: number) => string; min: (n: number) => string;
  h: (n: number) => string; d: (n: number) => string }): string {
  const s = Math.max(0, Math.round((now - Date.parse(iso)) / 1000));
  if (s < 60) return ago.s(s);
  if (s < 3600) return ago.min(Math.round(s / 60));
  if (s < 86400) return ago.h(Math.round(s / 3600));
  return ago.d(Math.round(s / 86400));
}

export function CameraPanel({ snapshot, demo, now }: { snapshot: Snapshot | null; demo: boolean; now: number }) {
  const { t } = useLang();
  return (
    <section className="camera">
      <h2>{t.camera.title}</h2>
      {snapshot ? (
        <figure>
          {/* eslint-disable-next-line @next/next/no-img-element -- data URL from the database */}
          <img src={snapshot.src} alt={t.camera.alt} />
          <figcaption>
            {demo ? t.camera.demo : `${t.camera.updated} ${age(snapshot.ts, now, t.ago)}`}
          </figcaption>
        </figure>
      ) : (
        <p className="empty">{t.camera.empty}</p>
      )}
    </section>
  );
}
