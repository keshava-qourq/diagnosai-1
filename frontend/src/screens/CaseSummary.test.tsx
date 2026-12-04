import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";

import CaseSummary from "./CaseSummary";

const timeline = {
  label: "Synthetic data",
  patient_id: "synth-hero-01",
  header: { earliest_reachable_date: "2020-01-01", span: "6 years", sources_present: [] },
  items: [
    {
      id: "a",
      date: "2021-03-04",
      description: "Merged lumbar MRI zzmerged",
      category: "Imaging",
      sources: ["record", "claim"],
    },
    {
      id: "b",
      date: "2022-05-06",
      description: "Intake answer zzintake",
      category: "Back pain",
      sources: ["intake"],
    },
  ],
  gaps: [],
  hidden_count: 3,
};

describe("CaseSummary timeline", () => {
  beforeEach(() => {
    vi.spyOn(api, "GET").mockResolvedValue({ data: timeline } as never);
  });

  it("[AC-006] shows each item with its date, description and source", async () => {
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
    expect(await screen.findByText("Intake answer zzintake")).toBeTruthy();
    expect(screen.getAllByText("You told us").length).toBeGreaterThan(0);
  });

  it("[AC-007] shows both sources on a merged item", async () => {
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
    const item = (await screen.findByText("Merged lumbar MRI zzmerged")).closest("li");
    expect(item?.textContent).toContain("Record");
    expect(item?.textContent).toContain("Insurance claim");
  });

  it("[AC-008] shows the count of hidden items", async () => {
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
    await screen.findByText("Intake answer zzintake");
    expect(screen.getByRole("status").textContent).toContain("3 hidden by");
  });
});
