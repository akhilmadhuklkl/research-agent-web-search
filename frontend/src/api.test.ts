import { beforeEach, describe, expect, it, vi } from "vitest";
import { cancelAsyncResearchRun, createAsyncResearchRun, createResearchRun, getDiagnostics, getEvaluationSummary, listResearchHistory, streamAsyncResearch } from "./api";

const fetchMock = vi.fn();

class FakeEventSource {
  static latest: FakeEventSource;
  onmessage: ((event: MessageEvent) => void) | null = null;
  onerror: (() => void) | null = null;
  closed = false;
  constructor(readonly url: string) { FakeEventSource.latest = this; }
  close() { this.closed = true; }
  emit(state: Record<string, unknown>) { this.onmessage?.({ data: JSON.stringify(state) } as MessageEvent); }
  fail() { this.onerror?.(); }
}

describe("frontend API client", () => {
  beforeEach(() => {
    fetchMock.mockReset();
    vi.stubGlobal("fetch", fetchMock);
    vi.stubGlobal("EventSource", FakeEventSource);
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

  it("parses terminal SSE updates and closes the stream", () => {
    const onUpdate = vi.fn();
    const onError = vi.fn();
    streamAsyncResearch("run-1", onUpdate, onError);
    expect(FakeEventSource.latest.url).toBe("http://localhost:8010/api/research/async/run-1/events");
    FakeEventSource.latest.emit({ run_id: "run-1", status: "completed", stages: ["report"] });
    expect(onUpdate).toHaveBeenCalledWith(expect.objectContaining({ status: "completed" }));
    expect(FakeEventSource.latest.closed).toBe(true);
    FakeEventSource.latest.fail();
    expect(onError).toHaveBeenCalledTimes(1);
  });
});
