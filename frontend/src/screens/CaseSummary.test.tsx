import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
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

describe("CaseSummary detected signals", () => {
  it("[AC-023] [AC-025] [AC-026] [AC-027] [AC-028] shows each signal with date, details, tag and source link", async () => {
    vi.spyOn(api, "GET").mockResolvedValue({ data: timeline } as never);
    vi.spyOn(api, "POST").mockResolvedValue({
      data: {
        detectedSignals: [
          {
            key: "crp",
            name: "zzCRP signal",
            category: "Laboratory",
            tag: "Record",
            date: "2022-01-02",
            value: "14",
            units: "mg/L",
            referenceRange: "0-5",
            resultDate: "2022-01-02",
            items: [
              { sourceType: "record", sourceRefId: "r9", date: "2022-01-02", description: "CRP" },
            ],
            sourceLinks: [{ tag: "Record", sourceType: "record", sourceRefId: "r9" }],
          },
          {
            key: "morning",
            name: "Morning stiffness",
            category: "Intake",
            tag: "You told us",
            items: [],
            sourceLinks: [{ tag: "You told us", sourceType: "intake", sourceRefId: "i9" }],
            question: "How long?",
            answer: "60 minutes",
          },
        ],
      },
    } as never);
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
    expect(await screen.findByText("zzCRP signal")).toBeTruthy();
    expect(screen.getByText(/Value 14 mg\/L \(reference 0-5\)/)).toBeTruthy();
    expect(screen.getByText("How long?: 60 minutes")).toBeTruthy();
    const hrefs = screen.getAllByRole("link").map((a) => a.getAttribute("href"));
    expect(hrefs).toContain("/api/sources/record/r9");
    expect(hrefs).toContain("/api/sources/intake/i9");
  });
});

describe("CaseSummary render timing", () => {
  it("[AC-017] marks when the summary is fully rendered", async () => {
    vi.spyOn(api, "GET").mockResolvedValue({ data: timeline } as never);
    vi.spyOn(api, "POST").mockResolvedValue({ data: { detectedSignals: [] } } as never);
    performance.clearMarks("case-summary-rendered");
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
    expect(performance.getEntriesByName("case-summary-rendered").length).toBe(0);
    await screen.findByRole("main", {}, { timeout: 3000 });
    expect(performance.getEntriesByName("case-summary-rendered").length).toBeGreaterThan(0);
  });
});

describe("CaseSummary as-of date", () => {
  it("[AC-044] [AC-047] sends the as-of date and states the one the result returns", async () => {
    vi.spyOn(api, "GET").mockResolvedValue({ data: timeline } as never);
    const post = vi.spyOn(api, "POST").mockResolvedValue({
      data: { detectedSignals: [], asOfDate: "2022-02-03" },
    } as never);
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
    expect((await screen.findAllByText(/Scored as of 3 Feb 2022/)).length).toBeGreaterThan(0);
    const body = (post.mock.calls[0][1] as { body: { asOfDate: string } }).body;
    expect(body.asOfDate).toMatch(/^\d{4}-\d{2}-\d{2}$/);
  });
});

describe("CaseSummary referral criteria", () => {
  it("[AC-029] [AC-030] [AC-031] shows ASAS statuses, SPARTAN points and unknown", async () => {
    vi.spyOn(api, "GET").mockResolvedValue({ data: timeline } as never);
    vi.spyOn(api, "POST").mockResolvedValue({
      data: {
        detectedSignals: [],
        criteriaResults: {
          asasEntry: {
            key: "entry",
            name: "zzEntry criterion",
            status: "met",
            dates: ["2022-01-02"],
            items: [{ sourceType: "record", sourceRefId: "r1", description: "zzBack pain" }],
          },
          asasFlags: [
            { key: "hla", name: "zzHLA flag", status: "unknown", reason: "x" },
            { key: "crp", name: "zzCRP flag", status: "not_met" },
          ],
          spartan: {
            items: [{ key: "a", name: "zzItem", points: 2, configuredPoints: 2, status: "met" }],
            total: 2,
            threshold: 5,
            thresholdReached: false,
            statement: "zzThreshold not reached",
          },
        },
      },
    } as never);
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
    expect(await screen.findByText("zzEntry criterion")).toBeTruthy();
    expect(screen.getByText(/Dates: 2022-01-02/)).toBeTruthy();
    expect(screen.getByText(/zzBack pain/)).toBeTruthy();
    expect(screen.getByText("unknown — data not available")).toBeTruthy();
    expect(document.querySelector('[data-criterion="crp"]')?.textContent).toContain("Not met");
    expect(screen.getByText("zzItem: 2 points")).toBeTruthy();
    expect(screen.getByText("Total: 2 points")).toBeTruthy();
    expect(screen.getByText("zzThreshold not reached")).toBeTruthy();
  });
});

