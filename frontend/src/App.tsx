import { FormEvent, ReactNode, useEffect, useRef, useState } from "react";
import { cancelAsyncResearchRun, createAsyncResearchRun, createFollowUpRun, getDiagnostics, getEvaluationSummary, getResearchHistory, listResearchHistory, streamAsyncResearch, AsyncResearchState, Diagnostics, EvaluationSummary, ResearchHistoryItem, ResearchRunAccepted } from "./api";
import { AuthPanel } from "./AuthPanel";

const MIN_QUESTION_LENGTH = 12;
const MAX_QUESTION_LENGTH = 500;

const workflowSteps = [
  "Plan focused search queries",
  "Search and rank sources",
  "Read and clean pages",
  "Extract supported evidence",
  "Write a cited report",
];
const workflowStageGroups = [["discovery"], ["processing"], ["extraction"], ["validation"], ["conflicts", "report"]];

function renderInlineText(text: string, keyPrefix: string) {
  const tokens = text.split(/(\[\d+(?:,\s*Page\s+\d+)?\]|\[[^\]]+\]\(https?:\/\/[^)]+\))/g).filter(Boolean);
  return tokens.map((token, index) => {
    if (/^\[\d+(?:,\s*Page\s+\d+)?\]$/.test(token)) return <sup className="citation-ref" key={`${keyPrefix}-citation-${index}`}>{token}</sup>;
    const link = token.match(/^\[([^\]]+)\]\((https?:\/\/[^)]+)\)$/);
    if (link) return <a href={link[2]} target="_blank" rel="noreferrer" key={`${keyPrefix}-link-${index}`}>{link[1]}</a>;
    return token;
  });
}

function renderReport(markdown: string) {
  const lines = markdown.split("\n");
  const rendered: ReactNode[] = [];
  let index = 0;
  while (index < lines.length) {
    const line = lines[index];
    if (line.startsWith("# ")) rendered.push(<h3 key={index}>{renderInlineText(line.slice(2), `line-${index}`)}</h3>);
    else if (line.startsWith("## ")) rendered.push(<h4 key={index}>{renderInlineText(line.slice(3), `line-${index}`)}</h4>);
    else if (line.startsWith("- ")) {
      const items = [];
      const listStart = index;
      while (index < lines.length && lines[index].startsWith("- ")) {
        items.push(<li key={`${listStart}-${index}`}>{renderInlineText(lines[index].slice(2), `list-${index}`)}</li>);
        index += 1;
      }
      rendered.push(<ul key={`list-${listStart}`}>{items}</ul>);
      continue;
    } else {
      const source = line.match(/^\[(\d+)\]:\s+(https?:\/\/\S+)$/);
      if (source) rendered.push(<p className="report-source" key={index}><strong>[{source[1]}]</strong> <a href={source[2]} target="_blank" rel="noreferrer">{source[2]}</a></p>);
      else if (line.trim()) rendered.push(<p key={index}>{renderInlineText(line, `line-${index}`)}</p>);
      else rendered.push(<span className="report-spacer" key={index} />);
    }
    index += 1;
  }
  return rendered;
}

function getQuality(artifact: Record<string, any>, conflicts: Array<Record<string, string>>, sourceFailures: Array<Record<string, string>>, evidenceFailures: Array<Record<string, string>>) {
  const evidence = Array.isArray(artifact.evidence) ? artifact.evidence : [];
  const supportedClaims = evidence.filter((item: Record<string, string>) => Boolean(item.source_url && item.supporting_text)).length;
  const citationCoverage = evidence.length ? supportedClaims / evidence.length : 1;
  const issues = sourceFailures.length + evidenceFailures.length;
  const trust = citationCoverage >= 0.9 && issues === 0 && conflicts.length === 0 ? "high" : citationCoverage >= 0.75 ? "review" : "low";
  return { citation_coverage: Math.round(citationCoverage * 100), supported_claims: supportedClaims, rejected_evidence: evidenceFailures.length, conflicts: conflicts.length, issues, trust } as const;
}

