import { FormEvent, useEffect, useState } from "react";
import { supabase, supabaseConfigured } from "./supabase";

export function AuthPanel() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [userEmail, setUserEmail] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [mode, setMode] = useState<"signin" | "signup" | "reset">("signin");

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
    const normalizedEmail = email.trim();
    const result = mode === "signin"
      ? await supabase!.auth.signInWithPassword({ email: normalizedEmail, password })
      : mode === "signup"
        ? await supabase!.auth.signUp({ email: normalizedEmail, password })
        : await supabase!.auth.resetPasswordForEmail(normalizedEmail);
    setBusy(false);
    setMessage(result.error ? result.error.message : mode === "signin" ? "Signed in" : mode === "signup" ? "Check your email to confirm your account" : "Password reset email sent");
  }

  async function signOut() {
    setBusy(true);
    const { error } = await supabase!.auth.signOut();
    setBusy(false);
    setMessage(error ? error.message : "Signed out");
  }

  if (userEmail) return <div className="auth-status" aria-live="polite"><span title={userEmail}>Signed in as {userEmail}</span><button type="button" onClick={signOut} disabled={busy}>Sign out</button></div>;
  const title = mode === "signin" ? "Sign in" : mode === "signup" ? "Create account" : "Reset password";
  return <form className="auth-form" onSubmit={submit} aria-label={title}>
    <label className="sr-only" htmlFor="auth-email">Email</label>
    <input id="auth-email" type="email" autoComplete="email" value={email} onChange={(event) => setEmail(event.target.value)} placeholder="Email" required />
    {mode !== "reset" && <><label className="sr-only" htmlFor="auth-password">Password</label><input id="auth-password" type="password" autoComplete={mode === "signin" ? "current-password" : "new-password"} value={password} onChange={(event) => setPassword(event.target.value)} placeholder="Password" minLength={6} required /></>}
    <button type="submit" disabled={busy}>{busy ? "Working…" : title}</button>
    <div className="auth-links">
      {mode !== "signin" && <button type="button" onClick={() => { setMode("signin"); setMessage(null); }}>Sign in</button>}
      {mode !== "signup" && <button type="button" onClick={() => { setMode("signup"); setMessage(null); }}>Create account</button>}
      {mode !== "reset" && <button type="button" onClick={() => { setMode("reset"); setMessage(null); }}>Forgot password?</button>}
    </div>
    {message && <span className="auth-message" role="status" aria-live="polite">{message}</span>}
  </form>;
}
