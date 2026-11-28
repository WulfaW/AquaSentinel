"use client";

import { useEffect, useRef, useState, type FormEvent } from "react";
import { LogIn, LogOut, UserRound } from "lucide-react";

import { useLang } from "@/lib/i18n";
import type { Team } from "@/lib/useTeam";

/** Header button: "Team login" for visitors, the account and "Sign out" once signed in. */
export function TeamLogin({ team }: { team: Team }) {
  const { t } = useLang();
  const dialog = useRef<HTMLDialogElement>(null);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const signedIn = team.email !== null && team.status !== "signed-out";
  useEffect(() => {
    if (signedIn) dialog.current?.close();
  }, [signedIn]);

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError(null);
    const message = await team.signIn(email, password);
    setBusy(false);
    if (message) setError(message);
    else setPassword("");
  };

  if (signedIn) {
    return (
      <span className="team">
        <span className={`team-who ${team.status === "not-member" ? "team-warn" : ""}`}
              title={team.status === "not-member" ? t.team.notMember : t.team.signedInAs(team.email ?? "")}>
          <UserRound size={14} aria-hidden="true" />{team.email}
        </span>
        <button className="btn" onClick={team.signOut}><LogOut size={13} aria-hidden="true" />{t.team.logout}</button>
      </span>
    );
  }

  return (
    <>
      <button className="btn" onClick={() => dialog.current?.showModal()}><LogIn size={13} aria-hidden="true" />{t.team.login}</button>
      <dialog ref={dialog} className="modal" aria-labelledby="team-login-title">
        <form onSubmit={submit}>
          <h3 id="team-login-title">{t.team.title}</h3>
          <p className="modal-text">{t.team.intro}</p>
          {team.status === "unavailable" ? (
            <p className="modal-note">{t.team.demo}</p>
          ) : (
            <>
              <label>
                {t.team.email}
                <input type="email" autoComplete="username" required value={email}
                       onChange={(e) => setEmail(e.target.value)} />
              </label>
              <label>
                {t.team.password}
                <input type="password" autoComplete="current-password" required value={password}
                       onChange={(e) => setPassword(e.target.value)} />
              </label>
              {error ? <p className="modal-error" role="alert">{t.team.failed} {error}</p> : null}
            </>
          )}
          <div className="modal-actions">
            <button type="button" className="btn" onClick={() => dialog.current?.close()}>{t.team.cancel}</button>
            {team.status !== "unavailable" ? (
              <button type="submit" className="btn btn-on" disabled={busy}>
                {busy ? t.team.signingIn : t.team.submit}
              </button>
            ) : null}
          </div>
        </form>
      </dialog>
    </>
  );
}
