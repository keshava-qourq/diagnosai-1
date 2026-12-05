import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

const get = vi.fn();
const post = vi.fn();
const del = vi.fn();
vi.mock("@/api/client", () => ({
  api: {
    GET: (...a: unknown[]) => get(...a),
    POST: (...a: unknown[]) => post(...a),
    DELETE: (...a: unknown[]) => del(...a),
  },
}));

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

  it("[AC-071] [AC-074] [AC-073] shares a link with QR, says no email or SMS, and revokes", async () => {
    get.mockResolvedValue({ data: story });
    post.mockResolvedValue({
      data: {
        label: "x",
        link_id: "L1",
        token: "tok",
        share_link: "http://h/share/tok",
        qr_payload: "http://h/share/tok",
        expires_at: "2030-01-01",
      },
    });
    del.mockResolvedValue({ data: { link_id: "L1", revoked: true } });
    const { container } = render(<HealthStory token="t" />);
    await screen.findByText("Clinic visit for back pain.");
    expect(screen.getByText(/Nothing is sent by email or SMS/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Share my case" }));
    expect(await screen.findByText("http://h/share/tok")).toBeInTheDocument();
    expect(container.querySelector("svg[aria-label='QR code for the share link']")).not.toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "Revoke share" }));
    expect(await screen.findByText("This share link is no longer valid.")).toBeInTheDocument();
    expect(del.mock.calls[0][1]).toEqual({ params: { path: { link_id: "L1" } } });
    expect(screen.queryByText("http://h/share/tok")).not.toBeInTheDocument();
  });

  it("[AC-071] shows an error when the share fails", async () => {
    get.mockResolvedValue({ data: story });
    post.mockResolvedValue({ data: undefined });
    render(<HealthStory token="t" />);
    await screen.findByText("Clinic visit for back pain.");
    fireEvent.click(screen.getByRole("button", { name: "Share my case" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("We could not create a share link");
  });

  it("[AC-114] [AC-115] shows the workup update without score or tier", async () => {
    get.mockResolvedValue({
      data: {
        ...story,
        workupUpdate: {
          title: "Your test results",
          summary: "Your tests did not find a cause.",
          testsDone: ["Blood test", "Spine scan"],
          ruledOut: ["No signs of inflammation"],
          ifSymptomsChange: "Contact your clinic if symptoms change.",
        },
      },
    });
    render(<HealthStory token="t" />);
    expect(await screen.findByText("Your test results")).toBeInTheDocument();
    expect(screen.getByText("Blood test")).toBeInTheDocument();
    expect(screen.getByText("No signs of inflammation")).toBeInTheDocument();
    expect(screen.getByText("Contact your clinic if symptoms change.")).toBeInTheDocument();
    expect(screen.queryByText(/risk|tier|score/i)).not.toBeInTheDocument();
  });

  it("[AC-114] shows no update block when none is returned", async () => {
    get.mockResolvedValue({ data: story });
    render(<HealthStory token="t" />);
    await screen.findByText("Clinic visit for back pain.");
    expect(screen.queryByText("Tests done")).not.toBeInTheDocument();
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
