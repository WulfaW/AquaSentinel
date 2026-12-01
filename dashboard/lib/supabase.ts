import { createClient, type SupabaseClient } from "@supabase/supabase-js";

const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
const key = process.env.NEXT_PUBLIC_SUPABASE_KEY;

/** Client with the public key (read-only for visitors), or null when not configured (demo mode).
 * A team member's login is kept in this browser so it survives a reload. */
export const supabase: SupabaseClient | null =
  url && key ? createClient(url, key, { auth: { persistSession: true } }) : null;

const PRESENTATION_KEY = "aquasentinel-presentation";

/** Presentation mode: `?demo` on the live site shows the simulated demo instead of the board's data
 * (for showing alarm scenarios to a jury while the device is calm or away). It never touches the
 * database: no reads, writes, logins or reset requests. It lasts for this browser tab; `?demo=0`
 * goes back to live data. */
export function presentationRequested(): boolean {
  if (!supabase) return false; // already the demo
  try {
    const value = new URLSearchParams(window.location.search).get("demo");
    if (value !== null) {
      if (value === "0" || value === "off") window.sessionStorage.removeItem(PRESENTATION_KEY);
      else window.sessionStorage.setItem(PRESENTATION_KEY, "1");
    }
    return window.sessionStorage.getItem(PRESENTATION_KEY) === "1";
  } catch {
    // Storage blocked: the URL alone decides, for this page only.
    const value = new URLSearchParams(window.location.search).get("demo");
    return value !== null && value !== "0" && value !== "off";
  }
}

/** Leave presentation mode and reload with live data. */
export function leavePresentation(): void {
  try {
    window.sessionStorage.removeItem(PRESENTATION_KEY);
  } catch {
    // nothing stored
  }
  const url = new URL(window.location.href);
  url.searchParams.delete("demo");
  window.location.replace(url.toString());
}
