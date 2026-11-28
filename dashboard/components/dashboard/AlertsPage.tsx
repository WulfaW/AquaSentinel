"use client";

import { useMemo, useState } from "react";
import { Search, ShieldAlert } from "lucide-react";

import { ResetControl } from "@/components/ResetControl";
import { translateReason, useLang } from "@/lib/i18n";
import { useCopy } from "@/lib/copy";
import { useDashboard } from "@/lib/dashboard-context";
import { eventSeverity, formatValue, nearestReading } from "@/lib/presentation";

export function AlertsPage() {
  const { ui } = useCopy();
  const { t } = useLang();
  const { data, latest, deviceId, now, online, team } = useDashboard();
  const [severity, setSeverity] = useState("all");
  const [eventType, setEventType] = useState("all");
  const [search, setSearch] = useState("");
  const [fromDate, setFromDate] = useState("");
  const [toDate, setToDate] = useState("");
  const eventTypes = useMemo(() => [...new Set(data.events.map((event) => event.type))].sort(), [data.events]);
  const events = useMemo(() => data.events
    .filter((event) => severity === "all" || eventSeverity(event.type) === severity)
    .filter((event) => eventType === "all" || event.type === eventType)
    .filter((event) => !fromDate || event.ts.slice(0, 10) >= fromDate)
    .filter((event) => !toDate || event.ts.slice(0, 10) <= toDate)
    .filter((event) => `${event.type} ${event.detail ?? ""} ${t.eventLabels[event.type] ?? ""}`.toLowerCase().includes(search.toLowerCase()))
    .sort((a, b) => Date.parse(b.ts) - Date.parse(a.ts)), [data.events, severity, eventType, search, fromDate, toDate, t.eventLabels]);

  return (
    <>
      <div className="page-heading"><p className="page-eyebrow">{data.events.length}{" "}{ui.eventRecords}</p><h2>{ui.alertsTitle}</h2><p>{ui.alertsSubtitle}</p></div>
      {team.status === "member" ? <ResetControl deviceId={deviceId} latest={latest} events={data.events} online={online} now={now} /> : null}
      <section className="panel-card alert-filter-panel" aria-label={ui.filterSeverity}>
        <label className="filter-field"><span>{ui.filterSeverity}</span><select value={severity} onChange={(event) => setSeverity(event.target.value)}><option value="all">{ui.filterAll}</option><option value="critical">{ui.eventSeverity.critical}</option><option value="warning">{ui.eventSeverity.warning}</option><option value="info">{ui.eventSeverity.info}</option></select></label>
        <label className="filter-field"><span>{ui.filterEvent}</span><select value={eventType} onChange={(event) => setEventType(event.target.value)}><option value="all">{ui.filterAll}</option>{eventTypes.map((type) => <option key={type} value={type}>{t.eventLabels[type] ?? type}</option>)}</select></label>
        <label className="filter-field"><span>{ui.fromDate}</span><input type="date" value={fromDate} onChange={(event) => setFromDate(event.target.value)} aria-label={ui.fromDate} /></label>
        <label className="filter-field"><span>{ui.toDate}</span><input type="date" value={toDate} onChange={(event) => setToDate(event.target.value)} aria-label={ui.toDate} /></label>
        <label className="filter-search"><span className="sr-only">{ui.filterSearch}</span><Search size={16} aria-hidden="true" /><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder={ui.filterSearch} /></label>
        <button className="text-button" type="button" onClick={() => { setSeverity("all"); setEventType("all"); setSearch(""); setFromDate(""); setToDate(""); }}>{ui.clearFilters}</button>
      </section>
      <section className="alert-list" aria-live="polite">
        {!events.length ? <div className="panel-card empty-state"><ShieldAlert size={22} aria-hidden="true" /><strong>{ui.noEvents}</strong></div> : events.map((event) => {
          const level = eventSeverity(event.type);
          const related = nearestReading(event, data.readings);
          return (
            <article key={event.id} className={`alert-card alert-${level}`}>
              <div className="alert-card-indicator"><span aria-hidden="true" /></div>
              <div className="alert-card-main">
                <div className="alert-card-top"><span className={`severity-badge severity-${level}`}>{ui.eventSeverity[level]}</span><time dateTime={event.ts}>{new Date(event.ts).toLocaleString(t.locale, { dateStyle: "medium", timeStyle: "medium" })}</time></div>
                <h3>{t.eventLabels[event.type] ?? event.type}</h3>
                {event.detail ? <p>{translateReason(event.detail, t)}</p> : null}
                <div className="alert-card-meta">
                  <span>{ui.acknowledgement}: <strong>{ui.notTracked}</strong></span>
                  <span>{ui.resolution}: <strong>{ui.notAvailable}</strong></span>
                  <span>{ui.event}: <strong>{event.type}</strong></span>
                  {related ? <span>{ui.relatedReading}: <strong>{related.state} · {formatValue(related.speed, 2, ` ${related.unit}/s`)}</strong></span> : <span>{ui.relatedReading}: <strong>{ui.noRelatedReading}</strong></span>}
                </div>
              </div>
            </article>
          );
        })}
      </section>
    </>
  );
}
