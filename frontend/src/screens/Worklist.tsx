// @ts-nocheck -- generated from the approved design under its JS runtime contract; not hand-written TypeScript.
/* eslint-disable @typescript-eslint/no-unused-vars */
import React from "react";

import * as UI from "@/lib/ui";
import { Icons } from "@/lib/icons";
import { brand } from "@/lib/brand";
import { api } from "@/api/client";
import { useNavigate } from "@/lib/navigate";

const { Input, Label, Select, Empty } = UI;

const { Search, Check, X, ChevronRight, ChevronDown, Clock, Filter, ArrowRight, AlertCircle } =
  Icons;

const TIER_ORDER = ["High", "Moderate", "Insufficient history", "Low"];
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

function fmtDate(iso) {
  if (!iso) return "not yet scored";
  const [y, m, d] = String(iso).slice(0, 10).split("-").map(Number);
  return d + " " + MONTHS[m - 1] + " " + y;
}

const CSS = `
.wl-root, .wl-root * { box-sizing: border-box; }
.wl-root h1, .wl-root h2, .wl-root h3, .wl-root p, .wl-root ul, .wl-root ol { margin: 0; padding: 0; }
.wl-root ul, .wl-root ol { list-style: none; }
.wl-sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
.wl-root button, .wl-root input, .wl-root select { font-family: inherit; font-size: 15px; }
.wl-root :focus-visible { outline: 2px solid var(--brand-fg); outline-offset: 2px; }
.wl-page { max-width: 1440px; margin: 0 auto; padding: 24px 16px 40px; }
.wl-top { display: grid; gap: 24px; grid-template-columns: 1fr; margin-bottom: 24px; }
.wl-panels { display: grid; gap: 16px; grid-template-columns: 1fr; margin-bottom: 24px; }
.wl-card { background: var(--wl-surface); border: 1px solid var(--wl-line); border-radius: 40px; padding: 24px; }
.wl-chip { min-height: 44px; display: inline-flex; align-items: center; gap: 8px; padding: 8px 16px; border-radius: 9999px; border: 1px solid var(--wl-line); background: transparent; color: var(--brand-fg); cursor: pointer; transition: background-color 180ms ease, color 180ms ease, border-color 180ms ease; }
.wl-chip:hover { border-color: var(--brand-fg); }
.wl-chip[aria-pressed="true"] { background: var(--brand-fg); color: var(--wl-ink); border-color: var(--brand-fg); }
.wl-btn { min-height: 44px; display: inline-flex; align-items: center; justify-content: center; gap: 8px; padding: 8px 20px; border-radius: 9999px; border: 1px solid var(--brand-fg); background: transparent; color: var(--brand-fg); cursor: pointer; font-weight: 600; transition: background-color 180ms ease, color 180ms ease; white-space: nowrap; }
.wl-btn:hover { background: var(--brand-fg); color: var(--wl-ink); }
.wl-btn:active { opacity: 0.85; }
.wl-btn-solid { background: var(--brand-fg); color: var(--wl-ink); }
.wl-btn-solid:hover { background: transparent; color: var(--brand-fg); }
.wl-btn[disabled] { opacity: 0.5; cursor: default; }
.wl-field { min-height: 44px; width: 100%; border-radius: 40px; border: 1px solid var(--wl-line); background: var(--brand-bg); color: var(--brand-fg); padding: 8px 16px; transition: border-color 180ms ease; }
.wl-field:hover { border-color: var(--brand-fg); }
.wl-list { border: 1px solid var(--wl-line); border-radius: 40px; background: var(--wl-surface); overflow: hidden; animation: wl-fade 300ms ease both; }
.wl-head { display: none; }
.wl-row { display: grid; gap: 12px 16px; padding: 24px; border-top: 1px solid var(--wl-line); transition: background-color 180ms ease; animation: wl-in 500ms ease both; grid-template-columns: 1fr; grid-template-areas: "status" "patient" "reason" "history" "intake" "scored" "action"; align-items: start; }
.wl-row:first-child { border-top: 0; }
.wl-row:hover { background: var(--wl-accent); }
.wl-a-status { grid-area: status; } .wl-a-patient { grid-area: patient; } .wl-a-reason { grid-area: reason; }
.wl-a-history { grid-area: history; } .wl-a-intake { grid-area: intake; } .wl-a-scored { grid-area: scored; } .wl-a-action { grid-area: action; }
.wl-lab { display: block; font-size: 13px; color: var(--wl-muted); margin-bottom: 4px; }
.wl-skel { height: 16px; border-radius: 9999px; background: var(--wl-line); animation: wl-pulse 500ms ease-in-out infinite alternate; }
@keyframes wl-in { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
@keyframes wl-fade { from { opacity: 0; } to { opacity: 1; } }
@keyframes wl-pulse { from { opacity: 0.4; } to { opacity: 0.9; } }
@media (min-width: 640px) {
  .wl-page { padding: 24px 24px 40px; }
  .wl-row { grid-template-columns: repeat(3, 1fr); grid-template-areas: "status status action" "patient patient patient" "reason reason reason" "history intake scored"; }
  .wl-a-action { justify-self: end; }
}
@media (min-width: 1100px) {
  .wl-page { padding: 40px; }
  .wl-top { grid-template-columns: 1fr auto; align-items: end; }
  .wl-panels { grid-template-columns: 3fr 2fr; }
  .wl-head, .wl-row { grid-template-columns: 176px minmax(0,1fr) 168px 168px 120px 136px; column-gap: 16px; }
  .wl-head { display: grid; padding: 16px 24px; font-size: 13px; color: var(--wl-muted); }
  .wl-row { grid-template-areas: "status patient history intake scored action" "status reason reason reason reason action"; }
  .wl-a-action { align-self: center; justify-self: end; grid-row: 1 / span 2; }
  .wl-lab { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
}
@media (prefers-reduced-motion: reduce) {
  .wl-root *, .wl-root *::before, .wl-root *::after { animation: none !important; transition: none !important; }
}
`;

