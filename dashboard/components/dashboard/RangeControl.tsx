"use client";

import { useCopy } from "@/lib/copy";
import { useDashboard, dashboardRanges } from "@/lib/dashboard-context";
import type { RangeKey } from "@/lib/types";

export function RangeControl() {
  const { ui } = useCopy();
  const { range, setRange } = useDashboard();
  return (
    <div className="range-control" role="group" aria-label={ui.range}>
      {dashboardRanges.map((key) => (
        <button key={key} type="button" className={range === key ? "is-selected" : ""} aria-pressed={range === key} onClick={() => setRange(key as RangeKey)}>
          {ui.ranges[key]}
        </button>
      ))}
    </div>
  );
}