export function App() {
  const questionRef = useRef<HTMLTextAreaElement>(null);
  const [online, setOnline] = useState(() => navigator.onLine);
  const [question, setQuestion] = useState("");
  const [submittedQuestion, setSubmittedQuestion] = useState<string | null>(null);
  const [requestState, setRequestState] = useState<"idle" | "submitting" | "completed" | "cancelled" | "error">("idle");
  const [requestError, setRequestError] = useState<string | null>(null);
  const [result, setResult] = useState<ResearchRunAccepted | null>(null);
  const [liveProgress, setLiveProgress] = useState<AsyncResearchState | null>(null);
  const [history, setHistory] = useState<ResearchHistoryItem[]>([]);
  const [historySearch, setHistorySearch] = useState("");
  const [historyStatus, setHistoryStatus] = useState("all");
  const [comparisonIds, setComparisonIds] = useState<string[]>([]);
  const [evaluation, setEvaluation] = useState<EvaluationSummary | null>(null);
  const [diagnostics, setDiagnostics] = useState<Diagnostics | null>(null);
  const [followUp, setFollowUp] = useState("");
  const [excludedDomains, setExcludedDomains] = useState("");
  const [preferredDomains, setPreferredDomains] = useState("");
  const [exportMessage, setExportMessage] = useState<string | null>(null);
  const trimmedQuestion = question.trim();
  const isValid = trimmedQuestion.length >= MIN_QUESTION_LENGTH;
  const showQuestionError = question.length > 0 && !isValid;
  const summaryMetrics = result?.metrics ?? liveProgress?.metrics ?? {};
  const summaryStatus = requestState === "submitting" ? "Running" : requestState === "completed" ? "Completed" : requestState === "cancelled" ? "Cancelled" : requestState === "error" ? "Needs attention" : "Ready";
  const completedWorkflowSteps = result ? workflowSteps.length : workflowStageGroups.filter((group) => group.every((stage) => liveProgress?.stages.includes(stage))).length;
  const filteredHistory = history.filter((item) => item.question.toLowerCase().includes(historySearch.trim().toLowerCase()) && (historyStatus === "all" || item.status === historyStatus));
  const evidenceRecords = result?.audit_artifact?.evidence ?? [];
  const comparisonRuns = history.filter((item) => comparisonIds.includes(item.run_id));
  const timelineStages = result?.stages ?? liveProgress?.stages ?? [];
  const timelineCurrent = liveProgress?.current_stage ?? null;

  useEffect(() => {
    const markOnline = () => setOnline(true);
    const markOffline = () => setOnline(false);
    window.addEventListener("online", markOnline);
    window.addEventListener("offline", markOffline);
    listResearchHistory().then(setHistory).catch(() => setHistory([]));
    getEvaluationSummary().then(setEvaluation).catch(() => setEvaluation(null));
    getDiagnostics().then(setDiagnostics).catch(() => setDiagnostics(null));
    return () => { window.removeEventListener("online", markOnline); window.removeEventListener("offline", markOffline); };
  }, []);

  useEffect(() => {
    const onShortcut = (event: KeyboardEvent) => {
      const target = event.target as HTMLElement | null;
      const editing = target?.tagName === "INPUT" || target?.tagName === "TEXTAREA" || target?.isContentEditable;
      if (event.key === "/" && !editing) { event.preventDefault(); questionRef.current?.focus(); }
      if (event.key === "Escape") questionRef.current?.focus();
    };
    window.addEventListener("keydown", onShortcut);
    return () => window.removeEventListener("keydown", onShortcut);
  }, []);

  function downloadReport() {
    if (!result) return;
    const blob = new Blob([result.report_markdown], { type: "text/markdown" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "research-report.md";
    link.click();
    URL.revokeObjectURL(url);
  }

  function downloadAudit() {
    if (!result?.audit_artifact) return;
    const blob = new Blob([JSON.stringify(result.audit_artifact, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "research-audit.json";
    link.click();
    URL.revokeObjectURL(url);
  }

  async function copyReport() {
    if (!result) return;
    try { await navigator.clipboard.writeText(result.report_markdown); setExportMessage("Report copied"); }
    catch { setExportMessage("Copy is unavailable in this browser"); }
  }

  async function shareReport() {
    if (!result) return;
    try {
      const share = (navigator as Navigator & { share?: Navigator["share"] }).share;
      const canShare = typeof share === "function";
      if (canShare) await share({ title: result.question, text: result.report_markdown });
      else await navigator.clipboard.writeText(result.report_markdown);
      setExportMessage(canShare ? "Share sheet opened" : "Report copied for sharing");
    } catch { setExportMessage("Sharing was cancelled"); }
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!isValid) return;
    setRequestState("submitting");
    setRequestError(null);
    try {
      const splitDomains = (value: string) => value.split(",").map((domain) => domain.trim()).filter(Boolean);
      const queued = await createAsyncResearchRun(trimmedQuestion, splitDomains(excludedDomains), splitDomains(preferredDomains));
      setLiveProgress({ run_id: queued.run_id, status: "queued", stages: [] });
      setSubmittedQuestion(trimmedQuestion);
      streamAsyncResearch(queued.run_id, (state) => {
        setLiveProgress(state);
        if (state.status === "cancelled") { setRequestState("cancelled"); setRequestError("Research was cancelled. You can start a new question whenever you’re ready."); }
        if (state.status === "failed") { setRequestState("error"); setRequestError(state.error ?? "The background research run failed."); }
        if (state.status === "running") setRequestState("submitting");
        if (state.status === "completed" && state.history_id) {
          getResearchHistory(state.history_id).then((saved) => {
            const artifact = saved.artifact ?? {};
            const conflicts = artifact.conflicts ?? [], sourceFailures = artifact.source_failures ?? [], evidenceFailures = artifact.evidence_failures ?? [];
            setResult({ run_id: saved.run_id, status: "completed", question: saved.question, report_markdown: saved.report_markdown, report_path: saved.report_path, artifact_path: saved.artifact_path, source_urls: (artifact.sources ?? []).map((source: { url: string }) => source.url), conflicts, source_failures: sourceFailures, evidence_failures: evidenceFailures, stages: artifact.stages ?? [], metrics: saved.metrics ?? {}, quality: getQuality(artifact, conflicts, sourceFailures, evidenceFailures), audit_artifact: artifact });
            setRequestState("completed"); listResearchHistory().then(setHistory).catch(() => undefined); getEvaluationSummary().then(setEvaluation).catch(() => undefined);
          }).catch(() => {
            setRequestState("error");
            setRequestError("The completed research report could not be loaded.");
          });
        }
      }, () => {
        setRequestState((current) => current === "submitting" ? "error" : current);
        setRequestError((current) => current ?? "The research progress stream was interrupted. Check the saved runs and try again.");
      });
    } catch {
      setRequestState("error");
      setRequestError("The research service is unavailable. Start the FastAPI server and try again.");
    }
  }

  async function handleCancel() {
    if (!liveProgress || requestState !== "submitting") return;
    try { await cancelAsyncResearchRun(liveProgress.run_id); }
    catch { setRequestError("The research run could not be cancelled. It may have already finished."); }
  }

  async function openHistory(runId: string) {
    try {
      const saved = await getResearchHistory(runId);
      const artifact = saved.artifact ?? {};
      const conflicts = artifact.conflicts ?? [], sourceFailures = artifact.source_failures ?? [], evidenceFailures = artifact.evidence_failures ?? [];
      setResult({
        run_id: saved.run_id,
        status: "completed",
        question: saved.question,
        report_markdown: saved.report_markdown,
        report_path: saved.report_path,
        artifact_path: saved.artifact_path,
        source_urls: (artifact.sources ?? []).map((source: { url: string }) => source.url),
        conflicts,
        source_failures: sourceFailures,
        evidence_failures: evidenceFailures,
        stages: artifact.stages ?? [],
        metrics: saved.metrics ?? {},
        quality: getQuality(artifact, conflicts, sourceFailures, evidenceFailures),
        audit_artifact: artifact,
      });
      setSubmittedQuestion(saved.question);
      setRequestState("completed");
    } catch {
      setRequestError("The saved research run could not be opened.");
    }
  }

  async function handleFollowUp(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!result || followUp.trim().length < MIN_QUESTION_LENGTH) return;
    setRequestState("submitting");
    try {
      const next = await createFollowUpRun(result.run_id, followUp.trim());
      setResult(next); setLiveProgress(null); setSubmittedQuestion(next.question); setFollowUp(""); setRequestState("completed");
      listResearchHistory().then(setHistory).catch(() => undefined); getEvaluationSummary().then(setEvaluation).catch(() => undefined);
    } catch { setRequestState("error"); setRequestError("The follow-up research request could not be completed."); }
  }

  return (
    <main className="shell">
      <div className="app-frame">
        <header className="topbar">
          <div className="brand-mark"><span aria-hidden="true">✦</span> Sourcepilot</div>
          <div className="topbar-actions"><span className="environment-badge">Local prototype</span><AuthPanel /></div>
        </header>
        {!online && <div className="offline-banner" role="alert">You’re offline. Existing results remain available, but new research and account actions will wait until you reconnect.</div>}
        <section className="hero" aria-labelledby="page-title">
        <span className="eyebrow">Research workspace</span>
        <h1 id="page-title">Research Agent</h1>
        <p>
          Ask a question. Follow the evidence. Build a report you can trust.
        </p>
        <form className="question-form" onSubmit={handleSubmit}>
          <label htmlFor="research-question">What do you want to research?</label>
          <p id="question-help" className="sr-only">Enter a specific research question with at least {MIN_QUESTION_LENGTH} characters.</p>
          <textarea
            ref={questionRef}
            onKeyDown={(event) => { if ((event.ctrlKey || event.metaKey) && event.key === "Enter") { event.preventDefault(); event.currentTarget.form?.requestSubmit(); } }}
            id="research-question"
            aria-describedby="question-help"
            value={question}
            maxLength={MAX_QUESTION_LENGTH}
            onChange={(event) => setQuestion(event.target.value)}
            placeholder="For example: How is RAG improving enterprise AI systems?"
            rows={4}
          />
          <div className="form-meta">
            <span>{question.length}/{MAX_QUESTION_LENGTH}</span>
            <span>{isValid ? "Ready to explore" : `Enter at least ${MIN_QUESTION_LENGTH} characters`} · <kbd>/</kbd> focus · <kbd>Ctrl/Cmd+Enter</kbd> submit</span>
          </div>
          {showQuestionError && (
            <p className="inline-message error-message" role="alert">
              Your question needs a little more detail so the agent can search precisely.
            </p>
          )}
          <button type="submit" disabled={!isValid || requestState === "submitting"}>
            {requestState === "submitting" ? "Researching…" : "Start research"} <span aria-hidden="true">→</span>
          </button>
          {requestState === "submitting" && <button className="cancel-button" type="button" onClick={handleCancel}>Cancel research</button>}
          <div className="domain-controls"><input value={preferredDomains} onChange={(event) => setPreferredDomains(event.target.value)} placeholder="Preferred domains (optional)" aria-label="Preferred domains" /><input value={excludedDomains} onChange={(event) => setExcludedDomains(event.target.value)} placeholder="Exclude domains (optional)" aria-label="Exclude domains" /></div>
        </form>
        {requestError && <div className="request-recovery"><p className="inline-message error-message" role="alert">{requestError}</p>{requestState === "error" && submittedQuestion && <button type="button" onClick={() => { setQuestion(submittedQuestion); setRequestState("idle"); setRequestError(null); }}>Retry research</button>}</div>}
        {submittedQuestion && (
          <div className="status-pill" role="status" aria-live="polite">
            {requestState === "completed" ? "Research complete" : requestState === "cancelled" ? "Research cancelled" : "Question captured"}: “{submittedQuestion}”
          </div>
        )}
        {result && <div className="metrics-strip" aria-label="Research run summary" role="region">
          <span><strong>{result.metrics.queries}</strong> queries</span>
          <span><strong>{result.metrics.sources}</strong> sources</span>
          <span><strong>{result.metrics.pages_processed}</strong> pages</span>
          <span><strong>{result.metrics.evidence_records}</strong> evidence</span>
          <span><strong>{result.metrics.duration_seconds}s</strong> duration</span>
        </div>}
        {(result || liveProgress) && <section className="observability-card" aria-labelledby="observability-title">
          <div className="card-heading"><div><span className="eyebrow">Run observability</span><h2 id="observability-title">Research summary</h2></div><span className={`run-status status-${requestState}`}>{summaryStatus}</span></div>
          <div className="observability-grid">
            <div><span>Current stage</span><strong>{liveProgress?.current_stage ?? (result ? "report saved" : "waiting")}</strong></div>
            <div><span>Queries</span><strong>{summaryMetrics.queries ?? "—"}</strong></div>
            <div><span>Sources</span><strong>{summaryMetrics.sources ?? result?.source_urls.length ?? "—"}</strong></div>
            <div><span>Pages</span><strong>{summaryMetrics.pages_processed ?? "—"}</strong></div>
            <div><span>Evidence</span><strong>{summaryMetrics.evidence_records ?? "—"}</strong></div>
            <div><span>Duration</span><strong>{summaryMetrics.duration_seconds !== undefined ? `${summaryMetrics.duration_seconds}s` : "in progress"}</strong></div>
            <div><span>Conflicts</span><strong>{result ? result.conflicts.length : "—"}</strong></div>
            <div><span>Issues</span><strong>{result ? result.source_failures.length + result.evidence_failures.length : "—"}</strong></div>
          </div>
            {(result || liveProgress) && <div className="audit-timeline"><span className="eyebrow">Audit timeline</span><ol>{timelineStages.map((stage, index) => { const isCurrent = !result && stage === timelineCurrent; const isFailed = !result && liveProgress?.status === "failed" && isCurrent; return <li className={isCurrent ? "timeline-active" : isFailed ? "timeline-failed" : ""} key={`${stage}-${index}`}><span className="timeline-marker">{isFailed ? "!" : isCurrent ? "•" : "✓"}</span><div><strong>{stage}</strong><small>{isFailed ? "Failed" : isCurrent ? "In progress" : "Completed successfully"}</small></div></li>; })}{!result && liveProgress?.status === "cancelled" && <li className="timeline-failed"><span className="timeline-marker">×</span><div><strong>Run cancelled</strong><small>Stopped by the user</small></div></li>}</ol></div>}
        </section>}
        {result?.quality && <section className="quality-card" aria-labelledby="quality-title">
          <div className="card-heading"><div><span className="eyebrow">Evidence review</span><h2 id="quality-title">Report quality</h2></div><span className={`trust-badge trust-${result.quality.trust}`}>{result.quality.trust === "high" ? "Ready to use" : result.quality.trust === "review" ? "Review first" : "Low confidence"}</span></div>
          <div className="quality-grid">
            <div><strong>{result.quality.citation_coverage}%</strong><span>Citation coverage</span></div>
            <div><strong>{result.quality.supported_claims}</strong><span>Supported claims</span></div>
            <div><strong>{result.quality.rejected_evidence}</strong><span>Rejected evidence</span></div>
            <div><strong>{result.quality.conflicts}</strong><span>Conflicts</span></div>
            <div><strong>{result.quality.issues}</strong><span>Total issues</span></div>
          </div>
        </section>}
        {result && <p className="save-note">Saved locally as <code>{result.report_path}</code> with audit data in <code>{result.artifact_path}</code>.</p>}
        {result && <form className="follow-up-form" onSubmit={handleFollowUp}><label htmlFor="follow-up-question">Ask a follow-up</label><div><input id="follow-up-question" value={followUp} onChange={(event) => setFollowUp(event.target.value)} placeholder="What should we investigate next?" /><button type="submit" disabled={followUp.trim().length < MIN_QUESTION_LENGTH || requestState === "submitting"}>Research</button></div></form>}
        {history.length > 0 && <section className="history-card" aria-labelledby="history-title">
          <div className="card-heading"><div><span className="eyebrow">Local archive</span><h2 id="history-title">Recent research</h2></div><span className="card-badge">{filteredHistory.length}/{history.length} runs</span></div>
          <div className="history-filters"><input className="history-search" value={historySearch} onChange={(event) => setHistorySearch(event.target.value)} placeholder="Search saved questions" aria-label="Search saved questions" /><select value={historyStatus} onChange={(event) => setHistoryStatus(event.target.value)} aria-label="Filter history by status"><option value="all">All statuses</option><option value="completed">Completed</option><option value="failed">Failed</option><option value="cancelled">Cancelled</option></select></div>
          {filteredHistory.length > 0 ? <ul className="history-list">{filteredHistory.slice(0, 10).map((item) => <li key={item.run_id}><label className="history-select"><input type="checkbox" checked={comparisonIds.includes(item.run_id)} disabled={!comparisonIds.includes(item.run_id) && comparisonIds.length >= 2} onChange={() => setComparisonIds((current) => current.includes(item.run_id) ? current.filter((id) => id !== item.run_id) : [...current, item.run_id])} aria-label={`Select ${item.question} for comparison`} /><button type="button" onClick={() => openHistory(item.run_id)}>{item.question}</button></label><small>{item.status} · {item.metrics.evidence_records ?? 0} evidence · {new Date(item.created_at).toLocaleString()}</small></li>)}</ul> : <p className="history-empty">No saved questions match “{historySearch}”.</p>}
          {comparisonRuns.length > 0 && <section className="comparison-card" aria-labelledby="comparison-title"><div className="card-heading"><h3 id="comparison-title">Run comparison</h3><span className="card-badge">{comparisonRuns.length}/2 selected</span></div><div className="comparison-grid">{comparisonRuns.map((item) => <article key={item.run_id}><strong>{item.question}</strong><span>{item.status}</span><dl><div><dt>Evidence</dt><dd>{item.metrics.evidence_records ?? 0}</dd></div><div><dt>Sources</dt><dd>{item.metrics.sources ?? 0}</dd></div><div><dt>Conflicts</dt><dd>{item.metrics.conflicts ?? 0}</dd></div><div><dt>Duration</dt><dd>{item.metrics.duration_seconds ?? 0}s</dd></div></dl></article>)}</div></section>}
        </section>}
        {evaluation && evaluation.total_runs > 0 && <section className="evaluation-card" aria-labelledby="evaluation-title">
          <div className="card-heading"><div><span className="eyebrow">Quality over time</span><h2 id="evaluation-title">Evaluation dashboard</h2></div><span className="card-badge">{evaluation.total_runs} runs</span></div>
          <div className="evaluation-averages">
            <div><strong>{Math.round((evaluation.averages.evidence_source_coverage ?? 0) * 100)}%</strong><span>Avg citation coverage</span></div>
            <div><strong>{(evaluation.averages.evidence_count ?? 0).toFixed(1)}</strong><span>Avg evidence</span></div>
            <div><strong>{(evaluation.averages.conflict_count ?? 0).toFixed(1)}</strong><span>Avg conflicts</span></div>
            <div><strong>{(evaluation.averages.failure_count ?? 0).toFixed(1)}</strong><span>Avg issues</span></div>
            <div><strong>{(evaluation.averages.duration_seconds ?? 0).toFixed(1)}s</strong><span>Avg duration</span></div>
          </div>
          <ul className="evaluation-list">{evaluation.runs.slice(0, 5).map((run) => <li key={run.run_id}><span>{run.question}</span><small>{Math.round((run.quality.evidence_source_coverage ?? 0) * 100)}% coverage · {run.quality.evidence_count ?? 0} evidence · {new Date(run.created_at).toLocaleDateString()}</small></li>)}</ul>
        </section>}
        {diagnostics && <section className="diagnostics-card" aria-labelledby="diagnostics-title">
          <div className="card-heading"><div><span className="eyebrow">Local setup</span><h2 id="diagnostics-title">System diagnostics</h2></div><span className={`run-status ${diagnostics.storage.ready && diagnostics.providers.gemini.configured && diagnostics.providers.tavily.configured ? "status-completed" : "status-error"}`}>{diagnostics.storage.ready && diagnostics.providers.gemini.configured && diagnostics.providers.tavily.configured ? "Ready" : "Needs setup"}</span></div>
          <div className="diagnostic-list"><span>Version <strong>{diagnostics.version ?? "local"}</strong></span><span>Backend <strong>{diagnostics.backend.status}</strong></span><span>Gemini key <strong>{diagnostics.providers.gemini.configured ? "configured" : "missing"}</strong></span><span>Tavily key <strong>{diagnostics.providers.tavily.configured ? "configured" : "missing"}</strong></span><span>Model <strong>{diagnostics.configuration.model}</strong></span><span>Limits <strong>{diagnostics.configuration.max_search_queries} queries · {diagnostics.configuration.max_sources} sources</strong></span><span>Reports folder <strong>{diagnostics.storage.ready ? "writable" : "not ready"}</strong></span><span>Auth <strong>{diagnostics.authentication?.supabase_enabled ? "Supabase enabled" : "local mode"}</strong></span><span>History <strong>{diagnostics.supabase_history?.mode ?? "local-sqlite"}</strong></span></div>
          {(!diagnostics.providers.gemini.configured || !diagnostics.providers.tavily.configured) && <p className="diagnostic-help">Add the missing provider key to your local <code>.env</code> file, then restart the backend.</p>}
        </section>}
        <section className="progress-card" aria-labelledby="progress-title">
          <div className="progress-heading">
            <div>
              <span className="eyebrow">Pipeline preview</span>
              <h2 id="progress-title">Research stages</h2>
            </div>
            <span className="step-count">{completedWorkflowSteps}/{workflowSteps.length}</span>
          </div>
          <ol className="progress-list" aria-label="Research pipeline progress">
            {workflowSteps.map((step, index) => {
              const stages = workflowStageGroups[index];
              const complete = result !== null || stages.every((stage) => liveProgress?.stages.includes(stage));
              const active = !complete && stages.includes(liveProgress?.current_stage ?? "");
              return <li key={step} className={`progress-step ${complete ? "complete" : active ? "active" : "pending"}`}>
                <span className="step-marker" aria-hidden="true">{complete ? "✓" : "○"}</span>
                <span>{step}{active && <span className="sr-only">, currently running</span>}{complete && <span className="sr-only">, complete</span>}</span>
              </li>;
            })}
          </ol>
        </section>
        <section className="workspace-grid" aria-label="Research output">
          <article className="output-card report-card" aria-labelledby="report-title">
            <div className="card-heading">
              <div>
                <span className="eyebrow">Your synthesis</span>
                <h2 id="report-title">Research report</h2>
              </div>
              {result ? <div className="download-actions"><button className="download-button" type="button" onClick={copyReport}>Copy report</button><button className="download-button" type="button" onClick={shareReport}>Share</button><button className="download-button" type="button" onClick={downloadReport}>Download .md</button>{result.audit_artifact && <button className="download-button" type="button" onClick={downloadAudit}>Download audit .json</button>}{exportMessage && <span className="export-message" role="status">{exportMessage}</span>}</div> : <span className="card-badge">Markdown</span>}
            </div>
            {result ? <div className="report-content">{renderReport(result.report_markdown)}</div> : <div className="empty-state">
              <span className="empty-icon" aria-hidden="true">✦</span>
              <h3>Your report will appear here</h3>
              <p>Start a research run to turn verified evidence into a clear, cited answer.</p>
            </div>}
          </article>
          <aside className="output-card sources-card" aria-labelledby="sources-title">
            <div className="card-heading">
              <div>
                <span className="eyebrow">Evidence trail</span>
                <h2 id="sources-title">Sources</h2>
              </div>
              <span className="card-badge">{result?.source_urls.length ?? 0} found</span>
            </div>
            {result ? <>
              <ol className="source-list">{result.source_urls.map((url, index) => <li key={url}><span>{index + 1}</span><a href={url} target="_blank" rel="noreferrer">{url}</a></li>)}</ol>
              {evidenceRecords.length > 0 && <div className="evidence-panel"><div className="card-heading"><h3>Supporting evidence</h3><span className="card-badge">{evidenceRecords.length} records</span></div><ul className="evidence-list">{evidenceRecords.slice(0, 8).map((item: { claim?: string; supporting_text?: string; source_url?: string }, index: number) => <li key={`${item.source_url ?? "evidence"}-${index}`}><strong>{item.claim ?? `Evidence ${index + 1}`}</strong><p>{item.supporting_text ?? "No excerpt recorded."}</p>{item.source_url && <a href={item.source_url} target="_blank" rel="noreferrer">Open source</a>}</li>)}</ul></div>}
              {result.conflicts.length > 0 && <details className="audit-disclosure" open><summary>{result.conflicts.length} disagreement{result.conflicts.length === 1 ? "" : "s"} detected</summary><div className="warning-panel" role="note">{result.conflicts.map((conflict, index) => <p key={index}><strong>{conflict.topic}</strong>: {conflict.position_a} vs. {conflict.position_b}</p>)}</div></details>}
              {result.source_failures.length > 0 && <details className="audit-disclosure"><summary>{result.source_failures.length} source failure{result.source_failures.length === 1 ? "" : "s"}</summary><ul className="audit-failure-list">{result.source_failures.map((failure, index) => <li key={index}><strong>{failure.url ?? "Unknown source"}</strong><span>{failure.error ?? "Source could not be processed."}</span></li>)}</ul></details>}
              {result.evidence_failures.length > 0 && <details className="audit-disclosure"><summary>{result.evidence_failures.length} rejected evidence record{result.evidence_failures.length === 1 ? "" : "s"}</summary><ul className="audit-failure-list">{result.evidence_failures.map((failure, index) => <li key={index}><strong>{failure.source_url ?? "Evidence record"}</strong><span>{failure.error ?? "Evidence did not meet support requirements."}</span></li>)}</ul></details>}
            </> : <div className="source-empty"><p>Trusted sources and supporting excerpts will collect here.</p></div>}
          </aside>
        </section>
        </section>
        <footer className="footer-note">Evidence first · citations always visible</footer>
      </div>
    </main>
  );
}
