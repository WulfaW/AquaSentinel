"use client";

import { useMemo } from "react";
import Link from "next/link";
import { Bell, ChevronDown, Menu, Moon, Sun } from "lucide-react";
import { usePathname } from "next/navigation";

import { TeamLogin } from "@/components/TeamLogin";
import { useCopy } from "@/lib/copy";
import { useDashboard } from "@/lib/dashboard-context";
import { useLang, type Lang } from "@/lib/i18n";

const TITLES = [
  ["/dashboard/live", "live"],
  ["/dashboard/analytics", "analytics"],
  ["/dashboard/alerts", "alerts"],
  ["/dashboard/hardware", "hardware"],
  ["/dashboard/calibration", "calibration"],
  ["/dashboard/logs", "logs"],
  ["/dashboard/settings", "settings"],
] as const;

export function DashboardHeader({
  onOpenMobile,
  mobileOpen,
  theme,
  onToggleTheme,
}: {
    onOpenMobile: () => void;
    mobileOpen: boolean;
    theme: "dark" | "light";
  onToggleTheme: () => void;
}) {
  const pathname = usePathname();
  const { lang, setLang } = useLang();
  const { ui } = useCopy();
  const { devices, deviceId, setDeviceId, alerts, team, data, isRealtimeConnected } = useDashboard();
  const titleKey = useMemo(() => TITLES.find(([href]) => pathname.startsWith(href))?.[1] ?? "overview", [pathname]);
  const pageTitle = ui.nav[titleKey];

  return (
    <header className="dashboard-header">
      <div className="header-title-wrap">
        <button className="mobile-menu-button" type="button" aria-label="Open navigation" aria-expanded={mobileOpen} onClick={onOpenMobile}>
          <Menu size={19} aria-hidden="true" />
        </button>
        <div className="breadcrumb">
          <Link href="/dashboard">{ui.monitoring}</Link>
          <span aria-hidden="true">/</span>
          <h1>{pageTitle}</h1>
        </div>
      </div>
      <div className="header-actions">
        {devices.length > 1 ? (
          <label className="device-select-wrap">
            <span className="sr-only">{ui.board}</span>
            <select value={deviceId ?? ""} onChange={(event) => setDeviceId(event.target.value)} aria-label={ui.board}>
              {devices.map((device) => <option key={device.id} value={device.id}>{device.name}</option>)}
            </select>
            <ChevronDown size={14} aria-hidden="true" />
          </label>
        ) : null}
        <button
          className={`icon-button${alerts.status === "on" ? " is-active" : ""}`}
          type="button"
          onClick={alerts.toggle}
          disabled={alerts.status === "blocked" || alerts.status === "unsupported"}
          title={alerts.status === "on" ? ui.notification : ui.notificationHint}
          aria-label={alerts.status === "on" ? ui.notification : ui.notificationHint}
          aria-pressed={alerts.status === "on"}
        >
          <Bell size={17} aria-hidden="true" />
        </button>
        <div className="language-switch" role="group" aria-label={ui.language}>
          {(["en", "tr"] as Lang[]).map((language) => (
            <button key={language} type="button" lang={language} className={language === lang ? "is-selected" : ""} onClick={() => setLang(language)} aria-pressed={language === lang}>
              {language.toUpperCase()}
            </button>
          ))}
        </div>
        <button className="icon-button theme-switch" type="button" onClick={onToggleTheme} title={theme === "dark" ? ui.lightTheme : ui.darkTheme} aria-label={theme === "dark" ? ui.lightTheme : ui.darkTheme}>
          {theme === "dark" ? <Sun size={17} aria-hidden="true" /> : <Moon size={17} aria-hidden="true" />}
        </button>
        <div className="header-divider" />
        <TeamLogin team={team} />
        <span className={`header-mode${data.mode === "demo" ? " is-demo" : isRealtimeConnected ? " is-live" : data.status === "loading" ? " is-connecting" : " is-offline"}`} title={data.mode === "demo" ? ui.demo : isRealtimeConnected ? ui.connected : data.status === "loading" ? ui.reconnecting : ui.offline}>
          <span className="connection-dot" aria-hidden="true" />
          {data.mode === "demo" ? "DEMO" : isRealtimeConnected ? "LIVE" : data.status === "loading" ? "CONNECTING" : "OFFLINE"}
        </span>
      </div>
    </header>
  );
}
