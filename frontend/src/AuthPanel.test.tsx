import { cleanup, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const auth = vi.hoisted(() => ({
  getSession: vi.fn().mockResolvedValue({ data: { session: null } }),
  onAuthStateChange: vi.fn().mockReturnValue({ data: { subscription: { unsubscribe: vi.fn() } } }),
  signInWithPassword: vi.fn().mockResolvedValue({ error: null }),
  signUp: vi.fn().mockResolvedValue({ error: null }),
  resetPasswordForEmail: vi.fn().mockResolvedValue({ error: null }),
  signOut: vi.fn().mockResolvedValue({ error: null }),
  updateUser: vi.fn().mockResolvedValue({ error: null }),
}));

vi.mock("./supabase", () => ({ supabaseConfigured: true, supabase: { auth } }));
import { AuthPanel } from "./AuthPanel";

describe("AuthPanel", () => {
  beforeEach(() => vi.clearAllMocks());
  afterEach(() => cleanup());

  it("signs in with accessible email and password fields", async () => {
    const user = userEvent.setup();
    render(<AuthPanel />);
    await user.type(screen.getByLabelText("Email"), "user@example.com");
    await user.type(screen.getByLabelText("Password"), "password123");
    await user.click(screen.getByRole("button", { name: "Sign in" }));
    expect(auth.signInWithPassword).toHaveBeenCalledWith({ email: "user@example.com", password: "password123" });
  });

  it("supports account creation and password reset", async () => {
    const user = userEvent.setup();
    render(<AuthPanel />);
    await user.click(screen.getByRole("button", { name: "Create account" }));
    await user.type(screen.getByLabelText("Email"), "new@example.com");
    await user.type(screen.getByLabelText("Password"), "password123");
    await user.click(screen.getByRole("button", { name: "Create account" }));
    expect(auth.signUp).toHaveBeenCalledWith({ email: "new@example.com", password: "password123" });
    await user.click(screen.getByRole("button", { name: "Forgot password?" }));
    await user.click(screen.getByRole("button", { name: "Reset password" }));
    expect(auth.resetPasswordForEmail).toHaveBeenCalledWith("new@example.com");
  });

  it("announces an expired session and exposes the sign-in form again", async () => {
    render(<AuthPanel />);
    window.dispatchEvent(new CustomEvent("research-auth-expired"));
    await waitFor(() => expect(screen.getByRole("status")).toHaveTextContent("session expired"));
  });

  it("shows the authenticated profile panel and supports sign out", async () => {
    auth.getSession.mockResolvedValue({ data: { session: { user: { email: "user@example.com", id: "user-123456789" } } } });
    const user = userEvent.setup();
    render(<AuthPanel />);
    expect(await screen.findByText("Account")).toBeInTheDocument();
    await user.click(screen.getByText("Account"));
    expect(screen.getByText("user@example.com")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Sign out" }));
    expect(auth.signOut).toHaveBeenCalled();
  });

  it("updates the authenticated email and password", async () => {
    auth.getSession.mockResolvedValue({ data: { session: { user: { email: "user@example.com", id: "user-123456789" } } } });
    const user = userEvent.setup();
    render(<AuthPanel />);
    await user.click(await screen.findByText("Account"));
    await user.click(screen.getByRole("button", { name: "Change email" }));
    await user.type(screen.getByLabelText("New email"), "updated@example.com");
    await user.click(screen.getByRole("button", { name: "Save change" }));
    expect(auth.updateUser).toHaveBeenCalledWith({ email: "updated@example.com" });
    await user.click(screen.getByRole("button", { name: "Change password" }));
    await user.type(screen.getByLabelText("New password"), "new-password");
    await user.click(screen.getByRole("button", { name: "Save change" }));
    expect(auth.updateUser).toHaveBeenCalledWith({ password: "new-password" });
  });
});
