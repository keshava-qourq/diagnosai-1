import { render, screen, within } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";

import Worklist from "./Worklist";

describe("Worklist tiers", () => {
  it("[AC-040] shows Insufficient history and never Low on a thin record row", async () => {
    render(
      <MemoryRouter>
        <Worklist />
      </MemoryRouter>,
    );
    const heading = await screen.findByText("Luis Moreno", {}, { timeout: 3000 });
    const row = heading.closest("article, li, tr, div") as HTMLElement;
    let el: HTMLElement | null = heading;
    while (el && !within(el).queryByText("Insufficient history")) el = el.parentElement;
    expect(el).toBeTruthy();
    expect(within(row).queryByText(/\bLow\b/)).toBeNull();
  });

  it("[AC-043] shows the caveat where Low is shown", async () => {
    render(
      <MemoryRouter>
        <Worklist />
      </MemoryRouter>,
    );
    await screen.findByText("Luis Moreno", {}, { timeout: 3000 });
    expect(screen.getAllByText(/not a negative finding/).length).toBeGreaterThan(0);
  });
});