describe("CaseSummary unknown criteria", () => {
  it("[AC-093] [AC-094] [AC-095] names what resolves unknown items and states the threshold", async () => {
    vi.spyOn(api, "GET").mockResolvedValue({ data: timeline } as never);
    vi.spyOn(api, "POST").mockResolvedValue({
      data: {
        detectedSignals: [],
        criteriaResults: {
          asasEntry: { key: "entry", name: "zzEntry", status: "met" },
          asasFlags: [
            {
              key: "hla",
              name: "zzHLA",
              status: "unknown",
              resolution: "HLA-B27 never ordered",
            },
          ],
          spartan: {
            items: [
              {
                key: "m",
                name: "zzMorning",
                points: 0,
                configuredPoints: 1,
                status: "unknown",
                resolution: "morning stiffness duration not asked",
              },
            ],
            total: 0,
            threshold: 4,
            statement: "zzStatement",
          },
        },
      },
    } as never);
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
    expect(await screen.findByText("To resolve: HLA-B27 never ordered")).toBeTruthy();
    expect(screen.getByText("To resolve: morning stiffness duration not asked")).toBeTruthy();
    expect(screen.getByText("Configured referral threshold: 4 points.")).toBeTruthy();
  });
});

describe("CaseSummary counter-evidence", () => {
  it("[AC-050] [AC-051] [AC-052] shows fired rule, evidence, adjustment and alternative", async () => {
    vi.spyOn(api, "GET").mockResolvedValue({ data: timeline } as never);
    vi.spyOn(api, "POST").mockResolvedValue({
      data: {
        detectedSignals: [],
        tierBeforeCounterEvidence: "High",
        counterEvidence: [
          {
            id: "ce1",
            name: "zzNormal labs",
            tierAdjustment: "zzCapped at Moderate",
            evidence: [{ description: "zzCRP 2 mg/L", date: "2022-01-02" }],
          },
        ],
        lookAlikes: [
          {
            id: "la1",
            name: "zzOCI",
            alternative: "pattern consistent with osteitis condensans ilii",
          },
        ],
        namedAlternatives: ["zzConsider osteitis condensans ilii"],
      },
    } as never);
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
    expect(await screen.findByText("zzNormal labs")).toBeTruthy();
    expect(screen.getByText(/zzCapped at Moderate/)).toBeTruthy();
    expect(screen.getByText(/zzCRP 2 mg\/L/)).toBeTruthy();
    expect(screen.getByText(/Tier before counter-evidence: High/)).toBeTruthy();
    expect(screen.getByText(/pattern consistent with osteitis condensans ilii/)).toBeTruthy();
    expect(screen.getByText("zzConsider osteitis condensans ilii")).toBeTruthy();
  });
});

describe("CaseSummary evidence links", () => {
  it("[AC-048] links each evidence item to its source with its date", async () => {
    vi.spyOn(api, "GET").mockResolvedValue({ data: timeline } as never);
    vi.spyOn(api, "POST").mockResolvedValue({
      data: {
        detectedSignals: [
          {
            key: "crp",
            name: "zzCRP signal",
            category: "Laboratory",
            tag: "Record",
            items: [
              {
                sourceType: "claim",
                sourceRefId: "c7",
                date: "2022-02-03",
                description: "zzClaim line",
              },
            ],
            sourceLinks: [],
          },
        ],
      },
    } as never);
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
    const link = await screen.findByText("zzClaim line");
    expect(link.closest("a")?.getAttribute("href")).toBe("/api/sources/claim/c7");
    expect(link.closest("div")?.textContent).toContain("2022-02-03");
  });
});

