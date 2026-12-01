"use client";

import { useEffect, useRef, useState } from "react";

import { useDashboard } from "@/lib/dashboard-context";
import { useLang } from "@/lib/i18n";
import { supabase } from "@/lib/supabase";
import type { DeviceEvent, Reading } from "@/lib/types";

// The board polls every 5 s; the database drops a reset nobody picked up after 10 min.
const EXPIRES_MS = 10 * 60_000;

type Phase =
  | { kind: "idle" }
  | { kind: "sending" }
  | { kind: "error"; message: string }
  // Events with an id above `after` arrived after the request (ids only grow, so no clock skew).
  | { kind: "requested"; after: number; at: number };

/** "Request reset" for signed-in team members while the valve is closed. The board records and
 * acknowledges the request (REMOTE_RESET, REMOTE_RESET_ACK); it never opens the valve. Only the
 * physical button on the device does, then the MCU goes NORMAL ("done" below). */
export function ResetControl({ deviceId, latest, events, online, now }: {
  deviceId: string | null;
  latest: Reading | null;
  events: DeviceEvent[];
  online: boolean;
  now: number;
}) {
  const { t } = useLang();
  const { presentation } = useDashboard();
  const dialog = useRef<HTMLDialogElement>(null);
  const [phase, setPhase] = useState<Phase>({ kind: "idle" });
  useEffect(() => setPhase({ kind: "idle" }), [deviceId]);

  const valveClosed = latest?.mcu_state === "ALARM" || latest?.mcu_state === "FAILSAFE" || latest?.state === "ALARM";
  const newer = phase.kind === "requested" ? events.filter((e) => e.id > phase.after) : [];
  const received = newer.some((e) => e.type === "REMOTE_RESET");
  const refused = newer.some((e) => e.type === "REMOTE_RESET_REFUSED");
  const done = newer.some((e) => e.type === "MCU_NORMAL");
  const expired = phase.kind === "requested" && !received && now - phase.at > EXPIRES_MS;

  // Show "Done" for a moment after the valve reopened, then hide the panel.
  useEffect(() => {
    if (!done || valveClosed) return;
    const timer = setTimeout(() => setPhase({ kind: "idle" }), 20_000);
    return () => clearTimeout(timer);
  }, [done, valveClosed]);

  // Presentation mode shows simulated alarms: never offer a real reset there (the team login is
  // off too, so this is a second guard).
  if (presentation) return null;
  if (!valveClosed && (phase.kind !== "requested" || expired)) return null;

  const request = async () => {
    dialog.current?.close();
    if (!supabase || !deviceId) return;
    const after = events.reduce((max, e) => Math.max(max, e.id), 0);
    setPhase({ kind: "sending" });
    const { error } = await supabase.rpc("request_reset", { device: deviceId });
    setPhase(error ? { kind: "error", message: error.message } : { kind: "requested", after, at: Date.now() });
  };

  let status: { text: string; tone: string } | null = null;
  if (phase.kind === "sending") status = { text: t.reset.sending, tone: "" };
  else if (phase.kind === "error") status = { text: `${t.reset.failed} ${phase.message}`, tone: "alarm" };
  else if (phase.kind === "requested") {
    if (refused) status = { text: t.reset.refused, tone: "alarm" };
    else if (done) status = { text: t.reset.done, tone: "ok" };
    else if (received) status = { text: t.reset.received, tone: "" };
    else if (expired) status = { text: t.reset.expired, tone: "warning" };
    else status = { text: online ? t.reset.waiting : t.reset.offline, tone: online ? "" : "warning" };
  }
  const waiting = phase.kind === "sending" || (phase.kind === "requested" && !refused && !done && !expired);

  return (
    <section className="reset">
      <div>
        <h2>{t.reset.title}</h2>
        <p className="reset-hint">{t.reset.hint}</p>
        {status ? <p className={`reset-status reset-${status.tone || "neutral"}`} role="status">{status.text}</p> : null}
      </div>
      {valveClosed ? (
        <button className="btn btn-danger" onClick={() => dialog.current?.showModal()} disabled={waiting}>
          {t.reset.button}
        </button>
      ) : null}
      <dialog ref={dialog} className="modal" aria-labelledby="reset-title">
        <h3 id="reset-title">{t.reset.confirmTitle}</h3>
        <p className="modal-text">{t.reset.confirmBody}</p>
        <div className="modal-actions">
          <button className="btn" onClick={() => dialog.current?.close()} autoFocus>{t.reset.cancel}</button>
          <button className="btn btn-danger" onClick={request}>{t.reset.confirm}</button>
        </div>
      </dialog>
    </section>
  );
}
