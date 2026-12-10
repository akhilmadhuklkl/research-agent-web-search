import { beforeEach, describe, expect, it, vi } from "vitest";
import { cancelAsyncResearchRun, createAsyncResearchRun, createResearchRun, getDiagnostics, getEvaluationSummary, listResearchHistory, streamAsyncResearch } from "./api";

const fetchMock = vi.fn();

describe("frontend API client", () => {
  beforeEach(() => {
    fetchMock.mockReset();
    vi.stubGlobal("fetch", fetchMock);
  });

  it("sends research questions and domain controls", async () => {
    fetchMock.mockResolvedValue({ ok: true, json: async () => ({ run_id: "saved", status: "completed" }) });
    await createResearchRun("How does evidence retrieval work?", ["reddit.com"], ["nature.com"]);
    expect(fetchMock).toHaveBeenCalledWith("http://localhost:8010/api/research", expect.objectContaining({ method: "POST", body: JSON.stringify({ question: "How does evidence retrieval work?", excluded_domains: ["reddit.com"], preferred_domains: ["nature.com"] }) }));
  });

  it("loads diagnostics, evaluation, and history resources", async () => {
    fetchMock.mockResolvedValue({ ok: true, json: async () => ({}) });
    await getDiagnostics(); await getEvaluationSummary(); await listResearchHistory();
    expect(fetchMock).toHaveBeenCalledTimes(3);
    expect(fetchMock.mock.calls.map(([url]) => url)).toEqual(["http://localhost:8010/api/diagnostics", "http://localhost:8010/api/evaluation/summary", "http://localhost:8010/api/history"]);
  });

  it("reports HTTP failures and sends cancellation", async () => {
    fetchMock.mockResolvedValue({ ok: false, status: 502 });
    await expect(createAsyncResearchRun("How does failure handling work?")).rejects.toThrow("status 502");
    fetchMock.mockResolvedValue({ ok: true });
    await cancelAsyncResearchRun("run-1");
    expect(fetchMock).toHaveBeenLastCalledWith("http://localhost:8010/api/research/async/run-1", { method: "DELETE" });
  });

  it("notifies the UI when an authenticated session expires", async () => {
    const expired = vi.fn();
    window.addEventListener("research-auth-expired", expired);
    fetchMock.mockResolvedValue({ ok: false, status: 401 });
    await expect(createAsyncResearchRun("How does session recovery work?")).rejects.toThrow("status 401");
    expect(expired).toHaveBeenCalledTimes(1);
    window.removeEventListener("research-auth-expired", expired);
  });

  it("sends an authenticated fetch request for the progress stream", async () => {
    const onUpdate = vi.fn();
    const onError = vi.fn();
    const encoder = new TextEncoder();
    fetchMock.mockResolvedValue({ ok: true, body: { getReader: () => ({ read: vi.fn().mockResolvedValueOnce({ done: false, value: encoder.encode('data: {"run_id":"run-1","status":"completed","stages":["report"]}\n\n') }).mockResolvedValueOnce({ done: true }) }) } });
    const stream = streamAsyncResearch("run-1", onUpdate, onError);
    await vi.waitFor(() => expect(onUpdate).toHaveBeenCalledWith(expect.objectContaining({ status: "completed" })));
    expect(fetchMock).toHaveBeenLastCalledWith("http://localhost:8010/api/research/async/run-1/events", expect.objectContaining({ signal: expect.any(AbortSignal) }));
    stream.close();
    expect(onError).not.toHaveBeenCalled();
  });
});
