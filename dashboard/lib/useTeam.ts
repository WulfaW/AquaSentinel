"use client";

// Team login: Supabase Auth with e-mail + password. Only accounts whose e-mail is in
// the team_members table may reset an alarm; the database checks that again in
// request_reset(), so hiding the button is just for clarity.

import { useCallback, useEffect, useState } from "react";

import type { SupabaseClient } from "@supabase/supabase-js";

import { supabase as liveClient } from "./supabase";

export type TeamStatus = "unavailable" | "signed-out" | "checking" | "member" | "not-member";

export interface Team {
  status: TeamStatus;
  email: string | null;
  signIn: (email: string, password: string) => Promise<string | null>; // error message or null
  signOut: () => Promise<void>;
}

/** `supabase` null: no team actions (demo / presentation mode never touches the real database). */
export function useTeam(supabase: SupabaseClient | null = liveClient): Team {
  const [email, setEmail] = useState<string | null>(null);
  const [status, setStatus] = useState<TeamStatus>(supabase ? "checking" : "unavailable");

  useEffect(() => {
    if (!supabase) {
      setEmail(null);
      setStatus("unavailable");
      return;
    }
    const client = supabase;
    let cancelled = false;

    const check = async (userEmail: string | null) => {
      setEmail(userEmail);
      if (!userEmail) {
        setStatus("signed-out");
        return;
      }
      setStatus("checking");
      const { data, error } = await client.rpc("is_team_member");
      if (!cancelled) setStatus(!error && data === true ? "member" : "not-member");
    };

    client.auth.getSession().then(({ data }) => check(data.session?.user.email ?? null));
    const { data: sub } = client.auth.onAuthStateChange((event, session) => {
      // Token refreshes don't change who is signed in.
      if (event === "SIGNED_IN" || event === "SIGNED_OUT" || event === "USER_UPDATED") {
        // Supabase advises not to await other calls inside this callback.
        setTimeout(() => check(session?.user.email ?? null), 0);
      }
    });
    return () => {
      cancelled = true;
      sub.subscription.unsubscribe();
    };
  }, [supabase]);

  const signIn = useCallback(async (userEmail: string, password: string) => {
    if (!supabase) return "not configured";
    const { error } = await supabase.auth.signInWithPassword({ email: userEmail.trim(), password });
    return error ? error.message : null;
  }, [supabase]);

  const signOut = useCallback(async () => {
    await supabase?.auth.signOut();
  }, [supabase]);

  return { status, email, signIn, signOut };
}
