import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";

import OdysseyReplay from "./OdysseyReplay";

describe("OdysseyReplay", () => {
  it("[AC-045] [AC-046] shows each tier's earliest date, evidence and the lead time", async () => {
    vi.spyOn(api, "GET").mockResolvedValue({
      data: {
        label: "Synthetic data",
        patientId: "p",
        steps: [],
        earliestTiers: [
          {
            tier: "Moderate",
            reached: true,
            date: "2021-02-03",
            evidence: [{ key: "crp", name: "zzCRP evidence" }],
            statement: "zzModerate statement",
          },
          { tier: "High", reached: false, evidence: [], statement: "zzHigh never reached" },
        ],
        leadTimeDays: 400,
        leadTimeStatement: "zzLead time 400 days",
        unconnectedFacts: [],
      },
    } as never);
    render(
      <MemoryRouter>
        <OdysseyReplay />
      </MemoryRouter>,
    );
    expect(await screen.findByText("zzCRP evidence")).toBeTruthy();
    expect(screen.getByText("Moderate: 2021-02-03")).toBeTruthy();
    expect(screen.getByText("zzHigh never reached")).toBeTruthy();
    expect(screen.getByText("zzLead time 400 days")).toBeTruthy();
  });
});