describe("CaseSummary imaging findings", () => {
  it("[AC-032] [AC-033] [AC-034] lists findings, and opens the report with the sentence highlighted", async () => {
    vi.spyOn(api, "GET").mockImplementation(((path: string) =>
      Promise.resolve(
        path.startsWith("/api/sources")
          ? { data: { text: "Intro line. Bone marrow edema is seen.", quote_offsets: [] } }
          : { data: null },
      )) as never);
    vi.spyOn(api, "POST").mockResolvedValue({ data: { detectedSignals: [] } } as never);
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
    fireEvent.change(await screen.findByLabelText("Case"), { target: { value: "synth-hero-03" } });
    const btns = await screen.findAllByRole(
      "button",
      { name: /Open the full report with the sentence/ },
      { timeout: 3000 },
    );
    fireEvent.click(btns[0]);
    expect(await screen.findByText("Report text")).toBeTruthy();
    expect(document.querySelector("mark.dx-mark")).toBeTruthy();
  });
});

describe("CaseSummary drill-down panel", () => {
  const openItem = async () => {
    vi.spyOn(api, "GET").mockImplementation(((path: string) =>
      Promise.resolve(
        path.startsWith("/api/sources")
          ? {
              data: {
                source_type: "record",
                source_ref_id: "r9",
                date: "2022-01-02",
                source_tag: "zzTagRecord",
                raw_values: { code: "zzCode" },
                text: "Intro. Edema seen.",
                quote_offsets: [{ start: 7, end: 18 }],
              },
            }
          : { data: null },
      )) as never);
    vi.spyOn(api, "POST").mockResolvedValue({
      data: {
        detectedSignals: [
          {
            key: "crp",
            name: "zzCRP signal",
            category: "Laboratory",
            tag: "Record",
            items: [
              {
                sourceType: "record",
                sourceRefId: "r9",
                date: "2022-01-02",
                description: "zzItem",
              },
            ],
            sourceLinks: [],
          },
        ],
      },
    } as never);
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
    fireEvent.click(await screen.findByText("zzItem"));
  };

  it("[AC-103] [AC-104] opens date, tag, raw values and highlighted quote in one click", async () => {
    await openItem();
    expect(await screen.findByText("zzTagRecord")).toBeTruthy();
    expect(screen.getAllByText("2022-01-02").length).toBeGreaterThan(0);
    expect(screen.getByText("zzCode")).toBeTruthy();
    expect(document.querySelector("mark.dx-mark")?.textContent).toBe("Edema seen.");
  });

  it("[AC-105] closes the panel and keeps the scroll position", async () => {
    const scroll = vi.spyOn(window, "scrollTo").mockImplementation(() => {});
    await openItem();
    fireEvent.click(await screen.findByRole("button", { name: "Close" }));
    expect(screen.queryByText("zzTagRecord")).toBeNull();
    expect(scroll).toHaveBeenCalledWith(0, window.scrollY);
  });
});

describe("CaseSummary entry by address", () => {
  it("[AC-082] [AC-083] opens the patient named in the address", async () => {
    vi.spyOn(api, "GET").mockResolvedValue({ data: null } as never);
    vi.spyOn(api, "POST").mockResolvedValue({ data: { detectedSignals: [] } } as never);
    render(
      <MemoryRouter initialEntries={["/case-summary/synth-hero-05"]}>
        <Routes>
          <Route path="/case-summary/:patientId" element={<CaseSummary />} />
        </Routes>
      </MemoryRouter>,
    );
    const select = (await screen.findByLabelText("Case")) as HTMLSelectElement;
    expect(select.value).toBe("synth-hero-05");
  });
});

