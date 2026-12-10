import { describe, expect, it } from "vitest";
import { getSupabaseConfigurationError, supabase, supabaseConfigured } from "./supabase";

describe("Supabase configuration", () => {
  it("keeps Supabase disabled when public environment values are absent", () => {
    expect(supabaseConfigured).toBe(false);
    expect(supabase).toBeNull();
    expect(getSupabaseConfigurationError()).toBeNull();
  });
});
