import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

const get = vi.fn();
const post = vi.fn();
vi.mock("@/api/client", () => ({
  api: { GET: (...a: unknown[]) => get(...a), POST: (...a: unknown[]) => post(...a) },
}));

import SymptomIntake from "./SymptomIntake";

beforeEach(() => {
  get.mockReset();
  post.mockReset();
});

const q1 = {
  label: "x",
  done: false,
  progress: { position: 3, answered: 2, remaining: 5, total: 7 },
  question: {
    question_id: "night_pain",
    text: "Does pain wake you at night?",
    why_we_ask: "Night pain is a common sign.",
    answer_type: "yes_no",
    options: [],
  },
};
const q2 = {
  label: "x",
  done: false,
  progress: { position: 4, answered: 3, remaining: 4, total: 7 },
  question: {
    question_id: "body_map",
    text: "Where does it hurt?",
    why_we_ask: "Location matters.",
    answer_type: "body_map",
    options: [],
  },
};

describe("SymptomIntake", () => {
  it("[AC-061] [AC-064] shows one question with progress and why-we-ask, resuming", async () => {
    get.mockResolvedValue({ data: q1 });
    render(<SymptomIntake token="t" />);
    expect(await screen.findByText("Does pain wake you at night?")).toBeInTheDocument();
    expect(screen.getByText(/Question 3 of 7/)).toBeInTheDocument();
    expect(screen.getByText(/5 remaining/)).toBeInTheDocument();
    expect(screen.queryByText("Night pain is a common sign.")).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Why we ask" }));
    expect(screen.getByText("Night pain is a common sign.")).toBeInTheDocument();
  });

  it("[AC-062] saves an answer and moves to the body map question", async () => {
    get.mockResolvedValueOnce({ data: q1 }).mockResolvedValueOnce({ data: q2 });
    post.mockResolvedValue({ data: { saved: true } });
    render(<SymptomIntake token="t" />);
    fireEvent.click(await screen.findByLabelText("Yes"));
    fireEvent.click(screen.getByRole("button", { name: "Next" }));
    expect(await screen.findByText("Where does it hurt?")).toBeInTheDocument();
    expect(post).toHaveBeenCalledWith("/api/portal/{token}/intake/answers", {
      params: { path: { token: "t" } },
      body: { question_id: "night_pain", answer: "Yes" },
    });
    fireEvent.click(screen.getByLabelText("Lower back"));
    post.mockResolvedValue({ data: { saved: true } });
    get.mockResolvedValueOnce({ data: { ...q2, done: true, question: null } });
    fireEvent.click(screen.getByRole("button", { name: "Next" }));
    expect(await screen.findByText(/questions are answered/)).toBeInTheDocument();
    expect(post).toHaveBeenLastCalledWith("/api/portal/{token}/intake/answers", {
      params: { path: { token: "t" } },
      body: { question_id: "body_map", body_map_areas: ["Lower back"] },
    });
  });

  it("[AC-065] sends 'I'm not sure' as unknown and continues", async () => {
    get.mockResolvedValueOnce({ data: q1 }).mockResolvedValueOnce({ data: q2 });
    post.mockResolvedValue({ data: { saved: true } });
    render(<SymptomIntake token="t" />);
    fireEvent.click(await screen.findByRole("button", { name: "I'm not sure" }));
    expect(await screen.findByText("Where does it hurt?")).toBeInTheDocument();
    expect(post).toHaveBeenCalledWith("/api/portal/{token}/intake/answers", {
      params: { path: { token: "t" } },
      body: { question_id: "night_pain", unknown: true },
    });
  });

  it("[AC-063] shows an error when the answer cannot be saved", async () => {
    get.mockResolvedValue({ data: q1 });
    post.mockResolvedValue({ error: {} });
    render(<SymptomIntake token="t" />);
    fireEvent.click(await screen.findByRole("button", { name: "I'm not sure" }));
    expect(await screen.findByRole("alert")).toBeInTheDocument();
    expect(screen.getByText("Does pain wake you at night?")).toBeInTheDocument();
  });
});
