"use client";

import type { DemoScenario } from "@/lib/demo";
import { useCopy } from "@/lib/copy";
import { useDashboard } from "@/lib/dashboard-context";
import { leavePresentation } from "@/lib/supabase";

const scenarios: DemoScenario[] = ["normal", "gradual", "warning", "alarm", "camera", "failsafe", "recovery"];

export function DemoModeControls() {
  const { ui } = useCopy();
  const { data, demoScenario, setDemoScenario, presentation } = useDashboard();
  if (data.mode !== "demo") return null;

  return (
    <section className="demo-banner" aria-label={ui.demo}>
      <div className="demo-banner-copy">
        <span className="demo-banner-dot" aria-hidden="true" />
        <strong>{ui.demo}</strong>
        <span>{ui.demoIsolation}</span>
      </div>
      <label className="demo-scenario-select">
        <span>{ui.demoPanel}</span>
        <select value={demoScenario} onChange={(event) => setDemoScenario(event.target.value as DemoScenario)}>
          {scenarios.map((scenario) => <option key={scenario} value={scenario}>{ui.demoScenarios[scenario]}</option>)}
        </select>
      </label>
      {presentation ? (
        <button type="button" className="btn" onClick={leavePresentation}>{ui.presentationExit}</button>
      ) : null}
    </section>
  );
}
