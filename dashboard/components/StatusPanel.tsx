import type { Device, Reading } from "@/lib/types";
import { ALARM_SCORE, SCORE_DISPLAY_MAX } from "@/lib/types";

const STATE_TEXT: Record<string, string> = {
  LEARNING: "Learning the clean-water baseline",
  NORMAL: "Behaviour normal",
  WARNING: "Behaviour changing: watching closely",
  ALARM: "Toxicity alarm: valve closed",
  NO_DATA: "Too few animals measured",
};

function age(iso: string | null | undefined, now: number): string {
  if (!iso) return "never";
  const s = Math.max(0, Math.round((now - Date.parse(iso)) / 1000));
  if (s < 60) return `${s} s ago`;
  if (s < 3600) return `${Math.round(s / 60)} min ago`;
  if (s < 86400) return `${Math.round(s / 3600)} h ago`;
  return `${Math.round(s / 86400)} d ago`;
}

function fmt(v: number | null | undefined, digits = 2, suffix = ""): string {
  return v === null || v === undefined || Number.isNaN(v) ? "–" : `${v.toFixed(digits)}${suffix}`;
}

export function StatusPanel({ device, latest, now }: { device: Device | null; latest: Reading | null; now: number }) {
  const state = latest?.state ?? "NO_DATA";
  const seen = latest?.ts ?? device?.last_seen ?? null;
  const online = seen !== null && now - Date.parse(seen) < 60_000;
  const unit = latest?.unit ?? "mm";

  return (
    <section className="status">
      <div className={`state state-${state.toLowerCase()}`}>
        <div className="state-label">{state.replace("_", " ")}</div>
        <div className="state-text">{STATE_TEXT[state]}</div>
        {latest?.reason ? <div className="state-reason">{latest.reason}</div> : null}
      </div>
      <dl className="facts">
        <div>
          <dt>Device</dt>
          <dd>
            <span className={`dot ${online ? "dot-on" : "dot-off"}`} aria-hidden />
            {online ? "online" : "offline"} · {age(seen, now)}
          </dd>
        </div>
        <div>
          <dt>Valve controller</dt>
          <dd>{latest?.mcu_state ?? "–"}</dd>
        </div>
        <div>
          <dt>Swimming speed</dt>
          <dd>{fmt(latest?.speed, 2, ` ${unit}/s`)}</dd>
        </div>
        <div>
          <dt>Active animals</dt>
          <dd>{latest?.active_fraction == null ? "–" : `${Math.round(latest.active_fraction * 100)} %`}</dd>
        </div>
        <div>
          <dt>Animals tracked</dt>
          <dd>{latest?.n_tracks ?? "–"}</dd>
        </div>
        <div>
          <dt>Evidence score</dt>
          <dd>
            {latest?.score != null && latest.score > SCORE_DISPLAY_MAX
              ? `${SCORE_DISPLAY_MAX}+`
              : fmt(latest?.score, 1)}
            <span className="hint"> / alarm at {ALARM_SCORE}</span>
          </dd>
        </div>
        <div>
          <dt>Water temperature</dt>
          <dd>{fmt(latest?.temp_c, 1, " °C")}</dd>
        </div>
        <div>
          <dt>Camera rate</dt>
          <dd>{fmt(latest?.fps, 0, " FPS")}</dd>
        </div>
      </dl>
    </section>
  );
}
