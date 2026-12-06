import { useCallback, useEffect, useRef, useState } from "react";

import { api } from "@/api/client";
import type { components } from "@/api/schema";

import ConfusionMatrix from "./ConfusionMatrix";

type Run = components["schemas"]["EvaluationRunRead"];

const POLL_MS = 2000;
const REFUSED = "Your role does not allow this view.";

const pct = (v?: number | null) => (v == null ? "—" : `${(v * 100).toFixed(1)}%`);

export default function EvaluationPanel() {
  const [threshold, setThreshold] = useState(0.5);
  const [runId, setRunId] = useState<string | null>(null);
  const [run, setRun] = useState<Run | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [refused, setRefused] = useState(false);
  const [starting, setStarting] = useState(false);
  const [seq, setSeq] = useState(0);
  const current = useRef<string | null>(null);

  const start = useCallback(async (t: number) => {
    setStarting(true);
    setError(null);
    const {
      data,
      error: err,
      response,
    } = await api.POST("/api/evaluation/runs", {
      body: { threshold: t },
    });
    setStarting(false);
    if (response?.status === 403) {
      setRefused(true);
      return;
    }
    if (err || !data) {
      setError("The evaluation could not be started.");
      return;
    }
    // The generated spec types the 202 body as an empty object; it carries the run id.
    const started = data as { runId: string };
    current.current = started.runId;
    setRunId(started.runId);
    setSeq((n) => n + 1);
    setRun(null);
  }, []);

  useEffect(() => {
    if (!runId) return;
    let stop = false;
    let timer: ReturnType<typeof setTimeout>;
    const poll = async () => {
      const { data, response } = await api.GET("/api/evaluation/runs/{run_id}", {
        params: { path: { run_id: runId } },
      });
      if (stop || current.current !== runId) return;
      if (response?.status === 403) {
        setRefused(true);
        return;
      }
      if (!data) {
        setError("The evaluation result could not be read.");
        return;
      }
      // The generated spec types the 200 body as an empty object; it is the run read model.
      const read = data as Run;
      setRun(read);
      if (read.status === "failed") setError("The evaluation run failed.");
      else if (read.status !== "complete") timer = setTimeout(poll, POLL_MS);
    };
    poll();
    return () => {
      stop = true;
      clearTimeout(timer);
    };
  }, [runId, seq]);

  const changeThreshold = (t: number) => {
    setThreshold(t);
    if (runId) start(t);
  };

  if (refused) {
    return (
      <div className="dc-card" role="alert">
        <h3 style={{ fontSize: 15, fontWeight: 600 }}>Cohort evaluation</h3>
        <p>{REFUSED}</p>
      </div>
    );
  }

  const m = run?.metrics;
  const th = run?.threshold ?? threshold;
  const at = ` (threshold ${th})`;
  const running = !!runId && !!run && run.status !== "complete" && run.status !== "failed";
  return (
    <div className="dc-card flex flex-col gap-4">
      <h3 style={{ fontSize: 15, fontWeight: 600 }}>Cohort evaluation</h3>
      <p className="dc-muted" style={{ fontSize: 13 }}>
        {run?.syntheticLabel || "Computed on synthetic data"}
      </p>
      <p className="dc-muted" style={{ fontSize: 13 }}>
        {run?.clinicalNote || "Demonstrates mechanical behaviour and not clinical accuracy."}
      </p>
      <p className="dc-muted" style={{ fontSize: 13 }}>
        Dataset version: {run?.datasetVersion || "—"} · Condition pack version:{" "}
        {run?.packVersion || "—"}
      </p>
      <div className="flex flex-wrap items-center gap-3">
        <label htmlFor="eval-threshold">Threshold: {threshold}</label>
        <input
          id="eval-threshold"
          type="range"
          min={0}
          max={1}
          step={0.05}
          value={threshold}
          onChange={(e) => changeThreshold(Number(e.target.value))}
        />
        <button className="dc-btn sec" disabled={starting} onClick={() => start(threshold)}>
          Run evaluation
        </button>
      </div>
      {error ? <p role="alert">{error}</p> : null}
      {(starting || running || (runId && !run)) && !error ? (
        <p className="dc-muted" role="status">
          Evaluation is running in the background…
        </p>
      ) : null}
      {m ? (
        <div className="flex flex-col gap-2">
          <p>
            Median lead time{at}:{" "}
            {m.medianLeadTime.medianDays == null ? "—" : `${m.medianLeadTime.medianDays} days`}
          </p>
          {m.journeySensitivity.map((j) => (
            <p key={j.journey}>
              Sensitivity, {j.journey.replace("_", "-")} journeys{at}: {pct(j.sensitivity)}
            </p>
          ))}
          {m.falseHighRates.map((f) => (
            <p key={f.lookAlikeType}>
              False-High rate, {f.lookAlikeType}
              {at}: {pct(f.rate)}
            </p>
          ))}
          <p>
            PPV at {m.ppvAtPrevalence.prevalence * 100}% prevalence{at}:{" "}
            {pct(m.ppvAtPrevalence.ppv)}
          </p>
          <p>
            Insufficient history coverage{at}: {pct(m.insufficientHistory.coverage)}
          </p>
          <p>
            Evidence-link completeness{at}: {pct(m.evidenceLinkCompleteness.percentage)}
          </p>
        </div>
      ) : null}
      {run?.confusionMatrix ? <ConfusionMatrix matrix={run.confusionMatrix} /> : null}
    </div>
  );
}
