import { FormEvent, useState } from "react";

const MIN_QUESTION_LENGTH = 12;
const MAX_QUESTION_LENGTH = 500;

export function App() {
  const [question, setQuestion] = useState("");
  const [submittedQuestion, setSubmittedQuestion] = useState<string | null>(null);
  const trimmedQuestion = question.trim();
  const isValid = trimmedQuestion.length >= MIN_QUESTION_LENGTH;

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (isValid) setSubmittedQuestion(trimmedQuestion);
  }

  return (
    <main className="shell">
      <section className="hero" aria-labelledby="page-title">
        <span className="eyebrow">Research workspace</span>
        <h1 id="page-title">Research Agent</h1>
        <p>
          Ask a question. Follow the evidence. Build a report you can trust.
        </p>
        <form className="question-form" onSubmit={handleSubmit}>
          <label htmlFor="research-question">What do you want to research?</label>
          <textarea
            id="research-question"
            value={question}
            maxLength={MAX_QUESTION_LENGTH}
            onChange={(event) => setQuestion(event.target.value)}
            placeholder="For example: How is RAG improving enterprise AI systems?"
            rows={4}
          />
          <div className="form-meta">
            <span>{question.length}/{MAX_QUESTION_LENGTH}</span>
            <span>{isValid ? "Ready to explore" : `Enter at least ${MIN_QUESTION_LENGTH} characters`}</span>
          </div>
          <button type="submit" disabled={!isValid}>
            Start research <span aria-hidden="true">→</span>
          </button>
        </form>
        {submittedQuestion && (
          <div className="status-pill" role="status">
            Question captured: “{submittedQuestion}”
          </div>
        )}
      </section>
    </main>
  );
}
