import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

const post = vi.fn();
vi.mock("@/api/client", () => ({
  api: { POST: (...a: unknown[]) => post(...a) },
}));

import SignIn from "./SignIn";

const renderScreen = () =>
  render(
    <MemoryRouter>
      <SignIn />
    </MemoryRouter>,
  );

async function fill(email: string, password: string) {
  const user = userEvent.setup();
  await user.type(screen.getByLabelText("Email address"), email);
  await user.type(screen.getByLabelText("Password"), password);
  await user.click(screen.getByRole("button", { name: /^Sign in/ }));
  return user;
}

beforeEach(() => {
  post.mockReset();
});

describe("SignIn", () => {
  it("[AC-129] shows the role after a successful sign-in", async () => {
    post.mockResolvedValue({
      data: { token: "t", role: "clinician", passwordChangeRequired: false },
    });
    renderScreen();
    await fill("a@b.demo", crypto.randomUUID());
    expect(await screen.findByText(/Role: Clinician/)).toBeTruthy();
    expect(screen.getByText("Worklist", { selector: "strong" })).toBeTruthy();
  });

  it("[AC-130] shows a generic refusal on a failed sign-in", async () => {
    post.mockResolvedValue({ error: {}, response: { status: 401 } });
    renderScreen();
    await fill("x@y.demo", crypto.randomUUID());
    const alert = await screen.findByRole("alert");
    expect(alert.textContent).toContain("do not match an active account");
  });

  it("[AC-131] requires a new password before continuing", async () => {
    post.mockResolvedValueOnce({
      data: { token: "t", role: "clinician", passwordChangeRequired: true },
    });
    renderScreen();
    await fill("a@b.demo", "<set-at-first-login>");
    expect(await screen.findByText("Choose a new password")).toBeTruthy();
    expect(screen.queryByText(/You are signed in/)).toBeNull();

    post.mockResolvedValueOnce({ data: { passwordChangeRequired: false } });
    const user = userEvent.setup();
    const next = crypto.randomUUID();
    await user.type(screen.getByLabelText("New password"), next);
    await user.type(screen.getByLabelText("Confirm new password"), next);
    await user.click(screen.getByRole("button", { name: "Save password and continue" }));
    await waitFor(() => expect(screen.getByText(/You are signed in/)).toBeTruthy());
  });

  it("[AC-133] explains accounts are provisioned by the team", () => {
    renderScreen();
    expect(screen.getByText(/Accounts are\s+provisioned by the team/)).toBeTruthy();
    expect(screen.queryByText(/create account|register now/i)).toBeNull();
  });
});
