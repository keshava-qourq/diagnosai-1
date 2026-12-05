// @ts-nocheck -- the generated schema may not list the visit-prep path until the API spec is regenerated.
import React from "react";

import { api } from "@/api/client";

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
function fmt(d: string) {
  const p = d.split("-");
  if (p.length < 3) return d;
  return +p[2] + " " + MONTHS[+p[1] - 1] + " " + p[0];
}

// The visit-prep summary: plain-language account, patterns worth raising with dates, questions to ask.
export default function VisitPrep({ token }: { token: string }) {
  const [state, setState] = React.useState("loading");
  const [summary, setSummary] = React.useState(null);

  React.useEffect(() => {
    let live = true;
    setState("loading");
    api
      .GET("/api/portal/{token}/visit-prep", { params: { path: { token } } })
      .then(({ data }) => {
        if (!live) return;
        if (data) {
          setSummary(data);
          setState("ready");
        } else {
          setSummary(null);
          setState("invalid");
        }
      })
      .catch(() => {
        if (live) {
          setSummary(null);
          setState("invalid");
        }
      });
    return () => {
      live = false;
    };
  }, [token]);

  if (state === "loading") return <p className="p-4 text-sm">Loading…</p>;
  if (state === "invalid")
    return (
      <div className="mx-auto w-full max-w-xl p-4" role="alert">
        <p className="font-semibold">This link is no longer valid.</p>
        <p className="text-sm">No patient data is shown.</p>
      </div>
    );

  return (
    <div className="mx-auto w-full max-w-xl overflow-x-hidden p-4 break-words">
      <h1 className="text-2xl font-semibold">Visit prep</h1>
      <p className="mb-4 text-sm">{summary.label}</p>
      <section className="mb-4">
        <h2 className="text-lg font-semibold">My history</h2>
        <p className="text-sm">{summary.historyAccount}</p>
      </section>
      <section className="mb-4">
        <h2 className="text-lg font-semibold">Patterns worth raising</h2>
        <ul className="flex flex-col gap-3">
          {summary.patterns.map((p, i) => (
            <li key={i} className="rounded border p-3">
              <p className="text-sm font-semibold">{p.title}</p>
              <p className="text-sm">{p.description}</p>
              {(p.dates || []).length > 0 ? (
                <p className="mt-1 text-xs">{p.dates.map(fmt).join(", ")}</p>
              ) : null}
            </li>
          ))}
        </ul>
      </section>
      <section>
        <h2 className="text-lg font-semibold">Questions to ask</h2>
        <ul className="list-disc pl-5 text-sm">
          {summary.questions.map((q, i) => (
            <li key={i}>{q.text}</li>
          ))}
        </ul>
      </section>
    </div>
  );
}
