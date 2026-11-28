"use client";

import Link from "next/link";
import { Bell, ExternalLink, Globe2, ShieldCheck } from "lucide-react";

import { TeamLogin } from "@/components/TeamLogin";
import { useCopy } from "@/lib/copy";
import { useDashboard } from "@/lib/dashboard-context";
import { useLang, type Lang } from "@/lib/i18n";

export function SettingsPage() {
  const { ui, site } = useCopy();
  const { lang, setLang } = useLang();
  const { data, isRealtimeConnected, alerts, team, device } = useDashboard();

  return (
    <>
      <div className="page-heading"><p className="page-eyebrow">PREFERENCES / ACCESS</p><h2>{ui.settingsTitle}</h2><p>{ui.settingsSubtitle}</p></div>
      <div className="settings-grid">
        <section className="panel-card settings-card">
          <div className="settings-card-heading"><span><Globe2 size={18} aria-hidden="true" /></span><div><p className="panel-eyebrow">PREFERENCE</p><h3>{ui.language}</h3></div></div>
          <div className="settings-options language-options" role="group" aria-label={ui.language}>
            {(["en", "tr"] as Lang[]).map((language) => <button key={language} type="button" onClick={() => setLang(language)} className={language === lang ? "is-selected" : ""} aria-pressed={language === lang}>{language.toUpperCase()}</button>)}
          </div>
          <p className="settings-note">Language preference is shared across the public site and dashboard.</p>
        </section>
        <section className="panel-card settings-card">
          <div className="settings-card-heading"><span><Bell size={18} aria-hidden="true" /></span><div><p className="panel-eyebrow">BROWSER</p><h3>{ui.notification}</h3></div></div>
          <p className="settings-note">{ui.notificationHint}</p>
          <button className={`action-button${alerts.status === "on" ? " is-selected" : ""}`} type="button" onClick={alerts.toggle} disabled={alerts.status === "blocked" || alerts.status === "unsupported"} aria-pressed={alerts.status === "on"}>{alerts.status === "on" ? ui.notification : ui.notificationHint}</button>
        </section>
        <section className="panel-card settings-card">
          <div className="settings-card-heading"><span><ShieldCheck size={18} aria-hidden="true" /></span><div><p className="panel-eyebrow">{ui.account}</p><h3>{team.email ?? ui.account}</h3></div></div>
          <p className="settings-note">{ui.securityBody}</p>
          <TeamLogin team={team} />
        </section>
        <section className="panel-card settings-card">
          <div className="settings-card-heading"><span><Globe2 size={18} aria-hidden="true" /></span><div><p className="panel-eyebrow">{ui.dataMode}</p><h3>{data.mode === "demo" ? ui.demoData : ui.connectedData}</h3></div></div>
          <dl className="settings-data-list"><div><dt>{ui.connection}</dt><dd>{data.mode === "demo" ? ui.demoConnection : isRealtimeConnected ? ui.connected : ui.offline}</dd></div><div><dt>{ui.board}</dt><dd>{device?.name ?? ui.unknown}</dd></div></dl>
          <p className="settings-note">{ui.noCredentials}</p>
        </section>
        <section className="panel-card settings-card settings-wide-card">
          <div className="settings-card-heading"><span><ShieldCheck size={18} aria-hidden="true" /></span><div><p className="panel-eyebrow">SAFETY</p><h3>{ui.securityTitle}</h3></div></div>
          <p className="settings-note">{ui.securityBody}</p>
          <div className="settings-links"><Link href="https://github.com/WulfaW/AquaSentinel/tree/main/docs" target="_blank" rel="noreferrer">{site.docs}<ExternalLink size={14} aria-hidden="true" /></Link><Link href="https://github.com/WulfaW/AquaSentinel" target="_blank" rel="noreferrer">{site.repository}<ExternalLink size={14} aria-hidden="true" /></Link></div>
        </section>
      </div>
    </>
  );
}
