import { render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

const get = vi.fn();
vi.mock("@/api/client", () => ({ api: { GET: (...a: unknown[]) => get(...a) } }));

import VisitPrep from "./VisitPrep";

beforeEach(() => get.mockReset());

const summary = {
  label: "Synthetic demonstration data",
  historyAccount: "You have had back pain since 2020.",
  patterns: [
    {
      title: "Back pain that eases with movement",
      description: "Noted at several visits.",
      dates: ["2020-04-09", "2021-01-03"],
    },
  ],
  questions: [
    { text: "Could this be inflammatory back pain?" },
    { text: "Should I be tested for HLA-B27?" },
  ],
};

describe("VisitPrep", () => {
  it("[AC-067] [AC-069] shows the account, patterns with dates and questions", async () => {
    get.mockResolvedValue({ data: summary });
    render(<VisitPrep token="t" />);
    expect(await screen.findByText("You have had back pain since 2020.")).toBeInTheDocument();
    expect(screen.getByText("Back pain that eases with movement")).toBeInTheDocument();
    expect(screen.getByText("9 Apr 2020, 3 Jan 2021")).toBeInTheDocument();
    expect(screen.getByText("Could this be inflammatory back pain?")).toBeInTheDocument();
    expect(screen.getByText("Should I be tested for HLA-B27?")).toBeInTheDocument();
  });

  it("[AC-068] shows no risk score or tier", async () => {
    get.mockResolvedValue({ data: summary });
    render(<VisitPrep token="t" />);
    await screen.findByText("You have had back pain since 2020.");
    expect(screen.queryByText(/risk|tier|score|likely/i)).not.toBeInTheDocument();
  });

  it("[AC-067] shows the invalid-link message when the link fails", async () => {
    get.mockResolvedValue({ data: undefined });
    render(<VisitPrep token="t" />);
    expect(await screen.findByText("This link is no longer valid.")).toBeInTheDocument();
  });
});
