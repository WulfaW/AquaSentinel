"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Activity,
  Bell,
  BookOpenCheck,
  Camera,
  ChartNoAxesCombined,
  ChevronLeft,
  Cpu,
  FlaskConical,
  LayoutDashboard,
  ScrollText,
  Settings2,
  X,
  type LucideIcon,
} from "lucide-react";

import { Logo } from "@/components/Logo";
import { useCopy } from "@/lib/copy";

type NavItem = { href: string; key: "overview" | "live" | "analytics" | "alerts" | "hardware" | "calibration" | "logs" | "settings"; icon: LucideIcon };

const monitoringLinks: NavItem[] = [
  { href: "/dashboard", key: "overview" as const, icon: LayoutDashboard },
  { href: "/dashboard/live", key: "live" as const, icon: Camera },
  { href: "/dashboard/analytics", key: "analytics" as const, icon: ChartNoAxesCombined },
  { href: "/dashboard/alerts", key: "alerts" as const, icon: Bell },
];

const systemLinks: NavItem[] = [
  { href: "/dashboard/hardware", key: "hardware" as const, icon: Cpu },
  { href: "/dashboard/calibration", key: "calibration" as const, icon: FlaskConical },
  { href: "/dashboard/logs", key: "logs" as const, icon: ScrollText },
  { href: "/dashboard/settings", key: "settings" as const, icon: Settings2 },
];

export function AppSidebar({
  collapsed,
  onToggleCollapsed,
  mobileOpen,
  onCloseMobile,
}: {
  collapsed: boolean;
  onToggleCollapsed: () => void;
  mobileOpen: boolean;
  onCloseMobile: () => void;
}) {
  const pathname = usePathname();
  const { ui } = useCopy();

  const renderLinks = (items: readonly NavItem[]) => items.map(({ href, key, icon: Icon }) => {
    const active = href === "/dashboard" ? pathname === href : pathname.startsWith(href);
    return (
      <Link
        key={href}
        href={href}
        className={`sidebar-link${active ? " is-active" : ""}`}
        aria-current={active ? "page" : undefined}
        title={collapsed ? ui.nav[key] : undefined}
        onClick={onCloseMobile}
      >
        <Icon size={17} strokeWidth={1.8} aria-hidden="true" />
        <span>{ui.nav[key]}</span>
      </Link>
    );
  });

  return (
    <>
      {mobileOpen ? <button className="sidebar-scrim" type="button" aria-label="Close navigation" onClick={onCloseMobile} /> : null}
      <aside className={`app-sidebar${collapsed ? " is-collapsed" : ""}${mobileOpen ? " is-mobile-open" : ""}`} aria-label="Dashboard navigation">
        <div className="sidebar-brand">
          <Link className="sidebar-brand-link" href="/" aria-label="AquaSentinel home" onClick={onCloseMobile}>
            <Logo size={34} />
            <span className="sidebar-brand-name">Aqua<span>Sentinel</span></span>
          </Link>
          <button className="sidebar-collapse" type="button" onClick={onToggleCollapsed} aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"} title={collapsed ? "Expand sidebar" : "Collapse sidebar"}>
            <ChevronLeft size={16} aria-hidden="true" />
          </button>
          <button className="sidebar-mobile-close" type="button" onClick={onCloseMobile} aria-label="Close navigation">
            <X size={18} aria-hidden="true" />
          </button>
        </div>
        <div className="sidebar-group">
          <p className="sidebar-group-label">{ui.monitoring}</p>
          <nav>{renderLinks(monitoringLinks)}</nav>
        </div>
        <div className="sidebar-group">
          <p className="sidebar-group-label">{ui.system}</p>
          <nav>{renderLinks(systemLinks)}</nav>
        </div>
        <div className="sidebar-spacer" />
        <div className="sidebar-bottom">
          <div className="sidebar-device-icon"><Activity size={16} aria-hidden="true" /></div>
          <div className="sidebar-device-copy">
            <strong>{ui.board}</strong>
            <span>{ui.nav.overview}</span>
          </div>
          <BookOpenCheck className="sidebar-device-mark" size={16} aria-hidden="true" />
        </div>
      </aside>
    </>
  );
}
