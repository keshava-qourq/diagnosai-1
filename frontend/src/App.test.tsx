import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

const get = vi.fn();
const post = vi.fn();
vi.mock("@/api/client", () => ({
  api: { GET: (...a: unknown[]) => get(...a), POST: (...a: unknown[]) => post(...a) },
}));
vi.mock("@/screens/SignIn", () => ({ default: () => <p>{"sign-in-screen"}</p> }));
vi.mock("@/screens/Worklist", () => ({ default: () => <p>{"worklist-screen"}</p> }));
vi.mock("@/screens/CaseSummary", () => ({ default: () => <p>{"case-screen"}</p> }));
vi.mock("@/screens/PatientPortal", () => ({ default: () => <p>{"portal-screen"}</p> }));
vi.mock("@/screens/OdysseyReplay", () => ({ default: () => <p>{"replay-screen"}</p> }));
vi.mock("@/screens/DemoConsole", () => ({ default: () => <p>{"console-screen"}</p> }));

import App from "./App";

const renderAt = (path: string) =>
  render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  );

beforeEach(() => {
  get.mockReset();
  post.mockReset();
});

describe("App", () => {
  it("opens on Sign in, with no menu around it", () => {
    renderAt("/");
    expect(screen.getByText("sign-in-screen")).toBeTruthy();
    expect(screen.queryByRole("link", { name: "Worklist" })).toBeNull();
  });

  it("[AC-134] a clinician reaches the worklist and sees the clinical menu", async () => {
    get.mockResolvedValue({ data: { role: "clinician" } });
    renderAt("/worklist");
    expect(await screen.findByText("worklist-screen")).toBeTruthy();
    expect(screen.getByRole("link", { name: "Case summary" })).toBeTruthy();
  });

  it("[AC-135] a demo viewer is taken to the replay and the menu hides other views", async () => {
    get.mockResolvedValue({ data: { role: "demo-viewer" } });
    renderAt("/odyssey-replay");
    expect(await screen.findByText("replay-screen")).toBeTruthy();
    expect(screen.queryByRole("link", { name: "Worklist" })).toBeNull();
    expect(screen.queryByRole("link", { name: "Demo console" })).toBeNull();
  });

  it("[AC-136] a demo viewer typing a clinician address is refused", async () => {
    get.mockResolvedValue({ data: { role: "demo-viewer" } });
    renderAt("/case-summary");
    expect(await screen.findByText("replay-screen")).toBeTruthy();
    expect(screen.queryByText("case-screen")).toBeNull();
  });

  it("[AC-137] signing out calls logout, clears the session and returns to sign-in", async () => {
    get.mockResolvedValue({ data: { role: "clinician" } });
    post.mockResolvedValue({ data: {} });
    window.localStorage.setItem("session_token", "t");
    renderAt("/worklist");
    fireEvent.click(await screen.findByRole("button", { name: "Sign out" }));
    expect(await screen.findByText("sign-in-screen")).toBeTruthy();
    expect(post).toHaveBeenCalledWith("/api/auth/logout");
    expect(window.localStorage.getItem("session_token")).toBeNull();
  });

  it("[AC-138] an expired session on the next action returns to sign-in", async () => {
    get.mockResolvedValueOnce({ data: { role: "clinician" } });
    get.mockResolvedValue({ error: {} });
    renderAt("/worklist");
    fireEvent.click(await screen.findByRole("link", { name: "Case summary" }));
    expect(await screen.findByText("sign-in-screen")).toBeTruthy();
  });

  it("[AC-139] a deactivated account's session is refused", async () => {
    get.mockResolvedValue({ error: {} });
    renderAt("/patient-portal");
    expect(await screen.findByText("sign-in-screen")).toBeTruthy();
    expect(screen.queryByText("portal-screen")).toBeNull();
  });

  it("[AC-136] without a session the screen is not shown", async () => {
    get.mockResolvedValue({ error: {} });
    renderAt("/worklist");
    expect(await screen.findByText("sign-in-screen")).toBeTruthy();
    expect(screen.queryByText("worklist-screen")).toBeNull();
  });
});
