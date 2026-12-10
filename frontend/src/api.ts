export type ResearchRunAccepted = {
  run_id: string;
  status: "completed";
  question: string;
  report_markdown: string;
  report_path: string;
  artifact_path: string;
  source_urls: string[];
  conflicts: Array<Record<string, string>>;
  source_failures: Array<Record<string, string>>;
  evidence_failures: Array<Record<string, string>>;
  stages: string[];
  metrics: Record<string, number>;
  audit_artifact?: Record<string, any>;
  quality?: { citation_coverage: number; supported_claims: number; rejected_evidence: number; conflicts: number; issues: number; trust: "high" | "review" | "low" };
};

export type ResearchHistoryItem = {
  run_id: string;
  question: string;
  status: string;
  report_path: string;
  artifact_path: string;
  metrics: Record<string, number>;
  created_at: string;
};
export type EvaluationSummary = { total_runs: number; averages: Record<string, number>; runs: Array<{ run_id: string; question: string; created_at: string; quality: Record<string, number> }> };
export type Diagnostics = { version?: string; backend: { status: string }; providers: { gemini: { configured: boolean }; tavily: { configured: boolean } }; configuration: { model: string; max_search_queries: number; max_sources: number; max_page_chars: number; llm_base_url: string }; storage: { reports_directory: string; ready: boolean }; authentication?: { supabase_enabled: boolean }; supabase_history?: { configured: boolean; mode: string } };

export type AsyncResearchAccepted = { run_id: string; status: "queued" };
export type AsyncResearchState = {
  run_id: string;
  status: "queued" | "running" | "completed" | "failed" | "cancelled";
  current_stage?: string | null;
  stages: string[];
  metrics?: Record<string, number>;
  history_id?: string;
  error?: string;
};

import { supabase } from "./supabase";

export class ApiError extends Error {
  constructor(message: string, readonly status: number) {
    super(message);
    this.name = "ApiError";
  }
}

const API_BASE_URL =
  (globalThis as { __RESEARCH_API_BASE_URL__?: string }).__RESEARCH_API_BASE_URL__ ??
  "http://localhost:8010";

async function authorizedFetch(input: RequestInfo | URL, init: RequestInit = {}): Promise<Response> {
  const headers = new Headers(init.headers);
  let hasAuthHeader = false;
  if (supabase) {
    const { data } = await supabase.auth.getSession();
    if (data.session?.access_token) {
      headers.set("Authorization", `Bearer ${data.session.access_token}`);
      hasAuthHeader = true;
    }
  }
  const response = hasAuthHeader || init.headers ? await fetch(input, { ...init, headers }) : await fetch(input, init);
  if (response.status === 401) {
    window.dispatchEvent(new CustomEvent("research-auth-expired"));
    await supabase?.auth.signOut();
  }
  return response;
}

export async function createResearchRun(question: string, excludedDomains: string[] = [], preferredDomains: string[] = []): Promise<ResearchRunAccepted> {
  const response = await authorizedFetch(`${API_BASE_URL}/api/research`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, excluded_domains: excludedDomains, preferred_domains: preferredDomains }),
  });

  if (!response.ok) {
    throw new Error(`Research request failed with status ${response.status}`);
  }

  return response.json() as Promise<ResearchRunAccepted>;
}

export async function listResearchHistory(): Promise<ResearchHistoryItem[]> {
  const response = await authorizedFetch(`${API_BASE_URL}/api/history`);
  if (!response.ok) throw new Error(`History request failed with status ${response.status}`);
  return response.json() as Promise<ResearchHistoryItem[]>;
}

export async function getEvaluationSummary(): Promise<EvaluationSummary> {
  const response = await authorizedFetch(`${API_BASE_URL}/api/evaluation/summary`);
  if (!response.ok) throw new Error(`Evaluation request failed with status ${response.status}`);
  return response.json() as Promise<EvaluationSummary>;
}

export async function getDiagnostics(): Promise<Diagnostics> {
  const response = await authorizedFetch(`${API_BASE_URL}/api/diagnostics`);
  if (!response.ok) throw new Error(`Diagnostics request failed with status ${response.status}`);
  return response.json() as Promise<Diagnostics>;
}

export async function getResearchHistory(runId: string): Promise<Record<string, any>> {
  const response = await authorizedFetch(`${API_BASE_URL}/api/history/${runId}`);
  if (!response.ok) throw new Error(`Saved run request failed with status ${response.status}`);
  return response.json() as Promise<Record<string, any>>;
}

export async function createFollowUpRun(runId: string, question: string): Promise<ResearchRunAccepted> {
  const response = await authorizedFetch(`${API_BASE_URL}/api/research/follow-up`, {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ run_id: runId, question }),
  });
  if (!response.ok) throw new Error(`Follow-up request failed with status ${response.status}`);
  return response.json() as Promise<ResearchRunAccepted>;
}

export async function createAsyncResearchRun(question: string, excludedDomains: string[] = [], preferredDomains: string[] = []): Promise<AsyncResearchAccepted> {
  const response = await authorizedFetch(`${API_BASE_URL}/api/research/async`, {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, excluded_domains: excludedDomains, preferred_domains: preferredDomains }),
  });
  if (!response.ok) throw new Error(`Async research request failed with status ${response.status}`);
  return response.json() as Promise<AsyncResearchAccepted>;
}

export async function cancelAsyncResearchRun(runId: string): Promise<void> {
  const response = await authorizedFetch(`${API_BASE_URL}/api/research/async/${runId}`, { method: "DELETE" });
  if (!response.ok) throw new Error(`Cancellation failed with status ${response.status}`);
}

export type ResearchStreamHandle = { close: () => void };

export function streamAsyncResearch(runId: string, onUpdate: (state: AsyncResearchState) => void, onError: () => void): ResearchStreamHandle {
  const controller = new AbortController();
  let finished = false;
  const finish = () => { finished = true; controller.abort(); };
  void (async () => {
    try {
      const response = await authorizedFetch(`${API_BASE_URL}/api/research/async/${runId}/events`, { signal: controller.signal });
      if (!response.ok || !response.body) throw new Error(`Research stream failed with status ${response.status}`);
      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";
      while (!finished) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const messages = buffer.split("\n\n");
        buffer = messages.pop() ?? "";
        for (const message of messages) {
          const data = message.split("\n").find((line) => line.startsWith("data: "))?.slice(6);
          if (!data) continue;
          const state = JSON.parse(data) as AsyncResearchState;
          onUpdate(state);
          if (["completed", "failed", "cancelled"].includes(state.status)) finish();
        }
      }
    } catch (error) {
      if (!finished && !(error instanceof DOMException && error.name === "AbortError")) onError();
    }
  })();
  return { close: finish };
}
