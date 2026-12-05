import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

const post = vi.fn();
const get = vi.fn();
vi.mock("@/api/client", () => ({
  api: { POST: (...a: unknown[]) => post(...a), GET: (...a: unknown[]) => get(...a) },
}));

import DemoConsole from "./DemoConsole";

const report = (over = {}) => ({
  ingestRunId: "run-a1",
  patientId: "synth-hero-04",
  countsByType: { Patient: 1, Encounter: 31, Condition: 9 },
  skipped: [],
  replaced: false,
  elapsedMs: 1720,
  ...over,
});

const renderConsole = () =>
  render(
    <MemoryRouter>
      <DemoConsole />
    </MemoryRouter>,
  );

beforeEach(() => {
  post.mockReset();
  get.mockReset();
  get.mockResolvedValue({ data: [] });
});

describe("DemoConsole link-reached screen", () => {
  it("[AC-143] labels the screen as synthetic demonstration data", () => {
    renderConsole();
    expect(screen.getAllByText("Synthetic demonstration data").length).toBeGreaterThan(0);
  });

  it("[AC-142] states a revoked or expired link is no longer valid", () => {
    window.history.pushState({}, "", "/?link=revoked");
    renderConsole();
    expect(screen.getByText("This link is no longer valid.")).toBeInTheDocument();
    expect(screen.getByText("No patient data is shown.")).toBeInTheDocument();
    window.history.pushState({}, "", "/");
  });
});

describe("DemoConsole loading guide pointer", () => {
  it("[AC-144] points to the loading guide and states the load status", () => {
    renderConsole();
    expect(
      screen.getByText(/Loading guide: docs\/sdlc\/development\/developer-guide\.md/),
    ).toBeInTheDocument();
    expect(screen.getByText(/hero personas/, { selector: "p[data-guide]" })).toBeInTheDocument();
  });
});

describe("DemoConsole fluency pass", () => {
  it("[AC-150] is off by default, shows template text and no error", () => {
    renderConsole();
    expect(
      screen.getByText("Fluency pass is off. Template-generated text is used."),
    ).toBeInTheDocument();
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });

  it("[AC-151] [AC-152] switches on and states the template fallback", async () => {
    renderConsole();
    await userEvent.click(screen.getByRole("button", { name: "Switch fluency pass on" }));
    expect(
      screen.getByText(
        "Fluency pass is on. If the external call fails, the template text is used.",
      ),
    ).toBeInTheDocument();
  });
});

