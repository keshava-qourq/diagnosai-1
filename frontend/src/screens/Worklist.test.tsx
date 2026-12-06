import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

const get = vi.fn();
vi.mock("@/api/client", () => ({
  api: { GET: (...a: unknown[]) => get(...a) },
}));

import Worklist from "./Worklist";

const row = (id: string, name: string, tier: string, date: string | null) => ({
  patient_id: id,
  patient_name: name,
  tier,
  reason: "Reason for " + name,
  history_span: "5 years",
  intake_complete: true,
  last_scored_date: date,
});

const body = {
  label: "Current tiers",
  ordering_rule: "High, then Moderate, then Insufficient history, then Low.",
  items: [
    row("p1", "Marcus Hale", "High", "2026-12-02"),
    row("p2", "Luis Moreno", "Insufficient history", "2026-12-01"),
    row("p3", "Elena Sokolova", "Low", "2026-11-26"),
  ],
  matching_count: 3,
};

const renderScreen = () =>
  render(
    <MemoryRouter>
      <Worklist />
    </MemoryRouter>,
  );

describe("Worklist", () => {
  beforeEach(() => {
    get.mockReset();
    get.mockResolvedValue({ data: body });
  });

  it("[AC-075] shows rows in the returned order with the ordering rule", async () => {
    renderScreen();
    await screen.findByText("Marcus Hale");
    const text = document.body.textContent ?? "";
    expect(text.indexOf("Marcus Hale")).toBeLessThan(text.indexOf("Luis Moreno"));
    expect(
      screen.getByText(/High, then Moderate, then Insufficient history, then Low\./),
    ).toBeTruthy();
  });

  it("[AC-154] [AC-155] shows synthetic label and the energy-sector assumption flag", async () => {
    renderScreen();
    await screen.findByText("Marcus Hale");
    expect(screen.getByText(/Synthetic demonstration data\./)).toBeTruthy();
    expect(screen.getByText(/No energy-sector rule/)).toBeTruthy();
    expect(screen.getByText(/awaiting the human to confirm or correct/)).toBeTruthy();
  });

  it("[AC-076] shows the status of a thin-record patient as Insufficient history", async () => {
    renderScreen();
    await screen.findByText("Luis Moreno");
    expect(screen.getAllByText("Insufficient history").length).toBeGreaterThan(0);
  });

  it("[AC-078] shows the last-scored date of each row", async () => {
    renderScreen();
    await screen.findByText("Marcus Hale");
    expect(screen.getByText("2 Dec 2026")).toBeTruthy();
  });

  it("[AC-112] shows the revised status and outcome reason after a refresh", async () => {
    renderScreen();
    await screen.findByText("Marcus Hale");
    get.mockResolvedValue({
      data: {
        ...body,
        items: [{ ...row("p1", "Marcus Hale", "Low", "2026-12-05"), reason: "workup negative" }],
        matching_count: 1,
      },
    });
    await userEvent.click(screen.getByRole("button", { name: "Refresh scores" }));
    await screen.findByText("workup negative");
    expect(screen.queryByText("Reason for Marcus Hale")).toBeNull();
    expect(screen.getAllByText("Low").length).toBeGreaterThan(0);
  });

  it("[AC-077] searches and shows the matching count", async () => {
    renderScreen();
    await screen.findByText("Marcus Hale");
    get.mockResolvedValue({ data: { ...body, items: [body.items[0]], matching_count: 1 } });
    await userEvent.type(screen.getByLabelText(/Search by name/), "Marcus");
    await waitFor(() => expect(screen.getByText(/1 patient matching your filters/)).toBeTruthy());
    expect(get).toHaveBeenLastCalledWith("/api/worklist", {
      params: { query: { search: "Marcus" } },
    });
  });

  it("[AC-077] filters by status", async () => {
    renderScreen();
    await screen.findByText("Marcus Hale");
    await userEvent.click(screen.getByRole("button", { name: "High" }));
    await waitFor(() =>
      expect(get).toHaveBeenLastCalledWith("/api/worklist", {
        params: { query: { status: "High" } },
      }),
    );
  });

  it("[AC-079] shows the one-line reason on a High row", async () => {
    renderScreen();
    expect(await screen.findByText("Reason for Marcus Hale")).toBeTruthy();
  });

  it("[AC-080] shows the history span, earliest date and intake state", async () => {
    get.mockResolvedValue({
      data: {
        ...body,
        items: [
          { ...body.items[0], earliest_reachable_date: "2021-03-04", intake_complete: false },
        ],
      },
    });
    renderScreen();
    await screen.findByText("Marcus Hale");
    expect(screen.getByText("5 years")).toBeTruthy();
    expect(screen.getByText("since 4 Mar 2021")).toBeTruthy();
    expect(screen.getByText("Intake incomplete")).toBeTruthy();
  });

  it("[AC-081] shows the too-short reason and span without the word Low on the row", async () => {
    get.mockResolvedValue({
      data: {
        ...body,
        items: [
          {
            ...row("p2", "Luis Moreno", "Insufficient history", "2026-12-01"),
            reason: "History is too short to score",
            history_span: "10 months",
          },
        ],
        matching_count: 1,
      },
    });
    renderScreen();
    await screen.findByText("Luis Moreno");
    expect(screen.getByText("History is too short to score")).toBeTruthy();
    expect(screen.getByText("10 months")).toBeTruthy();
    const li = screen.getByText("Luis Moreno").closest("li");
    expect(/\bLow\b/.test(li?.textContent ?? "")).toBe(false);
  });

  it("[AC-082] opens the case summary of the selected row's patient", async () => {
    render(
      <MemoryRouter initialEntries={["/worklist"]}>
        <Routes>
          <Route path="/worklist" element={<Worklist />} />
          <Route path="/case-summary/:patientId" element={<p>case opened</p>} />
        </Routes>
      </MemoryRouter>,
    );
    await screen.findByText("Luis Moreno");
    await userEvent.click(screen.getByRole("button", { name: "Open case for Luis Moreno" }));
    expect(await screen.findByText("case opened")).toBeTruthy();
  });

  it("[AC-075] shows an error when the worklist cannot load", async () => {
    get.mockResolvedValue({ error: {} });
    renderScreen();
    expect(await screen.findByRole("alert")).toBeTruthy();
  });
});
