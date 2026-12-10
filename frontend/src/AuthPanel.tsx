import { FormEvent, useEffect, useState } from "react";
import { supabase, supabaseConfigured } from "./supabase";

export function AuthPanel() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [userEmail, setUserEmail] = useState<string | null>(null);
  const [userId, setUserId] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [mode, setMode] = useState<"signin" | "signup" | "reset">("signin");
  const [settingsMode, setSettingsMode] = useState<"email" | "password" | null>(null);
  const [settingsValue, setSettingsValue] = useState("");

  useEffect(() => {
    if (!supabase) return;
    const updateSession = (session: { user?: { email?: string; id?: string } } | null) => { setUserEmail(session?.user?.email ?? null); setUserId(session?.user?.id ?? null); };
    supabase.auth.getSession().then(({ data }) => updateSession(data.session));
    const { data } = supabase.auth.onAuthStateChange((_event, session) => updateSession(session));
    const onExpired = () => { setUserEmail(null); setUserId(null); setMessage("Your session expired. Please sign in again."); };
    window.addEventListener("research-auth-expired", onExpired);
    return () => { data.subscription.unsubscribe(); window.removeEventListener("research-auth-expired", onExpired); };
  }, []);

  if (!supabaseConfigured || !supabase) return <span className="environment-badge">Local mode</span>;

  async function submit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setMessage(null);
    const normalizedEmail = email.trim();
    let result;
    try {
      result = mode === "signin"
        ? await supabase!.auth.signInWithPassword({ email: normalizedEmail, password })
        : mode === "signup"
          ? await supabase!.auth.signUp({ email: normalizedEmail, password })
          : await supabase!.auth.resetPasswordForEmail(normalizedEmail);
    } catch {
      result = { error: { message: "Network error. Check your connection and try again." } };
    }
    setBusy(false);
    setMessage(result.error ? result.error.message : mode === "signin" ? "Signed in" : mode === "signup" ? "Check your email to confirm your account" : "Password reset email sent");
  }

  async function signOut() {
    setBusy(true);
    let error;
    try { ({ error } = await supabase!.auth.signOut()); }
    catch { error = { message: "Network error. You can close this session and try again." }; }
    setBusy(false);
    setMessage(error ? error.message : "Signed out");
  }

  async function updateAccount(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    let result;
    try {
      result = settingsMode === "email"
        ? await supabase!.auth.updateUser({ email: settingsValue.trim() })
        : await supabase!.auth.updateUser({ password: settingsValue });
    } catch {
      result = { error: { message: "Network error. Check your connection and try again." } };
    }
    setBusy(false);
    setMessage(result.error ? result.error.message : settingsMode === "email" ? "Confirmation email sent" : "Password updated");
    if (!result.error) { setSettingsMode(null); setSettingsValue(""); }
  }

  if (userEmail) {
    const initials = userEmail.slice(0, 1).toUpperCase();
    return <details className="profile-panel">
      <summary><span className="profile-avatar" aria-hidden="true">{initials}</span><span>Account</span></summary>
      <div className="profile-menu" aria-live="polite">
        <strong>{userEmail}</strong>
        <small>Authenticated session</small>
        {userId && <code title="Supabase user ID">{userId.slice(0, 12)}…</code>}
        <div className="profile-actions"><button type="button" onClick={() => { setSettingsMode("email"); setSettingsValue(""); }}>Change email</button><button type="button" onClick={() => { setSettingsMode("password"); setSettingsValue(""); }}>Change password</button></div>
        {settingsMode && <form className="profile-settings" onSubmit={updateAccount}>
          <label htmlFor="account-setting">{settingsMode === "email" ? "New email" : "New password"}</label>
          <input id="account-setting" type={settingsMode === "email" ? "email" : "password"} autoComplete={settingsMode === "email" ? "email" : "new-password"} minLength={settingsMode === "password" ? 6 : undefined} value={settingsValue} onChange={(event) => setSettingsValue(event.target.value)} required />
          <button type="submit" disabled={busy}>{busy ? "Saving…" : "Save change"}</button>
        </form>}
        <button type="button" onClick={signOut} disabled={busy}>{busy ? "Signing out…" : "Sign out"}</button>
      </div>
    </details>;
  }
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
