"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { Pause, Play, Search } from "lucide-react";

import { translateReason, useLang } from "@/lib/i18n";
import { useCopy } from "@/lib/copy";
import { useDashboard } from "@/lib/dashboard-context";
import { eventSeverity, eventSource } from "@/lib/presentation";

export function LogsPage() {
  const { ui } = useCopy();
  const { t } = useLang();
  const { data } = useDashboard();
  const [query, setQuery] = useState("");
  const [source, setSource] = useState("all");
  const [severity, setSeverity] = useState("all");
  const [paused, setPaused] = useState(false);
  const logViewport = useRef<HTMLDivElement>(null);
  const events = useMemo(() => data.events
    .filter((event) => source === "all" || eventSource(event.type) === source)
    .filter((event) => severity === "all" || eventSeverity(event.type) === severity)
    .filter((event) => `${event.type} ${event.detail ?? ""}`.toLowerCase().includes(query.toLowerCase()))
    .sort((a, b) => Date.parse(b.ts) - Date.parse(a.ts)), [data.events, source, severity, query]);

  useEffect(() => {
    if (!paused && logViewport.current) logViewport.current.scrollTop = 0;
  }, [data.events, paused]);

  return (
    <>
      <div className="page-heading"><p className="page-eyebrow">{data.events.length}{" "}{ui.eventRecords}</p><h2>{ui.logsTitle}</h2><p>{ui.logsSubtitle}</p></div>
      <section className="log-toolbar panel-card">
        <label className="filter-search"><span className="sr-only">{ui.filterSearch}</span><Search size={16} aria-hidden="true" /><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder={ui.filterSearch} /></label>
        <label className="filter-field"><span>{ui.source}</span><select value={source} onChange={(event) => setSource(event.target.value)}><option value="all">{ui.filterAll}</option>{Object.entries(ui.eventSource).map(([key, value]) => <option key={key} value={key}>{value}</option>)}</select></label>
        <label className="filter-field"><span>{ui.severity}</span><select value={severity} onChange={(event) => setSeverity(event.target.value)}><option value="all">{ui.filterAll}</option>{Object.entries(ui.eventSeverity).map(([key, value]) => <option key={key} value={key}>{value}</option>)}</select></label>
        <button className={`action-button${paused ? " is-paused" : ""}`} type="button" onClick={() => setPaused((value) => !value)} aria-pressed={paused}>
          {paused ? <Play size={15} aria-hidden="true" /> : <Pause size={15} aria-hidden="true" />}{paused ? ui.resumeAutoscroll : ui.pauseAutoscroll}
        </button>
      </section>
      <section className="panel-card log-panel">
        <div className="log-panel-heading"><span>{ui.timestamp}</span><span>{ui.source}</span><span>{ui.event}</span><span>{ui.severity}</span></div>
        <div ref={logViewport} className="log-viewport" aria-live="off" tabIndex={0} aria-label={ui.logsTitle}>
          {!events.length ? <div className="empty-state">{ui.noEvents}</div> : events.map((event) => {
            const level = eventSeverity(event.type);
            const sourceKey = eventSource(event.type);
            return (
              <article className="log-row" key={event.id}>
                <time dateTime={event.ts}>{new Date(event.ts).toLocaleString(t.locale, { dateStyle: "short", timeStyle: "medium" })}</time>
                <span className={`log-source source-${sourceKey}`}>{ui.eventSource[sourceKey]}</span>
                <span className="log-message"><strong>{t.eventLabels[event.type] ?? event.type}</strong>{event.detail ? <small>{translateReason(event.detail, t)}</small> : null}</span>
                <span className={`severity-badge severity-${level}`}>{ui.eventSeverity[level]}</span>
              </article>
            );
          })}
        </div>
        <div className="log-panel-footer">{events.length} {ui.logResults}<span>{paused ? ui.pauseAutoscroll : ui.resumeAutoscroll}</span></div>
      </section>
      <p className="scientific-footnote"><span aria-hidden="true">i</span>{ui.sourceInference} {ui.logsSubtitle} Credentials and connection secrets are never rendered.</p>
    </>
  );
}
