import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

const post = vi.fn();
const get = vi.fn();
vi.mock("@/api/client", () => ({
  api: { POST: (...a: unknown[]) => post(...a), GET: (...a: unknown[]) => get(...a) },
}));

import EvaluationPanel from "./EvaluationPanel";

const cell = (count: number, patientIds: string[] = []) => ({ count, patientIds });
const result = (threshold: number, over = {}) => ({
  runId: "r1",
  status: "complete",
  threshold,
  syntheticLabel: "Computed on synthetic data",
  clinicalNote: "Demonstrates mechanical behaviour and not clinical accuracy.",
  datasetVersion: "ds-1",
  packVersion: "pack-2",
  createdAt: "2026-12-06",
  metrics: {
    medianLeadTime: { threshold, medianDays: 120, patientsCounted: 5 },
    journeySensitivity: [
      { journey: "strong", threshold, sensitivity: 0.9, positives: 10, detected: 9 },
      { journey: "weak", threshold, sensitivity: 0.5, positives: 10, detected: 5 },
      { journey: "side_door", threshold, sensitivity: 0.4, positives: 10, detected: 4 },
    ],
    falseHighRates: [
      { lookAlikeType: "fibromyalgia", threshold, rate: 0.1, patients: 10, falseHigh: 1 },
    ],
    ppvAtPrevalence: { threshold, prevalence: 0.05, ppv: 0.25 },
    insufficientHistory: { threshold, coverage: 0.8, thinPatients: 5, labelledInsufficient: 4 },
    evidenceLinkCompleteness: { total: 10, resolvable: 10, percentage: 1 },
  },
  confusionMatrix: {
    threshold,
    truePositive: cell(3, ["p1", "p2", "p3"]),
    falsePositive: cell(1, ["p4"]),
    falseNegative: cell(0),
    trueNegative: cell(6, ["p5"]),
    totalScored: 10,
  },
  ...over,
});

beforeEach(() => {
  post.mockReset();
  get.mockReset();
  post.mockResolvedValue({ data: { runId: "r1", threshold: 0.5, status: "queued" } });
});

describe("EvaluationPanel", () => {
  it("[AC-127] always shows the synthetic label and versions", async () => {
    render(<EvaluationPanel />);
    expect(screen.getByText("Computed on synthetic data")).toBeInTheDocument();
    expect(screen.getByText(/not clinical accuracy/)).toBeInTheDocument();
    get.mockResolvedValue({ data: result(0.5) });
    await userEvent.click(screen.getByRole("button", { name: "Run evaluation" }));
    await waitFor(() => expect(screen.getByText(/ds-1/)).toBeInTheDocument());
    expect(screen.getByText(/pack-2/)).toBeInTheDocument();
  });

  it("[AC-124] shows every metric with the threshold in force", async () => {
    get.mockResolvedValue({ data: result(0.5) });
    render(<EvaluationPanel />);
    await userEvent.click(screen.getByRole("button", { name: "Run evaluation" }));
    await screen.findByText(/Median lead time \(threshold 0.5\): 120 days/);
    expect(screen.getByText(/Sensitivity, strong journeys/)).toBeInTheDocument();
    expect(screen.getByText(/Sensitivity, side-door journeys/)).toBeInTheDocument();
    expect(screen.getByText(/False-High rate, fibromyalgia/)).toBeInTheDocument();
    expect(screen.getByText(/PPV at 5% prevalence/)).toBeInTheDocument();
    expect(screen.getByText(/Insufficient history coverage/)).toBeInTheDocument();
    expect(screen.getByText(/Evidence-link completeness/)).toBeInTheDocument();
  });

  it("[AC-124] shows a background running status while polling", async () => {
    get.mockResolvedValue({
      data: result(0.5, { status: "running", metrics: null, confusionMatrix: null }),
    });
    render(<EvaluationPanel />);
    await userEvent.click(screen.getByRole("button", { name: "Run evaluation" }));
    expect(await screen.findByRole("status")).toHaveTextContent("running in the background");
  });

  it("[AC-128] shows the refusal to a demo-viewer", async () => {
    post.mockResolvedValue({ error: {}, response: { status: 403 } });
    render(<EvaluationPanel />);
    await userEvent.click(screen.getByRole("button", { name: "Run evaluation" }));
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Your role does not allow this view.",
    );
    expect(screen.queryByText(/Median lead time/)).not.toBeInTheDocument();
  });

  it("[AC-125] shows the confusion matrix and lists the patients behind a cell", async () => {
    get.mockResolvedValue({ data: result(0.5) });
    render(<EvaluationPanel />);
    await userEvent.click(screen.getByRole("button", { name: "Run evaluation" }));
    await userEvent.click(await screen.findByRole("button", { name: "True positive: 3" }));
    expect(screen.getByText("p2")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "True negative: 6" })).toBeInTheDocument();
  });

  it("[AC-126] recomputes everything when the threshold moves", async () => {
    get.mockResolvedValueOnce({ data: result(0.5) });
    render(<EvaluationPanel />);
    await userEvent.click(screen.getByRole("button", { name: "Run evaluation" }));
    await screen.findByText(/Median lead time \(threshold 0.5\)/);
    get.mockResolvedValue({ data: result(0.7) });
    fireEvent.change(screen.getByLabelText(/Threshold:/), { target: { value: "0.7" } });
    await waitFor(() =>
      expect(post).toHaveBeenLastCalledWith("/api/evaluation/runs", { body: { threshold: 0.7 } }),
    );
    await screen.findByText(/Median lead time \(threshold 0.7\)/);
    expect(screen.getByText("Confusion matrix at threshold 0.7")).toBeInTheDocument();
  });
});
