import { render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ErrorBoundary } from "./ErrorBoundary";

function BrokenWidget(): never {
  throw new Error("render failed");
}

describe("ErrorBoundary", () => {
  afterEach(() => vi.restoreAllMocks());

  it("shows a recovery screen when a child crashes", () => {
    vi.spyOn(console, "error").mockImplementation(() => undefined);
    render(<ErrorBoundary><BrokenWidget /></ErrorBoundary>);
    expect(screen.getByRole("alert")).toHaveTextContent("research workspace needs a restart");
    expect(screen.getByRole("button", { name: "Reload workspace" })).toBeInTheDocument();
  });
});