describe("CaseSummary top card", () => {
  it("[AC-085] [AC-086] [AC-087] [AC-088] shows tier, evidence and consideration wording with no order controls", async () => {
    vi.spyOn(api, "GET").mockResolvedValue({ data: null } as never);
    vi.spyOn(api, "POST").mockResolvedValue({ data: { detectedSignals: [] } } as never);
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
    expect(await screen.findByText(/Scored as of/, {}, { timeout: 3000 })).toBeTruthy();
    expect(screen.getAllByText("High").length).toBeGreaterThan(0);
    expect(screen.getByText("Top evidence for")).toBeTruthy();
    expect(screen.getByText(/This is a consideration, not a diagnosis/)).toBeTruthy();
    const names = screen.getAllByRole("button").map((b) => b.textContent || "");
    expect(names.some((n) => /^(order|prescribe|schedule|bill)/i.test(n.trim()))).toBe(false);
  });
});

describe("CaseSummary tiers", () => {
  const open = async (id: string) => {
    vi.spyOn(api, "GET").mockResolvedValue({ data: null } as never);
    vi.spyOn(api, "POST").mockResolvedValue({ data: { detectedSignals: [] } } as never);
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
    fireEvent.change(await screen.findByLabelText("Case"), { target: { value: id } });
  };

  it("[AC-040] [AC-041] shows Insufficient history with a what-we-need list and no Low", async () => {
    await open("synth-hero-05");
    expect((await screen.findAllByText("What we need")).length).toBeGreaterThan(0);
    expect(screen.getAllByText("Insufficient history").length).toBeGreaterThan(0);
    expect(screen.getByText(/A CRP or HLA-B27 result/)).toBeTruthy();
    expect(screen.queryByText("Low")).toBeNull();
    expect(screen.queryByText(/not a negative finding/)).toBeNull();
  });
});

