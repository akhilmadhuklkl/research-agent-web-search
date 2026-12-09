import { Component, ErrorInfo, ReactNode } from "react";

type Props = { children: ReactNode };
type State = { hasError: boolean };

export class ErrorBoundary extends Component<Props, State> {
  state: State = { hasError: false };

  static getDerivedStateFromError(): State {
    return { hasError: true };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error("Research Agent UI error", error, info);
  }

  render() {
    if (this.state.hasError) {
      return <main className="recovery-shell"><section className="recovery-card" role="alert"><span className="eyebrow">Something went wrong</span><h1>The research workspace needs a restart</h1><p>The application hit an unexpected display error. Your saved reports remain on disk.</p><button type="button" onClick={() => window.location.reload()}>Reload workspace</button></section></main>;
    }
    return this.props.children;
  }
}
