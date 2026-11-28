"use client";

import { useEffect, useState, type ReactNode } from "react";
import { AlertCircle } from "lucide-react";

import { AppSidebar } from "./AppSidebar";
import { DashboardHeader } from "./DashboardHeader";
import { SystemStatusBanner } from "./SystemStatusBanner";
import { DemoModeControls } from "./DemoModeControls";
import { useCopy } from "@/lib/copy";
import { useDashboard } from "@/lib/dashboard-context";

const THEME_KEY = "aquasentinel-theme";

export function DashboardShell({ children }: { children: ReactNode }) {
  const { ui } = useCopy();
  const { data, deviceError, devices } = useDashboard();
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [theme, setTheme] = useState<"dark" | "light">("dark");

  useEffect(() => {
    try {
      setTheme(window.localStorage.getItem(THEME_KEY) === "light" ? "light" : "dark");
    } catch {
      setTheme("dark");
    }
  }, []);

  useEffect(() => {
    try {
      window.localStorage.setItem(THEME_KEY, theme);
    } catch {
      // Theme remains active for this visit when storage is unavailable.
    }
  }, [theme]);

  return (
    <div className={`dashboard-app${collapsed ? " sidebar-collapsed" : ""}`} data-theme={theme}>
      <AppSidebar
        collapsed={collapsed}
        onToggleCollapsed={() => setCollapsed((value) => !value)}
        mobileOpen={mobileOpen}
        onCloseMobile={() => setMobileOpen(false)}
      />
      <div className="dashboard-main">
        <DashboardHeader
          onOpenMobile={() => setMobileOpen(true)}
          mobileOpen={mobileOpen}
          theme={theme}
          onToggleTheme={() => setTheme((value) => value === "dark" ? "light" : "dark")}
        />
        <SystemStatusBanner />
        <DemoModeControls />
        {data.error || deviceError ? (
          <div className="connection-error" role="alert">
            <AlertCircle size={17} aria-hidden="true" />
            <span>{ui.connectionError} {data.error ?? deviceError}</span>
          </div>
        ) : null}
        {data.mode === "live" && devices.length === 0 && !deviceError ? (
          <div className="empty-state"><strong>{ui.noDevices}</strong></div>
        ) : null}
        <main className="dashboard-content">{children}</main>
        <footer className="dashboard-footer">
          <span>AquaSentinel · {ui.board}</span>
          <span>{ui.controllerNote}</span>
        </footer>
      </div>
    </div>
  );
}
