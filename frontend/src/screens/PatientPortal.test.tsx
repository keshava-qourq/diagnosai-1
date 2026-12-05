import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

const get = vi.fn();
vi.mock("@/api/client", () => ({ api: { GET: (...a: unknown[]) => get(...a) } }));

import { InvitePortal } from "./PatientPortal";

const renderAt = (token: string) =>
  render(
    <MemoryRouter initialEntries={["/portal/" + token]}>
      <Routes>
        <Route path="/portal/:token" element={<InvitePortal />} />
      </Routes>
    </MemoryRouter>,
  );

beforeEach(() => get.mockReset());

describe("InvitePortal", () => {
  it("[AC-053] shows the health story for the token without sign-in", async () => {
    const token = crypto.randomUUID();
    get.mockResolvedValue({
      data: {
        label: "Synthetic demonstration data",
        items: [
          {
            id: "a",
            date: "2020-04-09",
            description: "Clinic visit for back pain.",
            sourceTags: ["Record"],
            detailLines: [],
          },
        ],
        gaps: [
          {
            startDate: "2020-05-01",
            endDate: "2022-01-01",
            message: "Records we could not reach",
          },
        ],
      },
    });
    renderAt(token);
    expect(await screen.findByText("Clinic visit for back pain.")).toBeInTheDocument();
    expect(screen.getByText("Records we could not reach")).toBeInTheDocument();
    expect(get).toHaveBeenCalledWith("/api/portal/{token}/health-story", {
      params: { path: { token } },
    });
  });

  it("[AC-054] [AC-056] shows only the not-valid message for a bad link", async () => {
    get.mockResolvedValue({ error: { detail: "no" } });
    renderAt("altered");
    expect(await screen.findByText("This link is no longer valid.")).toBeInTheDocument();
    expect(screen.queryByText("Clinic visit for back pain.")).not.toBeInTheDocument();
  });
});