describe("CaseSummary timeline", () => {
  beforeEach(() => {
    vi.spyOn(api, "GET").mockResolvedValue({ data: timeline } as never);
  });

  it("[AC-019] [AC-021] shows the active pack name and version", async () => {
    vi.spyOn(api, "GET").mockImplementation(((path: string) =>
      Promise.resolve(
        path === "/api/condition-pack/active"
          ? { data: { name: "axSpA test pack", version: "9.9.9", checksum: "c" } }
          : { data: timeline },
      )) as never);
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
    expect(await screen.findByText("axSpA test pack v9.9.9")).toBeTruthy();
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

  it("[AC-009] [AC-010] [AC-011] [AC-012] links each tag to its source detail", async () => {
    vi.spyOn(api, "GET").mockResolvedValue({
      data: {
        ...timeline,
        items: [
          {
            ...timeline.items[0],
            source_links: [
              { tag: "Record", source_type: "record", source_ref_id: "r1" },
              { tag: "Insurance claim", source_type: "claim", source_ref_id: "c1" },
            ],
          },
          {
            ...timeline.items[1],
            source_links: [{ tag: "You told us", source_type: "intake", source_ref_id: "i1" }],
          },
        ],
      },
    } as never);
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
    await screen.findByText("Intake answer zzintake");
    const hrefs = screen.getAllByRole("link").map((a) => a.getAttribute("href"));
    expect(hrefs).toContain("/api/sources/record/r1");
    expect(hrefs).toContain("/api/sources/claim/c1");
    expect(hrefs).toContain("/api/sources/intake/i1");
  });

  it("[AC-013] [AC-014] [AC-015] [AC-016] shows band, gap, annotation and header", async () => {
    vi.spyOn(api, "GET").mockResolvedValue({
      data: {
        ...timeline,
        header: {
          earliest_reachable_date: "2020-01-01",
          span: "6 years",
          sources_present: ["record"],
          sources_absent: ["claim", "intake"],
        },
        items: [{ ...timeline.items[1], annotation: "Not in records or claims" }],
        gaps: [
          {
            kind: "unreachable_history",
            start_date: "2019-01-01",
            end_date: "2020-01-01",
            months: 12,
          },
          { kind: "gap", start_date: "2020-02-01", end_date: "2021-04-01", months: 14 },
        ],
      },
    } as never);
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
    await screen.findByText("Intake answer zzintake");
    expect(screen.getByText(/History not reachable before/)).toBeTruthy();
    expect(screen.getByText(/No reachable items for/)).toBeTruthy();
    expect(screen.getByText("Not in records or claims")).toBeTruthy();
    expect(screen.getByText(/Records present/)).toBeTruthy();
    expect(screen.getByText(/Claims absent/)).toBeTruthy();
    expect(screen.getByText(/Intake absent/)).toBeTruthy();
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

describe("CaseSummary named alternatives from the API", () => {
  it("[AC-096] [AC-097] [AC-098] shows the alternative as a pattern, with support and next step", async () => {
    vi.spyOn(api, "GET").mockImplementation(((path: string) =>
      Promise.resolve({
        data:
          path === "/api/patients/{patient_id}/case-summary"
            ? {
                label: "Synthetic data",
                patient_id: "synth-hero-03",
                alternatives: [
                  {
                    id: "oci",
                    name: "pattern consistent with osteitis condensans ilii",
                    statement: "zzA pattern to consider, not a diagnosis",
                    supporting_items: [
                      {
                        description: "zzSclerosis on MRI",
                        date: "2022-01-02",
                        source_type: "finding",
                        source_ref_id: "f1",
                      },
                    ],
                    suggested_next_step: "zzRheumatology review of imaging, no treatment change",
                  },
                ],
              }
            : null,
      })) as never);
    vi.spyOn(api, "POST").mockResolvedValue({ data: { detectedSignals: [] } } as never);
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
    expect(
      await screen.findByText("pattern consistent with osteitis condensans ilii"),
    ).toBeTruthy();
    expect(screen.getByText("zzA pattern to consider, not a diagnosis")).toBeTruthy();
    expect(screen.getByText("zzSclerosis on MRI").closest("a")?.getAttribute("href")).toBe(
      "/api/sources/finding/f1",
    );
    expect(screen.getByText(/zzRheumatology review of imaging/)).toBeTruthy();
  });
});

describe("CaseSummary workup from the API", () => {
  const open = (data: object) => {
    vi.spyOn(api, "GET").mockImplementation(((path: string) =>
      Promise.resolve({
        data: path === "/api/patients/{patient_id}/case-summary" ? data : null,
      })) as never);
    vi.spyOn(api, "POST").mockResolvedValue({ data: { detectedSignals: [] } } as never);
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
  };

  it("[AC-099] [AC-100] [AC-101] shows reasons, done items with date and result, no order controls", async () => {
    open({
      label: "Synthetic data",
      patient_id: "synth-hero-01",
      workup_items: [
        { name: "zzHLA-B27", status: "suggested", reason: "zzNever tested" },
        {
          name: "zzCRP",
          status: "done",
          reason: "zzr",
          done_date: "2022-01-02",
          done_result: "zz14 mg/L",
        },
      ],
    });
    expect(await screen.findByText("zzNever tested")).toBeTruthy();
    expect(screen.getByText(/2022-01-02 · zz14 mg\/L/)).toBeTruthy();
    expect(screen.getAllByText("Already done").length).toBeGreaterThan(0);
    const names = screen.getAllByRole("button").map((b) => b.textContent || "");
    expect(names.some((n) => /^(order|prescribe|schedule|bill)/i.test(n.trim()))).toBe(false);
  });

  it("[AC-154] [AC-155] shows synthetic label and the energy-sector assumption flag", async () => {
    open({ label: "Synthetic data", patient_id: "synth-hero-01" });
    await screen.findByLabelText("Case");
    expect(screen.getAllByText(/Synthetic demonstration data/).length).toBeGreaterThan(0);
    expect(screen.getByText(/No energy-sector rule/)).toBeTruthy();
    expect(screen.getByText(/awaiting the human to confirm or correct/)).toBeTruthy();
  });

  it("[AC-102] shows the what-we-need list for Insufficient history", async () => {
    open({ label: "Synthetic data", patient_id: "synth-hero-05", what_we_need: ["zzNeed a CRP"] });
    fireEvent.change(await screen.findByLabelText("Case"), { target: { value: "synth-hero-05" } });
    expect(await screen.findByText("zzNeed a CRP")).toBeTruthy();
  });
});

describe("CaseSummary evidence against from the API", () => {
  const summary = (extra: object) => ({
    label: "Synthetic data",
    patient_id: "synth-hero-01",
    evidence_against_statement: "zzNo counter-evidence was found",
    evidence_against_items: [],
    conflicting_label_items: [],
    plain_statements: [],
    ...extra,
  });
  const open = (data: object) => {
    vi.spyOn(api, "GET").mockImplementation(((path: string) =>
      Promise.resolve({
        data: path === "/api/patients/{patient_id}/case-summary" ? data : null,
      })) as never);
    vi.spyOn(api, "POST").mockResolvedValue({ data: { detectedSignals: [] } } as never);
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
  };

  it("[AC-089] states explicitly that no counter-evidence was found", async () => {
    open(summary({}));
    expect(await screen.findByText("zzNo counter-evidence was found")).toBeTruthy();
    expect(screen.getByText("Evidence against")).toBeTruthy();
  });

  it("[AC-090] lists conflicting labels with dates and the plain statements", async () => {
    open(
      summary({
        conflicting_label_items: [
          {
            label: "zzFibromyalgia",
            date: "2021-04-05",
            source_type: "record",
            source_ref_id: "r1",
          },
        ],
        plain_statements: ["zzA negative HLA-B27 does not rule out axSpA"],
      }),
    );
    expect(await screen.findByText("zzFibromyalgia")).toBeTruthy();
    expect(screen.getByText("2021-04-05")).toBeTruthy();
    expect(screen.getByText("zzA negative HLA-B27 does not rule out axSpA")).toBeTruthy();
  });

  it("[AC-091] [AC-092] lists each evidence-against item linked to its source", async () => {
    open(
      summary({
        evidence_against_items: [
          {
            key: "k",
            name: "zzNormal CRP",
            date: "2022-01-02",
            source_type: "claim",
            source_ref_id: "c5",
          },
          { key: "k2", name: "zzNo erosions", source_type: "finding", source_ref_id: "f2" },
        ],
      }),
    );
    const a = await screen.findByText("zzNormal CRP");
    expect(a.closest("a")?.getAttribute("href")).toBe("/api/sources/claim/c5");
    expect(screen.getByText("zzNo erosions").closest("a")?.getAttribute("href")).toBe(
      "/api/sources/finding/f2",
    );
  });
});

describe("CaseSummary decision form", () => {
  const openForm = () => {
    vi.spyOn(api, "GET").mockResolvedValue({ data: null } as never);
    const post = vi.spyOn(api, "POST").mockImplementation(((path: string) =>
      Promise.resolve(
        path.endsWith("/decisions")
          ? {
              data: {
                id: "d1",
                decision: "disagree",
                authorEmail: "zzdoc@example.test",
                recordedAt: "2026-12-01T10:00:00Z",
                tierShown: "High",
                packVersion: "1.0.0",
              },
            }
          : { data: { detectedSignals: [] } },
      )) as never);
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
    return post;
  };

  it("[AC-108] blocks save without a reason and marks the reason as required", async () => {
    const post = openForm();
    fireEvent.click(await screen.findByLabelText("Disagree"));
    fireEvent.click(screen.getByRole("button", { name: "Save decision" }));
    expect(await screen.findByText(/A reason is required/)).toBeTruthy();
    expect(screen.getByLabelText(/Reason/).getAttribute("aria-required")).toBe("true");
    expect(post.mock.calls.some((c) => String(c[0]).endsWith("/decisions"))).toBe(false);
  });

  it("[AC-107] [AC-109] saves a decision with its reason and adds it to the history", async () => {
    const post = openForm();
    fireEvent.click(await screen.findByLabelText("Need more info"));
    fireEvent.change(screen.getByLabelText(/Reason/), { target: { value: "zzNeed an MRI" } });
    fireEvent.click(screen.getByRole("button", { name: "Save decision" }));
    expect(await screen.findByText(/Decision saved: Need more info/)).toBeTruthy();
    const call = post.mock.calls.find((c) => String(c[0]).endsWith("/decisions"));
    expect((call?.[1] as { body: unknown }).body).toEqual({
      decision: "need_more_info",
      reason: "zzNeed an MRI",
    });
    expect(screen.getByText("zzNeed an MRI")).toBeTruthy();
  });
});

describe("CaseSummary referral packet export", () => {
  const open = (packet: unknown) => {
    vi.spyOn(api, "GET").mockResolvedValue({ data: null } as never);
    const post = vi
      .spyOn(api, "POST")
      .mockImplementation(((path: string) =>
        Promise.resolve(
          path.endsWith("/referral-packet") ? packet : { data: { detectedSignals: [] } },
        )) as never);
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
    return post;
  };

  it("[AC-117] [AC-118] [AC-119] exports the packet and opens the returned link", async () => {
    const win = vi.spyOn(window, "open").mockImplementation(() => null);
    const post = open({
      data: {
        packetId: "p1",
        url: "https://example.test/packet.pdf",
        expiresAt: "2026-12-05T10:00:00Z",
        packVersion: "1.0.0",
        generatedAt: "2026-12-05",
        label: "Synthetic data",
      },
    });
    fireEvent.click(await screen.findByRole("button", { name: "Export referral packet" }));
    expect(await screen.findByText(/condition pack v1.0.0/)).toBeTruthy();
    expect(win).toHaveBeenCalledWith("https://example.test/packet.pdf", "_blank", "noopener");
    expect(post.mock.calls.some((c) => String(c[0]).endsWith("/referral-packet"))).toBe(true);
  });

  it("[AC-117] shows an error when the packet cannot be created", async () => {
    const win = vi.spyOn(window, "open").mockImplementation(() => null);
    open({ error: { detail: "x" } });
    fireEvent.click(await screen.findByRole("button", { name: "Export referral packet" }));
    expect(await screen.findByText(/could not be created/)).toBeTruthy();
    expect(win).not.toHaveBeenCalled();
  });
});

describe("CaseSummary outcome form", () => {
  const outcome = (over: Record<string, unknown>) => ({
    id: "o1",
    patient_id: "synth-hero-01",
    outcome: "negative",
    hla_b27_result: "negative",
    crp_result: "negative",
    si_joint_mri_result: "negative",
    tier: "Low",
    previous_tier: "High",
    reason: "workup negative",
    applied_rule: "OUTCOME-ALL-NEGATIVE",
    patient_update_text: "x",
    recorded_by: "u",
    recorded_at: "2026-12-01T10:00:00Z",
    ...over,
  });
  const run = async (data: Record<string, unknown>, value: string) => {
    vi.spyOn(api, "GET").mockResolvedValue({ data: null } as never);
    const post = vi
      .spyOn(api, "POST")
      .mockImplementation(((path: string) =>
        Promise.resolve(
          path.endsWith("/outcomes") ? { data } : { data: { detectedSignals: [] } },
        )) as never);
    render(
      <MemoryRouter>
        <CaseSummary />
      </MemoryRouter>,
    );
    for (const l of ["HLA-B27", "CRP", "MRI of the SI joints"]) {
      fireEvent.change(await screen.findByLabelText(l), { target: { value } });
    }
    fireEvent.click(screen.getByRole("button", { name: "Record outcome" }));
    return post;
  };

  it("[AC-111] records a negative outcome and shows the lowered tier, reason and previous tier", async () => {
    const post = await run(outcome({}), "Negative");
    expect(await screen.findByText(/Tier lowered from High to Low/)).toBeTruthy();
    const call = post.mock.calls.find((c) => String(c[0]).endsWith("/outcomes"));
    expect((call?.[1] as { body: unknown }).body).toEqual({
      hla_b27_result: "negative",
      crp_result: "negative",
      si_joint_mri_result: "negative",
    });
    expect(screen.getAllByText(/Reason: workup negative/).length).toBeGreaterThan(0);
  });

  it("[AC-113] stores an equivocal outcome and names no rule when the pack has none", async () => {
    await run(
      outcome({
        outcome: "equivocal",
        tier: "High",
        applied_rule: null,
        reason: "workup equivocal",
      }),
      "Equivocal",
    );
    expect(await screen.findAllByText(/The pack defines no adjustment rule/)).toBeTruthy();
    expect(screen.getAllByText("Equivocal").length).toBeGreaterThan(0);
  });
});
