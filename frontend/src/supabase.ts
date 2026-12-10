import { createClient, type SupabaseClient } from "@supabase/supabase-js";

type PublicEnv = {
  VITE_SUPABASE_URL?: string;
  VITE_SUPABASE_PUBLISHABLE_KEY?: string;
};

const env = (import.meta as ImportMeta & { env?: PublicEnv }).env ?? {};
const url = env.VITE_SUPABASE_URL?.trim() ?? "";
const publishableKey = env.VITE_SUPABASE_PUBLISHABLE_KEY?.trim() ?? "";

export const supabaseConfigured = Boolean(url && publishableKey);

export const supabase: SupabaseClient | null = supabaseConfigured
  ? createClient(url, publishableKey, {
      auth: {
        persistSession: true,
        autoRefreshToken: true,
        detectSessionInUrl: true,
      },
    })
  : null;

export function getSupabaseConfigurationError(): string | null {
  if (supabaseConfigured) return null;
  if (url || publishableKey) {
    return "Both VITE_SUPABASE_URL and VITE_SUPABASE_PUBLISHABLE_KEY are required to enable Supabase.";
  }
  return null;
}
