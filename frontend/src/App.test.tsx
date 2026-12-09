import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "./App";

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

  it("filters saved research history by question", async () => {
    const user = userEvent.setup();
    render(<App />);
    expect(await screen.findByText("How does retrieval augmented generation work?")).toBeInTheDocument();
    await user.type(screen.getByLabelText("Search saved questions"), "quantum");
    expect(screen.getByText(/No saved questions match/)).toBeInTheDocument();
  });

  it("shows diagnostics without exposing provider secrets", async () => {
    render(<App />);
    expect(await screen.findByRole("heading", { name: "System diagnostics" })).toBeInTheDocument();
    expect(screen.getByText("Gemini key").parentElement).toHaveTextContent("configured");
    expect(screen.queryByText(/secret/i)).not.toBeInTheDocument();
  });
});
