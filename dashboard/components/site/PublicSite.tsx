"use client";

import Image from "next/image";
import Link from "next/link";
import { Activity, ArrowDownRight, ArrowRight, Atom, Camera, Cpu, Droplets, ScanLine, ShieldCheck, Waves } from "lucide-react";

import { useCopy } from "@/lib/copy";
import { SiteHeader } from "./SiteHeader";

export function PublicSite() {
  const { site } = useCopy();

  return (
    <div className="public-site">
      <SiteHeader />
      <main>
        <section className="site-hero">
          <div className="site-hero-copy">
            <p className="eyebrow"><span className="eyebrow-mark" aria-hidden="true" />{site.eyebrow}</p>
            <h1>{site.headline}</h1>
            <p className="site-hero-intro">{site.intro}</p>
            <div className="site-hero-actions">
              <Link className="button-primary" href="/dashboard">{site.primaryCta}<ArrowRight size={17} aria-hidden="true" /></Link>
              <a className="button-secondary" href="#technology">{site.secondaryCta}<ArrowDownRight size={16} aria-hidden="true" /></a>
            </div>
            <div className="platform-note"><Cpu size={15} aria-hidden="true" /><span>{site.platform}</span></div>
          </div>
          <figure className="hero-artwork">
            <Image src="/flow-cell-hero.png" alt={site.visualAlt} width={1536} height={1024} priority sizes="(max-width: 900px) 100vw, 58vw" />
            <figcaption><span className="image-caption-dot" aria-hidden="true" />{site.visualLabel}</figcaption>
          </figure>
          <div className="hero-index" aria-hidden="true">01 <span>/</span> 03</div>
        </section>

        <section className="technology-section site-section" id="technology">
          <div className="section-heading-row">
            <div>
              <p className="eyebrow">{site.technologyEyebrow}</p>
              <h2>{site.technologyTitle}</h2>
            </div>
            <p className="section-intro">{site.technologyIntro}</p>
          </div>
          <div className="technology-grid">
            {site.pillars.map((pillar, index) => {
              const Icon = [Atom, ScanLine, ShieldCheck][index];
              return (
                <article className="technology-card" key={pillar.number}>
                  <div className="technology-card-top"><span>{pillar.number}</span><Icon size={21} strokeWidth={1.6} aria-hidden="true" /></div>
                  <h3>{pillar.title}</h3>
                  <p>{pillar.body}</p>
                  <div className="card-rule" />
                </article>
              );
            })}
          </div>
        </section>

        <section className="process-section site-section" id="how-it-works">
          <div className="section-heading-row process-heading">
            <div>
              <p className="eyebrow">{site.processEyebrow}</p>
              <h2>{site.processTitle}</h2>
            </div>
            <p className="section-intro">{site.processIntro}</p>
          </div>
          <ol className="process-steps">
            {site.process.map((step, index) => (
              <li key={step.title}>
                <div className="process-step-mark"><span>{String(index + 1).padStart(2, "0")}</span><span className="process-step-line" aria-hidden="true" /></div>
                <h3>{step.title}</h3>
                <p>{step.body}</p>
              </li>
            ))}
          </ol>
          <div className="flow-diagram" aria-label={site.flowCaption}>
            <div className="flow-node"><Droplets size={18} aria-hidden="true" /><span>{site.flowNodes[0]}</span></div>
            <span className="flow-arrow" aria-hidden="true"><Waves size={17} /></span>
            <div className="flow-node"><Activity size={18} aria-hidden="true" /><span>{site.flowNodes[1]}</span></div>
            <span className="flow-arrow" aria-hidden="true"><Waves size={17} /></span>
            <div className="flow-node flow-node-cell"><Camera size={18} aria-hidden="true" /><span>{site.flowNodes[2]}</span></div>
            <span className="flow-arrow" aria-hidden="true"><Waves size={17} /></span>
            <div className="flow-node"><Droplets size={18} aria-hidden="true" /><span>{site.flowNodes[3]}</span></div>
          </div>
          <p className="flow-caption">{site.flowCaption}</p>
        </section>

        <section className="architecture-section site-section">
          <div className="architecture-head">
            <p className="eyebrow">{site.architectureEyebrow}</p>
            <h2>{site.architectureTitle}</h2>
          </div>
          <div className="architecture-diagram">
            <article className="architecture-card">
              <div className="architecture-card-heading"><span className="architecture-icon"><Cpu size={19} aria-hidden="true" /></span><div><p>01 / LINUX MPU</p><h3>{site.linuxTitle}</h3></div></div>
              <ul>{site.linuxItems.map((item) => <li key={item}><span aria-hidden="true" />{item}</li>)}</ul>
            </article>
            <div className="processor-link"><span className="processor-link-line" aria-hidden="true" /><span className="processor-link-label">{site.linkLabel}</span><span className="processor-link-line" aria-hidden="true" /></div>
            <article className="architecture-card architecture-card-mcu">
              <div className="architecture-card-heading"><span className="architecture-icon"><ShieldCheck size={19} aria-hidden="true" /></span><div><p>02 / SAFETY CONTROLLER</p><h3>{site.mcuTitle}</h3></div></div>
              <ul>{site.mcuItems.map((item) => <li key={item}><span aria-hidden="true" />{item}</li>)}</ul>
            </article>
          </div>
        </section>

        <section className="science-section site-section" id="science">
          <div className="science-mark"><Atom size={26} strokeWidth={1.3} aria-hidden="true" /></div>
          <div className="science-copy">
            <p className="eyebrow">{site.safetyEyebrow}</p>
            <h2>{site.safetyTitle}</h2>
            <p>{site.safetyBody}</p>
          </div>
          <span className="prototype-chip">{site.prototype}</span>
        </section>
      </main>
      <footer className="site-footer">
        <div className="footer-brand"><span>AquaSentinel</span><span>{site.footerTagline}</span></div>
        <p className="footer-disclaimer">{site.footerDisclaimer}</p>
        <div className="footer-links">
          <a href="https://github.com/WulfaW/AquaSentinel" target="_blank" rel="noreferrer">{site.repository}<span aria-hidden="true">↗</span></a>
          <a href="https://github.com/WulfaW/AquaSentinel/tree/main/docs" target="_blank" rel="noreferrer">{site.docs}<span aria-hidden="true">↗</span></a>
          <Link href="/dashboard">{site.navDashboard}<ArrowRight size={14} aria-hidden="true" /></Link>
        </div>
      </footer>
    </div>
  );
}