function TierChip({ tier }) {
  const base = {
    display: "inline-flex",
    alignItems: "center",
    gap: 8,
    padding: "8px 16px",
    borderRadius: 9999,
    fontSize: 13,
    fontWeight: 600,
    whiteSpace: "nowrap",
    border: "1px solid var(--brand-fg)",
    color: "var(--brand-fg)",
    background: "transparent",
  };
  if (tier === "High") {
    return (
      <span style={{ ...base, background: "var(--brand-fg)", color: "var(--wl-ink)" }}>
        <AlertCircle size={16} aria-hidden="true" />
        High
      </span>
    );
  }
  if (tier === "Moderate") {
    return (
      <span style={base}>
        <AlertCircle size={16} aria-hidden="true" />
        Moderate
      </span>
    );
  }
  if (tier === "Insufficient history") {
    return (
      <span style={{ ...base, borderStyle: "dashed" }}>
        <Clock size={16} aria-hidden="true" />
        Insufficient history
      </span>
    );
  }
  return (
    <span style={{ ...base, borderColor: "var(--wl-line)", fontWeight: 500 }}>
      <ChevronDown size={16} aria-hidden="true" />
      Low
    </span>
  );
}

function IntakeIcon({ state }) {
  if (state === "complete") return <Check size={16} aria-hidden="true" />;
  if (state === "in progress") return <Clock size={16} aria-hidden="true" />;
  return <X size={16} aria-hidden="true" />;
}

function Skeleton() {
  return (
    <div className="wl-list" role="status" aria-live="polite">
      <p className="wl-sr">Scoring the worklist. Fetching the latest tiers.</p>
      {[0, 1, 2, 3, 4].map((i) => (
        <div key={i} className="wl-row" style={{ animation: "none" }} aria-hidden="true">
          <div className="wl-a-status">
            <div className="wl-skel" style={{ width: 128, height: 32 }} />
          </div>
          <div className="wl-a-patient">
            <div className="wl-skel" style={{ width: 160 }} />
          </div>
          <div className="wl-a-reason">
            <div className="wl-skel" style={{ width: "90%" }} />
          </div>
          <div className="wl-a-history">
            <div className="wl-skel" style={{ width: 96 }} />
          </div>
          <div className="wl-a-intake">
            <div className="wl-skel" style={{ width: 96 }} />
          </div>
          <div className="wl-a-scored">
            <div className="wl-skel" style={{ width: 80 }} />
          </div>
          <div className="wl-a-action">
            <div className="wl-skel" style={{ width: 112, height: 44 }} />
          </div>
        </div>
      ))}
    </div>
  );
}

