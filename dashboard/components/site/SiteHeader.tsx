"use client";

import Link from "next/link";
import { useLang, type Lang } from "@/lib/i18n";
import { useCopy } from "@/lib/copy";
import { Logo } from "@/components/Logo";

export function SiteHeader() {
  const { lang, setLang } = useLang();
  const { site } = useCopy();

  return (
    <header className="site-header">
      <Link className="site-brand" href="/" aria-label="AquaSentinel home">
        <Logo size={34} />
        <span>Aqua<span className="site-brand-light">Sentinel</span></span>
      </Link>
      <nav className="site-nav" aria-label="Main navigation">
        <a href="#technology">{site.navTechnology}</a>
        <a href="#how-it-works">{site.navProcess}</a>
        <a href="#science">{site.navScience}</a>
      </nav>
      <div className="site-header-actions">
        <div className="language-switch" role="group" aria-label="Language">
          {(["en", "tr"] as Lang[]).map((language) => (
            <button key={language} type="button" lang={language} className={language === lang ? "is-selected" : ""} onClick={() => setLang(language)} aria-pressed={language === lang}>
              {language.toUpperCase()}
            </button>
          ))}
        </div>
        <Link className="site-nav-cta" href="/dashboard">{site.navDashboard}<span aria-hidden="true">↗</span></Link>
      </div>
    </header>
  );
}
