import { FormEvent, useEffect, useState } from "react";
import { supabase, supabaseConfigured } from "./supabase";

export function AuthPanel() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [userEmail, setUserEmail] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!supabase) return;
    supabase.auth.getSession().then(({ data }) => setUserEmail(data.session?.user.email ?? null));
    const { data } = supabase.auth.onAuthStateChange((_event, session) => setUserEmail(session?.user.email ?? null));
    const onExpired = () => { setUserEmail(null); setMessage("Your session expired. Please sign in again."); };
    window.addEventListener("research-auth-expired", onExpired);
    return () => { data.subscription.unsubscribe(); window.removeEventListener("research-auth-expired", onExpired); };
  }, []);

  if (!supabaseConfigured || !supabase) return <span className="environment-badge">Local mode</span>;

  async function submit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setMessage(null);
    const { error } = await supabase!.auth.signInWithPassword({ email: email.trim(), password });
    setBusy(false);
    setMessage(error ? error.message : "Signed in");
  }

  async function signOut() {
    setBusy(true);
    const { error } = await supabase!.auth.signOut();
    setBusy(false);
    setMessage(error ? error.message : "Signed out");
  }

  if (userEmail) return <div className="auth-status"><span title={userEmail}>Signed in as {userEmail}</span><button type="button" onClick={signOut} disabled={busy}>Sign out</button></div>;
  return <form className="auth-form" onSubmit={submit} aria-label="Sign in">
    <label className="sr-only" htmlFor="auth-email">Email</label>
    <input id="auth-email" type="email" value={email} onChange={(event) => setEmail(event.target.value)} placeholder="Email" required />
    <label className="sr-only" htmlFor="auth-password">Password</label>
    <input id="auth-password" type="password" value={password} onChange={(event) => setPassword(event.target.value)} placeholder="Password" required />
    <button type="submit" disabled={busy}>{busy ? "Signing in…" : "Sign in"}</button>
    {message && <span className="auth-message" role="status">{message}</span>}
  </form>;
}
