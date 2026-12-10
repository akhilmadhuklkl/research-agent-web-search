import { cleanup, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "./App";
import * as api from "./api";

vi.mock("./api", () => ({
  listResearchHistory: vi.fn().mockResolvedValue([
    { run_id: "run-1", question: "How does retrieval augmented generation work?", status: "completed", report_path: "report.md", artifact_path: "audit.json", metrics: { evidence_records: 3 }, created_at: "2026-01-01T00:00:00Z" },
  ]),
  getEvaluationSummary: vi.fn().mockResolvedValue({ total_runs: 1, averages: { evidence_source_coverage: 1, evidence_count: 3, conflict_count: 0, failure_count: 0, duration_seconds: 1 }, runs: [] }),
  getDiagnostics: vi.fn().mockResolvedValue({ backend: { status: "ok" }, providers: { gemini: { configured: true }, tavily: { configured: true } }, configuration: { model: "gemini-flash-lite-latest", max_search_queries: 3, max_sources: 4, max_page_chars: 200000, llm_base_url: "https://example.test" }, storage: { reports_directory: "reports", ready: true } }),
  createAsyncResearchRun: vi.fn(), createFollowUpRun: vi.fn(), getResearchHistory: vi.fn(), streamAsyncResearch: vi.fn(), cancelAsyncResearchRun: vi.fn(),
}));

describe("Research Agent UI", () => {
  beforeEach(() => vi.clearAllMocks());
  afterEach(() => cleanup());

  it("validates the minimum research question length", async () => {
    const user = userEvent.setup();
    render(<App />);
    const question = screen.getByLabelText("What do you want to research?");
    const submit = screen.getByRole("button", { name: /start research/i });
    expect(submit).toBeDisabled();
    await user.type(question, "Explain research agents");
    expect(submit).toBeEnabled();
  });

  it("focuses the research editor with the slash shortcut", async () => {
    render(<App />);
    window.dispatchEvent(new KeyboardEvent("keydown", { key: "/" }));
    expect(screen.getByLabelText("What do you want to research?")).toHaveFocus();
  });

  it("submits the research form with Ctrl+Enter", async () => {
    const user = userEvent.setup();
    vi.mocked(api.createAsyncResearchRun).mockResolvedValue({ run_id: "keyboard-run", status: "queued" });
    vi.mocked(api.streamAsyncResearch).mockReturnValue({ close: vi.fn() });
    render(<App />);
    const question = screen.getByLabelText("What do you want to research?");
    await user.type(question, "How do keyboard shortcuts help research?");
    await user.keyboard("{Control>}{Enter}{/Control}");
    await waitFor(() => expect(api.createAsyncResearchRun).toHaveBeenCalledWith("How do keyboard shortcuts help research?", [], []));
  });

  it("returns focus to the research editor with Escape", async () => {
    const user = userEvent.setup();
    render(<App />);
    const question = screen.getByLabelText("What do you want to research?");
    await user.click(screen.getByLabelText("Preferred domains"));
    await user.keyboard("{Escape}");
    expect(question).toHaveFocus();
  });

  it("filters saved research history by question", async () => {
    const user = userEvent.setup();
    render(<App />);
    expect(await screen.findByText("How does retrieval augmented generation work?")).toBeInTheDocument();
    await user.type(screen.getByLabelText("Search saved questions"), "quantum");
    expect(screen.getByText(/No saved questions match/)).toBeInTheDocument();
  });

  it("selects a saved run for comparison", async () => {
    const user = userEvent.setup();
    render(<App />);
    const checkbox = await screen.findByRole("checkbox", { name: /select how does retrieval/i });
    await user.click(checkbox);
    expect(screen.getByRole("heading", { name: "Run comparison" })).toBeInTheDocument();
  });

  it("shows diagnostics without exposing provider secrets", async () => {
    render(<App />);
    expect(await screen.findByRole("heading", { name: "System diagnostics" })).toBeInTheDocument();
    expect(screen.getByText("Gemini key").parentElement).toHaveTextContent("configured");
    expect(screen.queryByText(/secret/i)).not.toBeInTheDocument();
  });

  it("shows a recovery message when the browser goes offline", async () => {
    render(<App />);
    window.dispatchEvent(new Event("offline"));
    expect(await screen.findByRole("alert")).toHaveTextContent("You’re offline");
  });

  it("shows live progress and lets the user cancel a run", async () => {
    const user = userEvent.setup();
    vi.mocked(api.createAsyncResearchRun).mockResolvedValue({ run_id: "async-1", status: "queued" });
    vi.mocked(api.streamAsyncResearch).mockImplementation((_runId, onUpdate) => {
      onUpdate({ run_id: "async-1", status: "running", stages: ["discovery"], current_stage: "processing" });
      return { close: vi.fn() };
    });
    render(<App />);
    await user.type(screen.getByLabelText("What do you want to research?"), "How do research agents work?");
    await user.click(screen.getByRole("button", { name: /start research/i }));
    expect(await screen.findByRole("button", { name: "Cancel research" })).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Cancel research" }));
    expect(api.cancelAsyncResearchRun).toHaveBeenCalledWith("async-1");
  });

  it("copies a completed report for export", async () => {
    const user = userEvent.setup();
    vi.mocked(api.createAsyncResearchRun).mockResolvedValue({ run_id: "async-copy", status: "queued" });
    vi.mocked(api.streamAsyncResearch).mockImplementation((_runId, onUpdate) => {
      onUpdate({ run_id: "async-copy", status: "completed", stages: ["report"], history_id: "saved-copy" });
      return { close: vi.fn() };
    });
    vi.mocked(api.getResearchHistory).mockResolvedValue({ run_id: "saved-copy", question: "How do research agents work?", report_markdown: "# Report", report_path: "report.md", artifact_path: "audit.json", metrics: {}, artifact: {} });
    Object.defineProperty(navigator, "clipboard", { configurable: true, value: { writeText: vi.fn().mockResolvedValue(undefined) } });
    render(<App />);
    await user.type(screen.getByLabelText("What do you want to research?"), "How do research agents work?");
    await user.click(screen.getByRole("button", { name: /start research/i }));
    await user.click(await screen.findByRole("button", { name: "Copy report" }));
    expect(await screen.findByText("Report copied")).toBeInTheDocument();
  });

  it("loads a completed report after the async stream finishes", async () => {
    const user = userEvent.setup();
    vi.mocked(api.createAsyncResearchRun).mockResolvedValue({ run_id: "async-2", status: "queued" });
    vi.mocked(api.streamAsyncResearch).mockImplementation((_runId, onUpdate) => {
      onUpdate({ run_id: "async-2", status: "completed", stages: ["discovery", "processing", "extraction", "validation", "conflicts", "report"], history_id: "saved-2" });
      return { close: vi.fn() };
    });
    vi.mocked(api.getResearchHistory).mockResolvedValue({ run_id: "saved-2", question: "How do research agents work?", report_markdown: "# Research report\n\n- A supported finding [1]\n", report_path: "report.md", artifact_path: "audit.json", metrics: { queries: 1, sources: 1, pages_processed: 1, evidence_records: 1, duration_seconds: 1 }, artifact: { sources: [{ url: "https://example.test" }], evidence: [{ source_url: "https://example.test", supporting_text: "support" }], conflicts: [], source_failures: [], evidence_failures: [], stages: ["discovery", "processing", "extraction", "validation", "conflicts", "report"] } });
    render(<App />);
    await user.type(screen.getByLabelText("What do you want to research?"), "How do research agents work?");
    await user.click(screen.getByRole("button", { name: /start research/i }));
    await waitFor(() => expect(screen.getByText("A supported finding")).toBeInTheDocument());
    expect(screen.getByText("A supported finding")).toBeInTheDocument();
    expect(screen.getByText("Supporting evidence")).toBeInTheDocument();
    expect(screen.getByText("Audit timeline")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Download audit .json" })).toBeInTheDocument();
  });
});