export default function Screen() {
  const navigate = useNavigate();
  const [role, setRole] = React.useState("clinician");
  const [query, setQuery] = React.useState("");
  const [tierFilter, setTierFilter] = React.useState("All");
  const [loading, setLoading] = React.useState(true);
  const [failed, setFailed] = React.useState(false);
  const [data, setData] = React.useState(null);
  const [reload, setReload] = React.useState(0);

  const q = query.trim();
  React.useEffect(() => {
    let live = true;
    setLoading(true);
    setFailed(false);
    const params = {};
    if (tierFilter !== "All") params.status = tierFilter;
    if (q) params.search = q;
    api
      .GET("/api/worklist", { params: { query: params } })
      .then((res) => {
        if (!live) return;
        if (res.error || !res.data) setFailed(true);
        else setData(res.data);
        setLoading(false);
      })
      .catch(() => {
        if (!live) return;
        setFailed(true);
        setLoading(false);
      });
    return () => {
      live = false;
    };
  }, [tierFilter, q, reload]);

  const refresh = () => setReload((n) => n + 1);
  const visible = data?.items ?? [];
  const total = data?.matching_count ?? visible.length;
  const clearFilters = () => {
    setQuery("");
    setTierFilter("All");
  };
  const filtersActive = q || tierFilter !== "All";

  const rootStyle = {
    "--wl-surface": brand.primaryColor,
    "--wl-accent": brand.accentColor,
    "--wl-ink": brand.backgroundColor,
    "--wl-line": "color-mix(in srgb, var(--brand-fg) 18%, transparent)",
    "--wl-muted": "color-mix(in srgb, var(--brand-fg) 72%, transparent)",
    background: "var(--brand-bg)",
    color: "var(--brand-fg)",
    fontFamily: brand.fontBody,
    fontSize: 15,
    lineHeight: 1.5,
    minHeight: "100%",
    fontVariantNumeric: "tabular-nums",
  };
  const muted = { color: "var(--wl-muted)", fontSize: 13 };

  return (
    <div className="wl-root" style={rootStyle}>
      <style>{CSS}</style>
      <div className="wl-page">
        <header className="wl-top">
          <div>
            <p style={{ ...muted, marginBottom: 8 }}>DiagnosAI · Clinician</p>
            <h1
              style={{
                fontSize: 28,
                fontWeight: 600,
                lineHeight: 1.2,
                fontFamily: brand.fontHeading,
              }}
            >
              Worklist
            </h1>
            <p style={{ ...muted, fontSize: 15, marginTop: 8, maxWidth: 640 }}>
              Patients who may warrant a closer look at axial spondyloarthritis, ordered by status.
              Each row says why and how much history stands behind it.
            </p>
          </div>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 16, alignItems: "end" }}>
            <div style={{ minWidth: 200 }}>
              <Label htmlFor="wl-role" style={{ ...muted, display: "block", marginBottom: 4 }}>
                Signed in as Dr. Anika Patel, role
              </Label>
              <Select
                id="wl-role"
                className="wl-field"
                value={role}
                onChange={(e) => setRole(e.target.value)}
              >
                <option value="clinician">Clinician</option>
                <option value="demo-viewer">Demo viewer</option>
              </Select>
            </div>
          </div>
        </header>

        {role !== "clinician" ? (
          <section
            aria-labelledby="wl-denied"
            className="wl-card"
            style={{ padding: 40, maxWidth: 800, animation: "wl-fade 300ms ease both" }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 16 }}>
              <AlertCircle size={24} aria-hidden="true" />
              <h2 id="wl-denied" style={{ fontSize: 24, fontWeight: 600, lineHeight: 1.2 }}>
                The worklist is for clinician accounts
              </h2>
            </div>
            <p style={{ maxWidth: 640 }}>
              Your demo-viewer account can open the odyssey replay, which shows what happened
              against what the copilot would have done. Patient worklists, case summaries and the
              evaluation view stay with clinician accounts, and no patient data from them has been
              loaded on this page.
            </p>
            <p style={{ ...muted, marginTop: 16, maxWidth: 640 }}>
              Need clinician access? Ask the DiagnosAI team who provisioned your account. Accounts
              are created by the team, not by self-registration.
            </p>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 16, marginTop: 24 }}>
              <button
                type="button"
                className="wl-btn wl-btn-solid"
                onClick={() => navigate("odyssey-replay")}
              >
                Open the odyssey replay <ArrowRight size={16} aria-hidden="true" />
              </button>
              <button type="button" className="wl-btn" onClick={() => navigate("sign-in")}>
                Sign in with another account
              </button>
            </div>
          </section>
        ) : (
          <>
            <div className="wl-panels">
              <section className="wl-card" aria-labelledby="wl-find">
                <h2 id="wl-find" style={{ fontSize: 15, fontWeight: 600, marginBottom: 16 }}>
                  Find a patient
                </h2>
                <div
                  style={{
                    display: "grid",
                    gap: 16,
                    gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
                    marginBottom: 16,
                  }}
                >
                  <div>
                    <Label
                      htmlFor="wl-search"
                      style={{ ...muted, display: "block", marginBottom: 4 }}
                    >
                      Search by name or patient ID
                    </Label>
                    <div style={{ position: "relative" }}>
                      <span
                        style={{
                          position: "absolute",
                          left: 16,
                          top: 0,
                          bottom: 0,
                          display: "flex",
                          alignItems: "center",
                          pointerEvents: "none",
                        }}
                      >
                        <Search size={16} aria-hidden="true" />
                      </span>
                      <Input
                        id="wl-search"
                        className="wl-field"
                        style={{ paddingLeft: 40 }}
                        value={query}
                        onChange={(e) => setQuery(e.target.value)}
                        placeholder="e.g. Marcus or synth-hero-05"
                        autoComplete="off"
                      />
                    </div>
                  </div>
                </div>
                <div
                  role="group"
                  aria-label="Filter by status"
                  style={{ display: "flex", flexWrap: "wrap", gap: 8 }}
                >
                  {["All", ...TIER_ORDER].map((t) => (
                    <button
                      key={t}
                      type="button"
                      className="wl-chip"
                      aria-pressed={tierFilter === t}
                      onClick={() => setTierFilter(t)}
                      style={{ fontSize: 13 }}
                    >
                      {t}
                    </button>
                  ))}
                </div>
                <div
                  style={{ marginTop: 16, paddingTop: 16, borderTop: "1px solid var(--wl-line)" }}
                >
                  <p style={{ ...muted }}>
                    <strong style={{ color: "var(--brand-fg)", fontWeight: 600 }}>
                      Ordering rule:
                    </strong>{" "}
                    {data?.ordering_rule ||
                      "High, then Moderate, then Insufficient history, then Low."}
                  </p>
                </div>
              </section>
            </div>

            <section aria-labelledby="wl-list-h">
              <div
                style={{
                  display: "flex",
                  flexWrap: "wrap",
                  alignItems: "center",
                  justifyContent: "space-between",
                  gap: 16,
                  marginBottom: 16,
                }}
              >
                <div>
                  <h2 id="wl-list-h" style={{ fontSize: 24, fontWeight: 600, lineHeight: 1.2 }}>
                    Patients by status
                  </h2>
                  <p role="status" aria-live="polite" style={{ ...muted, marginTop: 4 }}>
                    {loading
                      ? "Refreshing scores…"
                      : failed
                        ? "The worklist could not be loaded."
                        : total +
                          (total === 1 ? " patient" : " patients") +
                          (filtersActive ? " matching your filters" : "")}
                  </p>
                </div>
                <div style={{ display: "flex", flexWrap: "wrap", alignItems: "center", gap: 16 }}>
                  <p style={{ ...muted, display: "flex", alignItems: "center", gap: 8 }}>
                    <Clock size={16} aria-hidden="true" />
                    {data?.label || "Current tiers"}
                  </p>
                  <button type="button" className="wl-btn" onClick={refresh} disabled={loading}>
                    Refresh scores
                  </button>
                </div>
              </div>

              {loading ? (
                <Skeleton />
              ) : failed ? (
                <div className="wl-card" role="alert">
                  <p>The worklist could not be loaded. Try refreshing the scores.</p>
                </div>
              ) : visible.length === 0 ? (
                <div
                  className="wl-card"
                  style={{ padding: 40, animation: "wl-fade 300ms ease both" }}
                >
                  <Empty
                    title="No patients match those filters"
                    description={
                      "Nothing on the worklist fits" +
                      (q ? ' "' + query.trim() + '"' : "") +
                      (tierFilter !== "All" ? " at " + tierFilter : "") +
                      ". Clear the filters to see every patient."
                    }
                    action={
                      <button type="button" className="wl-btn wl-btn-solid" onClick={clearFilters}>
                        Clear filters
                      </button>
                    }
                  />
                </div>
              ) : (
                <div className="wl-list">
                  <div className="wl-head" aria-hidden="true">
                    <span>Status</span>
                    <span>Patient</span>
                    <span>Reachable history</span>
                    <span>Symptom intake</span>
                    <span>Last scored</span>
                    <span />
                  </div>
                  <ul>
                    {visible.map((p, i) => (
                      <li
                        key={p.patient_id}
                        className="wl-row"
                        style={{ animationDelay: Math.min(i, 6) * 40 + "ms" }}
                      >
                        <div className="wl-a-status">
                          <span className="wl-lab">Status</span>
                          <TierChip tier={p.tier} />
                        </div>
                        <div className="wl-a-patient">
                          <h3 style={{ fontSize: 15, fontWeight: 600 }}>
                            <span className="wl-sr">Patient </span>
                            {p.patient_name || p.patient_id}
                          </h3>
                          <p style={muted}>{p.patient_id}</p>
                        </div>
                        <div className="wl-a-reason">
                          <span className="wl-lab">Why this status</span>
                          <p>{p.reason}</p>
                          {p.tier === "Low" && (
                            <p style={{ ...muted, marginTop: 4 }}>
                              Absence of a flag is not a negative finding.
                            </p>
                          )}
                        </div>
                        <div className="wl-a-history">
                          <span className="wl-lab">Reachable history</span>
                          <p style={{ fontWeight: 600 }}>{p.history_span}</p>
                          {p.earliest_reachable_date && (
                            <p style={muted}>since {fmtDate(p.earliest_reachable_date)}</p>
                          )}
                        </div>
                        <div className="wl-a-intake">
                          <span className="wl-lab">Symptom intake</span>
                          <p
                            style={{ display: "flex", alignItems: "center", gap: 8, fontSize: 13 }}
                          >
                            <IntakeIcon state={p.intake_complete ? "complete" : "not started"} />
                            {p.intake_complete ? "Intake complete" : "Intake incomplete"}
                          </p>
                        </div>
                        <div className="wl-a-scored">
                          <span className="wl-lab">Last scored</span>
                          <p style={{ fontSize: 13 }}>{fmtDate(p.last_scored_date)}</p>
                        </div>
                        <div className="wl-a-action">
                          <button
                            type="button"
                            className="wl-btn"
                            onClick={() => navigate("case-summary/" + p.patient_id)}
                            aria-label={"Open case for " + (p.patient_name || p.patient_id)}
                          >
                            Open case <ChevronRight size={16} aria-hidden="true" />
                          </button>
                        </div>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </section>
          </>
        )}

        <footer
          style={{
            marginTop: 40,
            paddingTop: 24,
            borderTop: "1px solid var(--wl-line)",
            display: "flex",
            flexWrap: "wrap",
            justifyContent: "space-between",
            gap: 16,
          }}
        >
          <p style={{ ...muted, maxWidth: 640 }}>
            Synthetic demonstration data. Every patient here is synthetic (dataset v0.1, test split)
            and none is a real person. Statuses are considerations for clinical review, not
            diagnoses.
          </p>
          <p style={{ ...muted, maxWidth: 640 }} data-note="energy-assumption">
            No energy-sector rule (NERC CIP, IEC 62443, meter data handling) has been applied. The
            discovery intake tagged this project Energy &amp; Utilities, but the product is digital
            health. Assumption awaiting the human to confirm or correct.
          </p>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 16 }}>
            <button
              type="button"
              className="wl-btn"
              style={{ fontSize: 13 }}
              onClick={() => navigate("demo-console")}
            >
              Demo console
            </button>
            <button
              type="button"
              className="wl-btn"
              style={{ fontSize: 13 }}
              onClick={() => navigate("patient-portal")}
            >
              Patient view: My health story
            </button>
          </div>
        </footer>
      </div>
    </div>
  );
}
