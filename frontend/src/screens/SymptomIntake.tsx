// @ts-nocheck -- the generated schema does not list the intake paths until the API spec is regenerated.
import React from "react";

import { api } from "@/api/client";

const AREAS = [
  "Neck",
  "Upper back",
  "Lower back",
  "Left buttock",
  "Right buttock",
  "Hips",
  "Chest",
  "Heels",
  "Other joints",
];

// One intake question per screen, resuming at the next unanswered question.
export default function SymptomIntake({ token }: { token: string }) {
  const [state, setState] = React.useState("loading");
  const [data, setData] = React.useState(null);
  const [value, setValue] = React.useState("");
  const [areas, setAreas] = React.useState([]);
  const [whyOpen, setWhyOpen] = React.useState(false);
  const [saving, setSaving] = React.useState(false);
  const [failed, setFailed] = React.useState(false);

  const apply = (d) => {
    setData(d);
    setValue("");
    setAreas([]);
    setWhyOpen(false);
    setState("ready");
  };

  React.useEffect(() => {
    let live = true;
    api
      .GET("/api/portal/{token}/intake/next", { params: { path: { token } } })
      .then(({ data: d }) => {
        if (!live) return;
        if (d && d.progress) apply(d);
        else setState("none");
      })
      .catch(() => {
        if (live) setState("none");
      });
    return () => {
      live = false;
    };
  }, [token]);

  async function save(body) {
    setSaving(true);
    setFailed(false);
    try {
      const res = await api.POST("/api/portal/{token}/intake/answers", {
        params: { path: { token } },
        body: { question_id: data.question.question_id, ...body },
      });
      if (!res.data) {
        setFailed(true);
        return;
      }
      const next = await api.GET("/api/portal/{token}/intake/next", {
        params: { path: { token } },
      });
      if (next.data && next.data.progress) apply(next.data);
      else setFailed(true);
    } catch {
      setFailed(true);
    } finally {
      setSaving(false);
    }
  }

  if (state === "loading") return <p className="p-4 text-sm">Loading…</p>;
  if (state === "none") return null;

  const { progress, question } = data;
  if (data.done || !question)
    return (
      <section className="mx-auto w-full max-w-xl p-4">
        <h2 className="text-lg font-semibold">Symptom questions</h2>
        <p className="text-sm">All {progress.total} questions are answered. Thank you.</p>
      </section>
    );

  const type = question.answer_type;
  const options = question.options || [];
  const choices = type === "yes_no" && options.length === 0 ? ["Yes", "No"] : options;
  const bodyMap = type === "body_map";
  const areaList = bodyMap && options.length > 0 ? options : AREAS;
  const canSave = bodyMap ? areas.length > 0 : value.trim() !== "";

  return (
    <section className="mx-auto w-full max-w-xl overflow-x-hidden p-4 break-words">
      <h2 className="text-lg font-semibold">Symptom questions</h2>
      <p className="text-sm" aria-live="polite">
        Question {progress.position} of {progress.total} · {progress.remaining} remaining
      </p>
      <progress className="mb-3 w-full" max={progress.total} value={progress.answered} />
      <p className="mb-2 font-medium">{question.text}</p>
      <button
        type="button"
        className="mb-3 text-sm underline"
        aria-expanded={whyOpen}
        onClick={() => setWhyOpen((o) => !o)}
      >
        Why we ask
      </button>
      {whyOpen ? <p className="mb-3 rounded border p-2 text-sm">{question.why_we_ask}</p> : null}
      {bodyMap ? (
        <fieldset className="mb-3 flex flex-col gap-2">
          <legend className="sr-only">Affected areas</legend>
          {areaList.map((a) => (
            <label key={a} className="flex items-center gap-2 text-sm">
              <input
                type="checkbox"
                checked={areas.includes(a)}
                onChange={() =>
                  setAreas((l) => (l.includes(a) ? l.filter((x) => x !== a) : [...l, a]))
                }
              />
              {a}
            </label>
          ))}
        </fieldset>
      ) : choices.length > 0 ? (
        <fieldset className="mb-3 flex flex-col gap-2" aria-label="Answer choices">
          {choices.map((c) => (
            <label key={c} className="flex items-center gap-2 text-sm">
              <input
                type="radio"
                name="intake-choice"
                checked={value === c}
                onChange={() => setValue(c)}
              />
              {c}
            </label>
          ))}
        </fieldset>
      ) : (
        <input
          className="mb-3 w-full rounded border p-2 text-sm"
          aria-label={question.text}
          value={value}
          onChange={(e) => setValue(e.target.value)}
        />
      )}
      {failed ? (
        <p className="mb-2 text-sm" role="alert">
          We could not save that answer. Please try again.
        </p>
      ) : null}
      <div className="flex flex-wrap gap-2">
        <button
          type="button"
          className="rounded border px-3 py-2 text-sm"
          disabled={saving || !canSave}
          onClick={() => save(bodyMap ? { body_map_areas: areas } : { answer: value.trim() })}
        >
          Next
        </button>
        <button
          type="button"
          className="rounded border px-3 py-2 text-sm"
          disabled={saving}
          onClick={() => save({ unknown: true })}
        >
          I'm not sure
        </button>
      </div>
    </section>
  );
}
