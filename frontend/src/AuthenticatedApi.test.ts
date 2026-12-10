import { beforeEach, describe, expect, it, vi } from "vitest";

const { getSession } = vi.hoisted(() => ({ getSession: vi.fn() }));
vi.mock("./supabase", () => ({ supabase: { auth: { getSession } }, supabaseConfigured: true }));

import { createAsyncResearchRun, streamAsyncResearch } from "./api";

describe("authenticated API client", () => {
  const fetchMock = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
    vi.stubGlobal("fetch", fetchMock);
    getSession.mockResolvedValue({ data: { session: { access_token: "secret-access-token" } } });
  });

  it("attaches the bearer token to research requests", async () => {
    fetchMock.mockResolvedValue({ ok: true, json: async () => ({ run_id: "run-1", status: "queued" }) });
    await createAsyncResearchRun("How do authenticated research agents work?");
    expect((fetchMock.mock.calls[0][1].headers as Headers).get("Authorization")).toBe("Bearer secret-access-token");
    expect(fetchMock.mock.calls[0][0]).not.toContain("secret-access-token");
  });

  it("attaches the bearer token to the progress stream", async () => {
    const encoder = new TextEncoder();
    fetchMock.mockResolvedValue({ ok: true, body: { getReader: () => ({ read: vi.fn().mockResolvedValueOnce({ done: true, value: encoder.encode("") }) }) } });
    streamAsyncResearch("run-1", vi.fn(), vi.fn());
    await vi.waitFor(() => expect(fetchMock).toHaveBeenCalled());
    expect((fetchMock.mock.calls[0][1].headers as Headers).get("Authorization")).toBe("Bearer secret-access-token");
  });
});
