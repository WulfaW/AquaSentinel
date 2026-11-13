"use client";

import { translateReason, useLang, type Dict } from "@/lib/i18n";
import type { Device, Reading } from "@/lib/types";
import { thresholdsOf } from "@/lib/types";

function age(iso: string | null | undefined, now: number, t: Dict): string {
  if (!iso) return t.ago.never;
  const s = Math.max(0, Math.round((now - Date.parse(iso)) / 1000));
  if (s < 60) return t.ago.s(s);
  if (s < 3600) return t.ago.min(Math.round(s / 60));
  if (s < 86400) return t.ago.h(Math.round(s / 3600));
  return t.ago.d(Math.round(s / 86400));
}

function fmt(v: number | null | undefined, digits = 2, suffix = ""): string {
  return v === null || v === undefined || Number.isNaN(v) ? "–" : `${v.toFixed(digits)}${suffix}`;
}

export function StatusPanel({ device, latest, now }: { device: Device | null; latest: Reading | null; now: number }) {
  const { t } = useLang();
  const state = latest?.state ?? "NO_DATA";
  const seen = latest?.ts ?? device?.last_seen ?? null;
  const online = seen !== null && now - Date.parse(seen) < 60_000;
  const unit = latest?.unit ?? "mm";
  const mcu = latest?.mcu_state;
  const limits = thresholdsOf([latest]);

  return (
    <section className="status">
      <div className={`state state-${state.toLowerCase()}`}>
        <div className="state-label">{t.states[state]}</div>
        <div className="state-text">{t.stateText[state]}</div>
        {latest?.reason ? <div className="state-reason">{translateReason(latest.reason, t)}</div> : null}
      </div>
      <dl className="facts">
        <div>
          <dt>{t.facts.device}</dt>
          <dd>
            <span className={`dot ${online ? "dot-on" : "dot-off"}`} aria-hidden />
            {online ? t.facts.online : t.facts.offline} · {age(seen, now, t)}
          </dd>
        </div>
        <div>
          <dt>{t.facts.valve}</dt>
          <dd>{mcu ? (t.mcu[mcu] ?? mcu) : "–"}</dd>
        </div>
        <div>
          <dt>{t.facts.speed}</dt>
          <dd>{fmt(latest?.speed, 2, ` ${unit}/s`)}</dd>
        </div>
        <div>
          <dt>{t.facts.active}</dt>
          <dd>{latest?.active_fraction == null ? "–" : `${Math.round(latest.active_fraction * 100)} %`}</dd>
        </div>
        <div>
          <dt>{t.facts.tracked}</dt>
          <dd>{latest?.n_tracks ?? "–"}</dd>
        </div>
        <div>
          <dt>{t.facts.score}</dt>
          <dd>
            {latest?.score != null && latest.score > limits.displayMax
              ? `${limits.displayMax}+`
              : fmt(latest?.score, 1)}
            <span className="hint">{t.facts.alarmAt(limits.alarm)}</span>
          </dd>
        </div>
        <div>
          <dt>{t.facts.temp}</dt>
          <dd>{fmt(latest?.temp_c, 1, " °C")}</dd>
        </div>
        <div>
          <dt>{t.facts.fps}</dt>
          <dd>{fmt(latest?.fps, 0, " FPS")}</dd>
        </div>
      </dl>
    </section>
  );
}
