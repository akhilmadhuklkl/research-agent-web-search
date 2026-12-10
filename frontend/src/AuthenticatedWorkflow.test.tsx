import { cleanup, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const { session, authStateListeners, auth } = vi.hoisted(() => {
  const session = { user: { id: "user-1", email: "user@example.com" } };
  const authStateListeners: Array<(event: string, value: typeof session | null) => void> = [];
  const auth = {
  getSession: vi.fn().mockResolvedValue({ data: { session: null } }),
  onAuthStateChange: vi.fn((callback: (event: string, value: typeof session | null) => void) => { authStateListeners.push(callback); return { data: { subscription: { unsubscribe: vi.fn() } } }; }),
  signInWithPassword: vi.fn().mockImplementation(async () => { authStateListeners.forEach((listener) => listener("SIGNED_IN", session)); return { error: null }; }),
  signOut: vi.fn(), signUp: vi.fn(), resetPasswordForEmail: vi.fn(), updateUser: vi.fn(),
  };
  return { session, authStateListeners, auth };
});

vi.mock("./supabase", () => ({ supabaseConfigured: true, supabase: { auth } }));
vi.mock("./api", () => ({
  listResearchHistory: vi.fn().mockResolvedValue([]),
  getEvaluationSummary: vi.fn().mockResolvedValue({ total_runs: 0, averages: {}, runs: [] }),
  getDiagnostics: vi.fn().mockResolvedValue({ backend: { status: "ok" }, providers: { gemini: { configured: true }, tavily: { configured: true } }, configuration: { model: "test", max_search_queries: 3, max_sources: 4, max_page_chars: 200000, llm_base_url: "https://example.test" }, storage: { reports_directory: "reports", ready: true } }),
  createAsyncResearchRun: vi.fn().mockResolvedValue({ run_id: "run-1", status: "queued" }),
  streamAsyncResearch: vi.fn().mockReturnValue({ close: vi.fn() }),
  cancelAsyncResearchRun: vi.fn(), createFollowUpRun: vi.fn(), getResearchHistory: vi.fn(),
}));

import { App } from "./App";
import * as api from "./api";

describe("authenticated browser workflow", () => {
  beforeEach(() => { vi.clearAllMocks(); authStateListeners.length = 0; });
  afterEach(() => cleanup());

  it("signs in and submits a research question from the workspace", async () => {
    const user = userEvent.setup();
    render(<App />);
    await user.type(screen.getByLabelText("Email"), "user@example.com");
    await user.type(screen.getByLabelText("Password"), "password123");
    await user.click(screen.getByRole("button", { name: "Sign in" }));
    expect(await screen.findByText("Account")).toBeInTheDocument();
    await user.type(screen.getByLabelText("What do you want to research?"), "How do authenticated research agents work?");
    await user.click(screen.getByRole("button", { name: /start research/i }));
    await waitFor(() => expect(api.createAsyncResearchRun).toHaveBeenCalledWith("How do authenticated research agents work?", [], []));
  });
});