describe("DemoConsole condition pack", () => {
  it("[AC-019] [AC-021] reloads the pack and shows its name and version", async () => {
    get.mockImplementation((path: string) =>
      Promise.resolve(
        path === "/api/condition-pack/active"
          ? { data: { name: "axSpA", version: "1.0.0", checksum: "x" } }
          : { data: [] },
      ),
    );
    post.mockResolvedValue({
      data: { name: "axSpA", version: "1.1.0", checksum: "y", changed: true },
    });
    renderConsole();
    expect(await screen.findByText("Active pack: axSpA v1.0.0")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Reload condition pack" }));
    expect(await screen.findByText("Active pack: axSpA v1.1.0")).toBeInTheDocument();
    expect(post).toHaveBeenCalledWith("/api/condition-pack/reload");
  });

  it("[AC-020] shows the rejection message naming the field and line", async () => {
    post.mockResolvedValue({
      error: { detail: "Line 12: field tiers.high is out of range" },
      response: { status: 422 },
    });
    renderConsole();
    await userEvent.click(screen.getByRole("button", { name: "Reload condition pack" }));
    expect(
      await screen.findByText("Line 12: field tiers.high is out of range"),
    ).toBeInTheDocument();
  });
});

describe("DemoConsole claims load", () => {
  it("[AC-004] stores claim lines and says they are linked to the patient", async () => {
    post.mockResolvedValue({
      data: {
        ingestRunId: "run-c1",
        patientIds: ["synth-hero-02"],
        linesStored: 14,
        errors: [],
        elapsedMs: 300,
      },
    });
    renderConsole();
    await userEvent.click(screen.getByRole("button", { name: /Load claims/ }));
    expect((await screen.findAllByText(/linked to synth-hero-02/)).length).toBeGreaterThan(0);
    expect(post).toHaveBeenCalledWith("/api/ingest/claims", {
      body: { s3Key: "synth-hero-02.claims.jsonl" },
    });
  });

  it("[AC-005] reports an unmatched patient identifier as an error", async () => {
    post.mockResolvedValue({
      data: {
        ingestRunId: "run-c2",
        patientIds: [],
        linesStored: 0,
        errors: [
          { patientIdentifier: "synth-hero-99", lineCount: 5, reason: "Unmatched identifier" },
        ],
        elapsedMs: 100,
      },
    });
    renderConsole();
    await userEvent.click(screen.getByRole("button", { name: /Load claims/ }));
    expect(
      (await screen.findAllByText(/synth-hero-99 matches no loaded FHIR Patient/)).length,
    ).toBeGreaterThan(0);
  });

  it("[AC-005] shows an error when the claims load fails", async () => {
    post.mockResolvedValue({ error: {}, response: { status: 422 } });
    renderConsole();
    await userEvent.click(screen.getByRole("button", { name: /Load claims/ }));
    expect(await screen.findByTestId("load-error")).toHaveTextContent(
      "The claims file is not a parseable synthetic claims file.",
    );
  });
});

describe("DemoConsole model scores import", () => {
  it("[AC-036] stores scores with model name and version and lists unscored patients", async () => {
    post.mockResolvedValue({
      data: {
        ingestRunId: "run-s1",
        modelName: "axspa-gbt",
        modelVersion: "0.3.1",
        scoresStored: 10,
        patientIds: ["synth-hero-01"],
        patientsWithoutScore: ["synth-hero-05"],
        unmatchedIdentifiers: [],
        elapsedMs: 200,
      },
    });
    renderConsole();
    await userEvent.click(screen.getByRole("button", { name: /Load scores/ }));
    expect((await screen.findAllByText(/against axspa-gbt 0.3.1/)).length).toBeGreaterThan(0);
    expect(screen.getAllByText("synth-hero-05").length).toBeGreaterThan(0);
    expect(post).toHaveBeenCalledWith("/api/ingest/model-scores", {
      body: { s3Key: "boosted-tree-scores.v0.3.csv" },
    });
  });

  it("[AC-036] shows an error when the scores import fails", async () => {
    post.mockResolvedValue({ error: {}, response: { status: 422 } });
    renderConsole();
    await userEvent.click(screen.getByRole("button", { name: /Load scores/ }));
    expect(await screen.findByTestId("load-error")).toHaveTextContent(
      "The model scores file is not a parseable scores file.",
    );
  });
});

describe("DemoConsole dataset load", () => {
  it("[AC-001] shows the stored count per resource type", async () => {
    post.mockResolvedValue({ data: [report()] });
    renderConsole();
    await userEvent.click(screen.getByRole("button", { name: /Load bundle/ }));
    const table = await screen.findByRole("table", { name: "Counts stored by this load" });
    expect(within(table).getByText("Encounter")).toBeInTheDocument();
    expect(within(table).getByText("31")).toBeInTheDocument();
    expect(post).toHaveBeenCalledWith("/api/ingest/bundles", {
      body: { s3Keys: ["synth-hero-04.bundle.json"] },
    });
  });

  it("[AC-002] lists each skipped resource with identifier and reason", async () => {
    post.mockResolvedValue({
      data: [
        report({
          skipped: [
            {
              resourceType: "Media",
              identifier: "Media/img-1",
              reason: "Resource type Media is not used",
            },
          ],
        }),
      ],
    });
    renderConsole();
    await userEvent.click(screen.getByRole("button", { name: /Load bundle/ }));
    const table = await screen.findByRole("table", { name: "Items not stored" });
    expect(within(table).getByText("Media/img-1")).toBeInTheDocument();
    expect(within(table).getByText("Resource type Media is not used")).toBeInTheDocument();
  });

  it("[AC-003] says the content was already present when it is replaced", async () => {
    post.mockResolvedValue({ data: [report({ replaced: true })] });
    renderConsole();
    await userEvent.click(screen.getByRole("button", { name: /Load bundle/ }));
    expect((await screen.findAllByText(/nothing is duplicated/)).length).toBeGreaterThan(0);
    expect(screen.getAllByText("Already present").length).toBeGreaterThan(0);
  });

  it("[AC-001] shows an error when the load fails", async () => {
    post.mockResolvedValue({ error: {}, response: { status: 422 } });
    renderConsole();
    await userEvent.click(screen.getByRole("button", { name: /Load bundle/ }));
    expect(await screen.findByTestId("load-error")).toHaveTextContent(
      "The bundle file is not a parseable FHIR R4 bundle.",
    );
  });

  it("[AC-001] shows the recent ingest runs", async () => {
    get.mockResolvedValue({
      data: [
        {
          id: "run-z9",
          kind: "Bundles",
          sourceFile: "synth-hero-01.bundle.json",
          status: "Completed",
          countsByType: { Patient: 1 },
          failures: [],
          elapsedMs: 900,
          ingestToSummaryMs: 16800,
          startedAt: "2026-12-02T15:51:00Z",
        },
      ],
    });
    renderConsole();
    expect(await screen.findByText("run-z9")).toBeInTheDocument();
    expect(screen.getAllByText("16.8 s").length).toBeGreaterThan(0);
  });

  it("[AC-018] reports patients loaded, failures and elapsed time for a full-cohort load", async () => {
    renderConsole();
    await userEvent.click(screen.getByRole("button", { name: /Run full-cohort load/ }));
    expect(
      (
        await screen.findAllByText(
          /Full-cohort load finished: .* patients loaded, \d+ failures/,
          {},
          { timeout: 4000 },
        )
      ).length,
    ).toBeGreaterThan(0);
  });

  it("[AC-001] shows the empty state of the run log", async () => {
    renderConsole();
    await waitFor(() => expect(screen.getByText("No ingest runs yet.")).toBeInTheDocument());
  });

  it("[AC-001] shows an error when the run log cannot be loaded", async () => {
    get.mockResolvedValue({ error: {} });
    renderConsole();
    expect(await screen.findByText("The ingest runs could not be loaded.")).toBeInTheDocument();
  });
});

describe("DemoConsole persona picker", () => {
  it("[AC-055] issues a valid invite link for the selected persona", async () => {
    const token = crypto.randomUUID();
    get.mockImplementation((path: string) =>
      Promise.resolve(
        path === "/api/demo/personas"
          ? {
              data: {
                label: "Synthetic demonstration data",
                personas: [],
                selectedPatientId: "synth-hero-02",
                inviteLink: {
                  linkId: "l1",
                  patientId: "synth-hero-02",
                  kind: "invite",
                  token,
                  expiresAt: "2026-12-12T00:00:00Z",
                },
              },
            }
          : { data: [] },
      ),
    );
    renderConsole();
    await userEvent.click(screen.getByRole("tab", { name: "Access links" }));
    expect(screen.getAllByRole("option", { name: /synth-hero-0\d/ }).length).toBeGreaterThanOrEqual(
      6,
    );
    await userEvent.selectOptions(screen.getByLabelText("Persona"), "synth-hero-02");
    await userEvent.click(screen.getByRole("button", { name: /Issue link/ }));
    const url = (await screen.findByLabelText(/Link, shown once/)) as HTMLInputElement;
    expect(url.value).toContain("/portal/" + token);
    expect(get).toHaveBeenCalledWith("/api/demo/personas", {
      params: { query: { persona: "synth-hero-02" } },
    });
  });
});

describe("DemoConsole decision export", () => {
  it("[AC-110] fetches the decisions export from the API", async () => {
    get.mockImplementation((path: string) =>
      Promise.resolve(
        path === "/api/decisions/export"
          ? { data: { exportedAt: "2026-12-01T00:00:00Z", count: 4, decisions: [] } }
          : { data: [] },
      ),
    );
    renderConsole();
    await userEvent.click(screen.getByRole("tab", { name: "Decision export" }));
    await userEvent.click(screen.getByRole("button", { name: /Export all as JSON/ }));
    expect(await screen.findByText(/Exported 4 decisions as JSON/)).toBeInTheDocument();
    expect(get).toHaveBeenCalledWith("/api/decisions/export");
  });
});
