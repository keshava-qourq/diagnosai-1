import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

const get = vi.fn();
vi.mock("@/api/client", () => ({ api: { GET: (...a: unknown[]) => get(...a) } }));

import HealthStory from "./HealthStory";

beforeEach(() => get.mockReset());

const story = {
  label: "Synthetic demonstration data",
  items: [
    {
      id: "b",
      date: "2021-02-01",
      description: "Back pain visits across providers: 2",
      sourceTags: ["Insurance claim"],
      detailLines: ["3 Jan 2021 clinic", "9 Jan 2021 urgent care"],
    },
    {
      id: "a",
      date: "2020-04-09",
      description: "Clinic visit for back pain.",
      sourceTags: ["Record", "You told us"],
      detailLines: [],
    },
  ],
  gaps: [
    {
      startDate: "2020-05-01",
      endDate: "2021-01-01",
      message: "we could not reach records for this period",
    },
  ],
};

describe("HealthStory", () => {
  it("[AC-057] [AC-058] [AC-059] lists items in date order with tags, gaps and label", async () => {
    get.mockResolvedValue({ data: story });
    render(<HealthStory token="t" />);
    expect(await screen.findByText("Clinic visit for back pain.")).toBeInTheDocument();
    const items = screen.getAllByRole("listitem").map((l) => l.textContent ?? "");
    expect(items[0]).toContain("Clinic visit");
    expect(items[1]).toContain("we could not reach records for this period");
    expect(items[2]).toContain("Back pain visits");
    expect(screen.getByText("Record")).toBeInTheDocument();
    expect(screen.getByText("You told us")).toBeInTheDocument();
    expect(screen.getByText("Insurance claim")).toBeInTheDocument();
    expect(screen.getByText("Synthetic demonstration data")).toBeInTheDocument();
    expect(screen.queryByText(/risk|tier|score/i)).not.toBeInTheDocument();
  });

  it("[AC-060] expands a summary line to its dated items", async () => {
    get.mockResolvedValue({ data: story });
    render(<HealthStory token="t" />);
    await screen.findByText("Clinic visit for back pain.");
    expect(screen.queryByText("3 Jan 2021 clinic")).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Show details" }));
    expect(screen.getByText("3 Jan 2021 clinic")).toBeInTheDocument();
    expect(screen.getByText("9 Jan 2021 urgent care")).toBeInTheDocument();
  });
});
