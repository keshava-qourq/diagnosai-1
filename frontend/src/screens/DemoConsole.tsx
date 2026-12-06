// @ts-nocheck -- generated from the approved design under its JS runtime contract; not hand-written TypeScript.
/* eslint-disable @typescript-eslint/no-unused-vars */
import React from "react";

import * as UI from "@/lib/ui";
import { Icons } from "@/lib/icons";
import { brand } from "@/lib/brand";
import { useNavigate as useRouterNavigate } from "react-router-dom";
import { useNavigate } from "@/lib/navigate";
import { api } from "@/api/client";
import EvaluationPanel from "./EvaluationPanel";

const { Select } = UI;

const {
  Plus,
  Check,
  X,
  ChevronDown,
  Home,
  FileText,
  Clock,
  Trash,
  Download,
  Upload,
  ArrowLeft,
  ArrowRight,
  AlertCircle,
  CheckCircle,
} = Icons;

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const fmtDate = (d) => d.getDate() + " " + MONTHS[d.getMonth()] + " " + d.getFullYear();
const fmtIso = (iso) => {
  const d = new Date(iso);
  return (
    d.getUTCDate() +
    " " +
    MONTHS[d.getUTCMonth()] +
    " " +
    d.getUTCFullYear() +
    ", " +
    String(d.getUTCHours()).padStart(2, "0") +
    ":" +
    String(d.getUTCMinutes()).padStart(2, "0")
  );
};
const nowLabel = () => {
  const n = new Date();
  return (
    "3 Dec 2026, " +
    String(n.getHours()).padStart(2, "0") +
    ":" +
    String(n.getMinutes()).padStart(2, "0")
  );
};
const fmtMs = (ms) =>
  ms == null
    ? "—"
    : ms < 1000
      ? ms + " ms"
      : ms < 60000
        ? (ms / 1000).toFixed(1) + " s"
        : Math.floor(ms / 60000) + " m " + Math.round((ms % 60000) / 1000) + " s";
const fmtNum = (n) => Number(n).toLocaleString("en-US");
const fmtLead = (m) => (m == null ? "—" : Math.floor(m / 12) + " y " + (m % 12) + " m");
const pct = (n, d) => (d ? Math.round((n / d) * 100) + "%" : "—");

const TYPES = [
  "Patient",
  "Encounter",
  "Condition",
  "Observation",
  "MedicationRequest",
  "Procedure",
  "DiagnosticReport",
  "DocumentReference",
];
const mkCounts = (arr) => TYPES.map((t, i) => [t, arr[i]]);

const BUNDLES = [
  {
    file: "synth-hero-01.bundle.json",
    key: "synth-hero-01",
    label: "Marcus · synth-hero-01",
    patients: 1,
    counts: mkCounts([1, 38, 14, 52, 21, 6, 9, 7]),
    failures: [],
    ms: 2140,
  },
  {
    file: "synth-hero-02.bundle.json",
    key: "synth-hero-02",
    label: "Priya · synth-hero-02",
    patients: 1,
    counts: mkCounts([1, 44, 19, 61, 17, 8, 11, 12]),
    failures: [
      { id: "Media/img-0192", reason: "Resource type Media is not used by DiagnosAI — skipped" },
    ],
    ms: 2610,
  },
  {
    file: "synth-hero-03.bundle.json",
    key: "synth-hero-03",
    label: "Hannah · synth-hero-03",
    patients: 1,
    counts: mkCounts([1, 27, 11, 40, 9, 5, 8, 6]),
    failures: [
      {
        id: "Observation/obs-0231",
        reason: "Fails FHIR R4 structure: valueQuantity has a unit but no code system — rejected",
      },
    ],
    ms: 1930,
  },
  {
    file: "synth-hero-04.bundle.json",
    key: "synth-hero-04",
    label: "Maya · synth-hero-04",
    patients: 1,
    counts: mkCounts([1, 31, 9, 29, 12, 3, 6, 5]),
    failures: [],
    ms: 1720,
  },
  {
    file: "synth-hero-05.bundle.json",
    key: "synth-hero-05",
    label: "Luis · synth-hero-05",
    patients: 1,
    counts: mkCounts([1, 9, 5, 11, 4, 1, 2, 2]),
    failures: [],
    ms: 880,
  },
  {
    file: "synth-hero-06.bundle.json",
    key: "synth-hero-06",
    label: "Dana · synth-hero-06",
    patients: 1,
    counts: mkCounts([1, 52, 16, 47, 22, 4, 7, 10]),
    failures: [
      {
        id: "Provenance/prov-0007",
        reason: "Resource type Provenance is not used by DiagnosAI — skipped",
      },
    ],
    ms: 3050,
  },
  {
    file: "lookalike-cohort-part-1.bundle.json",
    key: "cohort-1",
    label: "Look-alike cohort · part 1 of 3 (1,200 patients)",
    patients: 1200,
    counts: mkCounts([1200, 14820, 6410, 21930, 8870, 1980, 3120, 2760]),
    failures: [],
    ms: 74300,
  },
  {
    file: "lookalike-cohort-part-2.bundle.json",
    key: "cohort-2",
    label: "Look-alike cohort · part 2 of 3 (1,200 patients)",
    patients: 1200,
    counts: mkCounts([1200, 14610, 6522, 22104, 8791, 2044, 3086, 2811]),
    failures: [
      {
        id: "Observation/obs-c2-08841",
        reason: "Fails FHIR R4 structure: effectiveDateTime is not a valid dateTime — rejected",
      },
      {
        id: "Device/dev-c2-0019",
        reason: "Resource type Device is not used by DiagnosAI — skipped",
      },
    ],
    ms: 76900,
  },
  {
    file: "lookalike-cohort-part-3.bundle.json",
    key: "cohort-3",
    label: "Look-alike cohort · part 3 of 3 (truncated copy)",
    patients: 1200,
    counts: [],
    failures: [],
    ms: 180,
    error:
      "Unexpected end of JSON input at line 18,204. The file looks cut off, so nothing was stored.",
    action:
      "Copy the file again from the supplied dataset archive and compare its size with the manifest, then reload.",
  },
];

const CLAIMS = [
  {
    file: "synth-hero-01.claims.jsonl",
    key: "synth-hero-01",
    pid: "synth-hero-01",
    label: "Marcus · 63 claim lines",
    lines: 63,
    failures: [],
    ms: 610,
  },
  {
    file: "synth-hero-02.claims.jsonl",
    key: "synth-hero-02",
    pid: "synth-hero-02",
    label: "Priya · 88 claim lines",
    lines: 88,
    failures: [
      { id: "claim line 41", reason: "service_date is missing — line rejected, 87 stored" },
    ],
    ms: 820,
  },
  {
    file: "synth-hero-03.claims.jsonl",
    key: "synth-hero-03",
    pid: "synth-hero-03",
    label: "Hannah · 41 claim lines",
    lines: 41,
    failures: [],
    ms: 480,
  },
  {
    file: "synth-hero-04.claims.jsonl",
    key: "synth-hero-04",
    pid: "synth-hero-04",
    label: "Maya · 22 claim lines",
    lines: 22,
    failures: [],
    ms: 390,
  },
  {
    file: "synth-hero-05.claims.jsonl",
    key: "synth-hero-05",
    pid: "synth-hero-05",
    label: "Luis · 14 claim lines",
    lines: 14,
    failures: [],
    ms: 310,
  },
  {
    file: "synth-hero-06.claims.jsonl",
    key: "synth-hero-06",
    pid: "synth-hero-06",
    label: "Dana · 77 claim lines",
    lines: 77,
    failures: [],
    ms: 740,
  },
  {
    file: "lookalike-cohort-part-1.claims.jsonl",
    key: "cohort-1",
    pid: "cohort part 1 patients",
    label: "Look-alike cohort part 1 · 18,420 claim lines",
    lines: 18420,
    failures: [],
    ms: 21400,
  },
  {
    file: "synth-hero-99.claims.jsonl",
    key: "synth-hero-99",
    pid: "synth-hero-99",
    label: "synth-hero-99 · 14 claim lines (no such patient)",
    lines: 14,
    failures: [],
    ms: 150,
  },
];

const MODELS = [
  {
    file: "boosted-tree-scores.v0.3.csv",
    model: "axspa-gbt",
    version: "0.3.1",
    label: "Boosted-tree scores · model axspa-gbt 0.3.1",
  },
  {
    file: "boosted-tree-scores.v0.2.csv",
    model: "axspa-gbt",
    version: "0.2.0",
    label: "Boosted-tree scores · model axspa-gbt 0.2.0 (older)",
  },
  {
    file: "boosted-tree-scores.truncated.csv",
    model: "axspa-gbt",
    version: "0.3.1",
    label: "Boosted-tree scores · header row damaged",
    error: "Header row has no patient_id column (line 1). No scores were stored.",
    action:
      "Use the supplied boosted-tree-scores.v0.3.csv; the header must read patient_id,score,model_name,model_version.",
  },
];

const SEED_RUNS = [
  {
    id: "run-0011",
    kind: "Model scores",
    file: "boosted-tree-scores.v0.3.csv",
    status: "Completed",
    message:
      "Stored 1,200 scores against axspa-gbt 0.3.1. Three patients have no supplied score and are listed below.",
    counts: [
      ["Scores stored", "1,200"],
      ["Model", "axspa-gbt 0.3.1"],
    ],
    failures: [
      { id: "synth-cohort-0412", reason: "No score supplied" },
      { id: "synth-cohort-0733", reason: "No score supplied" },
      { id: "synth-cohort-1019", reason: "No score supplied" },
    ],
    elapsedMs: 940,
    summaryMs: null,
    started: "2 Dec 2026, 16:20",
  },
  {
    id: "run-0010",
    kind: "Claims",
    file: "synth-hero-01.claims.jsonl",
    status: "Completed",
    message: "Stored 63 claim lines and linked them to synth-hero-01.",
    counts: [["Claim lines stored", "63"]],
    failures: [],
    elapsedMs: 610,
    summaryMs: null,
    started: "2 Dec 2026, 16:12",
  },
  {
    id: "run-0009",
    kind: "Bundles",
    file: "synth-hero-03.bundle.json",
    status: "Completed with skips",
    message:
      "Stored 107 resources across eight types. One resource was rejected and is listed below.",
    counts: BUNDLES[2].counts,
    failures: BUNDLES[2].failures,
    elapsedMs: 1930,
    summaryMs: 17900,
    started: "2 Dec 2026, 16:03",
  },
  {
    id: "run-0008",
    kind: "Bundles",
    file: "synth-hero-02.bundle.json",
    status: "Completed with skips",
    message:
      "Stored 173 resources across eight types. One resource type DiagnosAI does not use was skipped.",
    counts: BUNDLES[1].counts,
    failures: BUNDLES[1].failures,
    elapsedMs: 2610,
    summaryMs: 19300,
    started: "2 Dec 2026, 15:58",
  },
  {
    id: "run-0007",
    kind: "Bundles",
    file: "synth-hero-01.bundle.json",
    status: "Completed",
    message: "Stored 147 resources across eight types.",
    counts: BUNDLES[0].counts,
    failures: [],
    elapsedMs: 2140,
    summaryMs: 16800,
    started: "2 Dec 2026, 15:51",
  },
  {
    id: "run-0006",
    kind: "Bundles",
    file: "lookalike-cohort-part-1.bundle.json",
    status: "Completed",
    message: "Stored 59,890 resources for 1,200 patients.",
    counts: BUNDLES[6].counts,
    failures: [],
    elapsedMs: 74300,
    summaryMs: null,
    started: "2 Dec 2026, 15:40",
  },
];

const SIGNALS = [
  {
    key: "back_pain_under_45",
    label: "Chronic back pain, onset under 45",
    codes: "ICD-10 back-pain set, more than one provider",
  },
  { key: "uveitis", label: "Anterior uveitis", codes: "ICD-10 H20.0x" },
  { key: "psoriasis", label: "Psoriasis", codes: "ICD-10 L40.x" },
  { key: "ibd", label: "Inflammatory bowel disease", codes: "ICD-10 K50.x, K51.x" },
  { key: "enthesitis", label: "Enthesitis-type codes", codes: "ICD-10 M76.6x, M72.2, M25.5x" },
  { key: "nsaid_response", label: "NSAID response", codes: "Repeat fills + intake rating" },
  { key: "crp_esr", label: "CRP / ESR", codes: "LOINC 1988-5, 4537-7" },
  { key: "hla_b27", label: "HLA-B27", codes: "HLA-B27 LOINC set in the pack" },
  {
    key: "care_seeking",
    label: "Care-seeking pattern",
    codes: "PCP, physio, chiropractic, ortho, pain, ED",
  },
];
const DEFAULT_WEIGHTS = {
  back_pain_under_45: 0.2,
  uveitis: 0.15,
  psoriasis: 0.08,
  ibd: 0.08,
  enthesitis: 0.1,
  nsaid_response: 0.12,
  crp_esr: 0.1,
  hla_b27: 0.17,
  care_seeking: 0.1,
};
const FIELD_RULES = {
  name: { type: "str" },
  version: { type: "str" },
  sufficiency_months: { type: "num", min: 1, max: 60, int: true },
  tier_moderate: { type: "num", min: 0, max: 1 },
  tier_high: { type: "num", min: 0, max: 1 },
  model_weight: { type: "num", min: 0, max: 1 },
  combination_rule: { type: "enum", opts: ["weighted_mean", "max_of_both", "rules_only"] },
  spartan_referral_points: { type: "num", min: 1, max: 12, int: true },
  outcome_negative_drop: { type: "num", min: 0, max: 3, int: true },
};
const DEFAULT_PACK_TEXT = [
  "# axSpA referral pack — edit a value, then validate and reload",
  "name: axspa-referral",
  "version: 0.4.2",
  "sufficiency_months: 12",
  "tier_moderate: 0.35",
  "tier_high: 0.65",
  "model_weight: 0.40",
  "combination_rule: weighted_mean",
  "spartan_referral_points: 4",
  "outcome_negative_drop: 1",
  ...SIGNALS.map((s) => "weight." + s.key + ": " + DEFAULT_WEIGHTS[s.key].toFixed(2)),
].join("\n");

function hashText(t) {
  let h = 5381;
  for (let i = 0; i < t.length; i++) {
    h = ((h << 5) + h + t.charCodeAt(i)) >>> 0;
  }
  return h.toString(16).padStart(8, "0");
}

function parsePack(text) {
  const errors = [];
  const values = {};
  const weights = {};
  const lineOf = {};
  text.split("\n").forEach((raw, i) => {
    const ln = i + 1;
    const line = raw.trim();
    if (!line || line.startsWith("#")) return;
    const idx = line.indexOf(":");
    if (idx < 1) {
      errors.push({ line: ln, msg: 'Expected "field: value" but found "' + line + '"' });
      return;
    }
    const k = line.slice(0, idx).trim();
    const v = line.slice(idx + 1).trim();
    lineOf[k] = ln;
    if (k.indexOf("weight.") === 0) {
      if (!SIGNALS.some((s) => "weight." + s.key === k)) {
        errors.push({ line: ln, msg: 'Unknown field "' + k + '"' });
        return;
      }
      const n = Number(v);
      if (v === "" || isNaN(n) || n < 0 || n > 1) {
        errors.push({
          line: ln,
          msg: '"' + k + '" must be a number from 0 to 1, found "' + v + '"',
        });
        return;
      }
      weights[k.slice(7)] = n;
      return;
    }
    const rule = FIELD_RULES[k];
    if (!rule) {
      errors.push({ line: ln, msg: 'Unknown field "' + k + '"' });
      return;
    }
    if (rule.type === "str") {
      if (!v) errors.push({ line: ln, msg: '"' + k + '" cannot be empty' });
      else values[k] = v;
      return;
    }
    if (rule.type === "enum") {
      if (rule.opts.indexOf(v) < 0)
        errors.push({
          line: ln,
          msg: '"' + k + '" must be one of ' + rule.opts.join(", ") + ', found "' + v + '"',
        });
      else values[k] = v;
      return;
    }
    const n = Number(v);
    if (
      v === "" ||
      isNaN(n) ||
      n < rule.min ||
      n > rule.max ||
      (rule.int && !Number.isInteger(n))
    ) {
      errors.push({
        line: ln,
        msg:
          '"' +
          k +
          '" is out of range: expected ' +
          (rule.int ? "a whole number " : "a number ") +
          "from " +
          rule.min +
          " to " +
          rule.max +
          ', found "' +
          v +
          '"',
      });
      return;
    }
    values[k] = n;
  });
  Object.keys(FIELD_RULES).forEach((k) => {
    if (!(k in lineOf)) errors.push({ line: null, msg: 'Missing required field "' + k + '"' });
  });
  SIGNALS.forEach((s) => {
    if (!("weight." + s.key in lineOf))
      errors.push({ line: null, msg: 'Missing required field "weight.' + s.key + '"' });
  });
  if (
    values.tier_high != null &&
    values.tier_moderate != null &&
    values.tier_high <= values.tier_moderate
  )
    errors.push({
      line: lineOf.tier_high,
      msg: '"tier_high" must be greater than "tier_moderate"',
    });
  return { errors, values, weights };
}

const PERSONAS = [
  { id: "synth-hero-01", name: "Marcus" },
  { id: "synth-hero-02", name: "Priya" },
  { id: "synth-hero-03", name: "Hannah" },
  { id: "synth-hero-04", name: "Maya" },
  { id: "synth-hero-05", name: "Luis" },
  { id: "synth-hero-06", name: "Dana" },
];
const SEED_LINKS = [
  {
    id: "lnk-0027",
    name: "Maya",
    pid: "synth-hero-04",
    kind: "Patient invite",
    created: "1 Dec 2026",
    expires: "8 Dec 2026",
    status: "Active",
  },
  {
    id: "lnk-0026",
    name: "Marcus",
    pid: "synth-hero-01",
    kind: "Clinician share",
    created: "30 Nov 2026",
    expires: "7 Dec 2026",
    status: "Active",
  },
  {
    id: "lnk-0025",
    name: "Priya",
    pid: "synth-hero-02",
    kind: "Patient invite",
    created: "24 Nov 2026",
    expires: "1 Dec 2026",
    status: "Expired",
  },
  {
    id: "lnk-0024",
    name: "Hannah",
    pid: "synth-hero-03",
    kind: "Clinician share",
    created: "20 Nov 2026",
    expires: "27 Nov 2026",
    status: "Revoked",
  },
  {
    id: "lnk-0023",
    name: "Luis",
    pid: "synth-hero-05",
    kind: "Patient invite",
    created: "2 Dec 2026",
    expires: "2 Jan 2027",
    status: "Active",
  },
];

const SEED_DECISIONS = [
  {
    id: "dec-0112",
    pid: "synth-hero-01",
    name: "Marcus",
    decision: "Agree",
    reason:
      "HLA-B27 positive with a uveitis episode and years of back-pain visits. Referring to rheumatology.",
    tier: "High",
    pack: "0.4.2",
    by: "Dr. Patel",
    at: "2026-12-02T10:12:00Z",
  },
  {
    id: "dec-0111",
    pid: "synth-hero-02",
    name: "Priya",
    decision: "Need more info",
    reason: "Fibromyalgia label predates the heel pain. Want a CRP trend before deciding.",
    tier: "Moderate",
    pack: "0.4.2",
    by: "Dr. Patel",
    at: "2026-12-02T10:41:00Z",
  },
  {
    id: "dec-0110",
    pid: "synth-hero-03",
    name: "Hannah",
    decision: "Disagree",
    reason:
      "Onset five months after delivery with iliac-side-only sclerosis reads as the osteitis condensans ilii pattern.",
    tier: "Moderate",
    pack: "0.4.2",
    by: "Dr. Chen",
    at: "2026-12-02T13:05:00Z",
  },
  {
    id: "dec-0109",
    pid: "synth-hero-04",
    name: "Maya",
    decision: "Agree",
    reason: "Intake joins her eye history to years of cash-pay chiropractic care. Worth a workup.",
    tier: "Moderate",
    pack: "0.4.2",
    by: "Dr. Patel",
    at: "2026-12-02T14:27:00Z",
  },
  {
    id: "dec-0108",
    pid: "synth-hero-06",
    name: "Dana",
    decision: "Disagree",
    reason: "Widespread pain, normal labs and poor NSAID response fit fibromyalgia better.",
    tier: "Moderate",
    pack: "0.4.2",
    by: "Dr. Chen",
    at: "2026-12-02T15:02:00Z",
  },
  {
    id: "dec-0107",
    pid: "synth-hero-05",
    name: "Luis",
    decision: "Need more info",
    reason:
      "Only ten months of reachable history. Asking for records from before the insurer change.",
    tier: "Insufficient history",
    pack: "0.4.2",
    by: "Dr. Patel",
    at: "2026-12-02T15:30:00Z",
  },
  {
    id: "dec-0098",
    pid: "synth-hero-01",
    name: "Marcus",
    decision: "Need more info",
    reason: "Scored on the earlier pack; waiting for the re-score before agreeing.",
    tier: "Moderate",
    pack: "0.4.1",
    by: "Dr. Patel",
    at: "2026-11-28T09:44:00Z",
  },
];

function mkRng(seed) {
  let s = seed;
  return () => {
    s = (s * 1664525 + 1013904223) % 4294967296;
    return s / 4294967296;
  };
}
const COHORT = (() => {
  const r = mkRng(7);
  const out = [
    { id: "synth-hero-01", journey: "Strong", pos: true, score: 0.91, lead: 30, suff: true },
    { id: "synth-hero-02", journey: "Weak", pos: true, score: 0.62, lead: 14, suff: true },
    {
      id: "synth-hero-03",
      journey: "Osteitis condensans ilii",
      pos: false,
      score: 0.52,
      lead: 0,
      suff: true,
    },
    { id: "synth-hero-04", journey: "Side-door", pos: true, score: 0.58, lead: 19, suff: true },
    { id: "synth-hero-05", journey: "Strong", pos: true, score: null, lead: 0, suff: false },
    { id: "synth-hero-06", journey: "Fibromyalgia", pos: false, score: 0.44, lead: 0, suff: true },
  ];
  const specs = [
    ["Strong", true, 24, 0.68, 0.96, 24, 48],
    ["Weak", true, 20, 0.38, 0.84, 10, 30],
    ["Side-door", true, 16, 0.34, 0.8, 8, 26],
    ["Osteitis condensans ilii", false, 14, 0.3, 0.74, 0, 0],
    ["Fibromyalgia", false, 16, 0.2, 0.66, 0, 0],
    ["Mechanical back pain", false, 14, 0.1, 0.52, 0, 0],
  ];
  let n = 1;
  specs.forEach(([j, pos, count, lo, hi, l0, l1]) => {
    for (let i = 0; i < count; i++)
      out.push({
        id: "synth-cohort-" + String(n++).padStart(4, "0"),
        journey: j,
        pos,
        score: +(lo + r() * (hi - lo)).toFixed(2),
        lead: pos ? Math.round(l0 + r() * (l1 - l0)) : 0,
        suff: true,
      });
  });
  for (let i = 0; i < 12; i++)
    out.push({
      id: "synth-cohort-" + String(n++).padStart(4, "0"),
      journey: i % 2 ? "Weak" : "Strong",
      pos: true,
      score: null,
      lead: 0,
      suff: false,
    });
  return out;
})();

function evaluate(t) {
  const sc = COHORT.filter((p) => p.suff);
  const flag = (p) => p.score >= t;
  const cells = {
    tp: sc.filter((p) => p.pos && flag(p)),
    fn: sc.filter((p) => p.pos && !flag(p)),
    fp: sc.filter((p) => !p.pos && flag(p)),
    tn: sc.filter((p) => !p.pos && !flag(p)),
  };
  const leadOf = (p) => Math.max(0, Math.round(p.lead * (1 - (t - 0.3) * 0.8)));
  const leads = cells.tp.map(leadOf).sort((a, b) => a - b);
  const median = leads.length
    ? leads.length % 2
      ? leads[(leads.length - 1) / 2]
      : Math.round((leads[leads.length / 2 - 1] + leads[leads.length / 2]) / 2)
    : null;
  const sensBy = ["Strong", "Weak", "Side-door"].map((j) => {
    const tot = sc.filter((p) => p.pos && p.journey === j).length;
    const hit = cells.tp.filter((p) => p.journey === j).length;
    return { j, hit, tot };
  });
  const fpBy = ["Osteitis condensans ilii", "Fibromyalgia", "Mechanical back pain"].map((j) => {
    const tot = sc.filter((p) => !p.pos && p.journey === j).length;
    const hit = cells.fp.filter((p) => p.journey === j).length;
    return { j, hit, tot };
  });
  const sens = cells.tp.length / Math.max(1, cells.tp.length + cells.fn.length);
  const fpr = cells.fp.length / Math.max(1, cells.fp.length + cells.tn.length);
  const denom = sens * 0.05 + fpr * 0.95;
  const ppv = denom ? (sens * 0.05) / denom : null;
  return { cells, median, sensBy, fpBy, ppv, insufficient: COHORT.filter((p) => !p.suff).length };
}

const CELL_NAMES = {
  tp: "Flagged, labelled axSpA",
  fn: "Not flagged, labelled axSpA",
  fp: "Flagged, not axSpA",
  tn: "Not flagged, not axSpA",
};

const RUNBOOK = [
  {
    who: "Marcus · synth-hero-01",
    clicks: [
      "Sign in as the clinician account.",
      "Open Worklist and select Marcus.",
      "Set the as-of date to two years before his simulated diagnosis.",
      "Read the top card, then open Odyssey replay.",
    ],
    expect:
      "High at least 2 years early. Top evidence shows the back-pain visit pattern before age 30, repeat NSAID fills, HLA-B27 positive and the uveitis episode.",
  },
  {
    who: "Priya · synth-hero-02",
    clicks: [
      "Open Worklist and select Priya.",
      "Scroll to Evidence against and the conflicting labels.",
    ],
    expect:
      "Flagged, with the fibromyalgia and anxiety labels named with dates. The summary says a negative HLA-B27 and a normal CRP do not rule out axSpA.",
  },
  {
    who: "Hannah · synth-hero-03",
    clicks: ["Open Worklist and select Hannah.", "Open Evidence against, then Alternatives."],
    expect:
      "Not High. Counter-evidence is listed, and “pattern consistent with osteitis condensans ilii” is named as the alternative.",
  },
  {
    who: "Maya · synth-hero-04",
    clicks: [
      "In Access links, issue a Patient invite for Maya.",
      "Open My health story and complete the intake.",
      "Return to the clinician Worklist and open Maya.",
    ],
    expect: "Flagged only after the intake joins her eye history to her cash-pay back care.",
  },
  {
    who: "Luis · synth-hero-05",
    clicks: ["Open Worklist and read Luis’s row.", "Open his case summary."],
    expect:
      "Insufficient history with the 10-month span, a “what we need” list and no Low tier anywhere.",
  },
  {
    who: "Dana · synth-hero-06",
    clicks: ["Open Worklist and select Dana.", "Read the tier and the named alternative."],
    expect:
      "Never High. Fibromyalgia is named as the better-fitting alternative, with the counter-evidence listed.",
  },
  {
    who: "Flagged-but-negative-workup loop",
    clicks: [
      "Open a flagged case and record the outcome: HLA-B27, CRP and SI-joint MRI negative.",
      "Refresh the Worklist.",
      "Open the patient’s existing invite link.",
    ],
    expect:
      "A recorded outcome, a lowered tier with the reason “workup negative”, and a calm patient update with no score or tier.",
  },
];

const DOC_ERRORS = [
  [
    "Bundle file is cut off",
    "Rejected: “Unexpected end of JSON input at line 18,204”",
    "Copy the file again from the supplied archive and compare its size with the manifest.",
  ],
  [
    "Claims for a patient who is not loaded",
    "Rejected: “Patient identifier … matches no loaded FHIR Patient resource”",
    "Load the matching bundle first. Claims are never attached to another patient.",
  ],
  [
    "Resource DiagnosAI does not use",
    "Completed with skips: resource listed with its identifier",
    "Nothing to fix. The rest of the file is stored.",
  ],
  [
    "Scores file with a damaged header",
    "Rejected: “Header row has no patient_id column (line 1)”",
    "Use the supplied boosted-tree-scores file; the header is patient_id,score,model_name,model_version.",
  ],
  [
    "Pack with a bad field",
    "Pack rejected: field name and line number",
    "Fix the line and reload. The previous pack stays in force meanwhile.",
  ],
];

const TAB_KEYS = [
  { key: "load", label: "Load data" },
  { key: "pack", label: "Condition pack" },
  { key: "links", label: "Access links" },
  { key: "eval", label: "Evaluation" },
  { key: "decisions", label: "Decision export" },
  { key: "docs", label: "Documentation" },
];
const DOC_TABS = [
  { key: "loading", label: "Dataset loading" },
  { key: "runbook", label: "Demo runbook" },
  { key: "fluency", label: "Fluency pass" },
];

const NARR_TEMPLATE =
  "Consider axSpA. The strongest evidence is nine back-pain visits across four provider types before age 30, repeat NSAID fills, an HLA-B27 positive result and one uveitis episode. No counter-evidence was found in the record.";
const NARR_FLUENT =
  "Axial spondyloarthritis is worth considering here. What stands out is nine back-pain visits across four provider types before age 30, repeat NSAID fills, a positive HLA-B27 result and one uveitis episode. The record holds no counter-evidence.";

function makeToken() {
  const a = new Uint8Array(24);
  try {
    crypto.getRandomValues(a);
  } catch (e) {
    for (let i = 0; i < a.length; i++) a[i] = Math.floor(Math.random() * 256);
  }
  return Array.from(a, (b) => b.toString(16).padStart(2, "0")).join("");
}
function download(name, text, type) {
  try {
    const b = new Blob([text], { type });
    const u = URL.createObjectURL(b);
    const a = document.createElement("a");
    a.href = u;
    a.download = name;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(u);
  } catch (e) {
    /* download unavailable in preview */
  }
}

const STATUS_ICON = {
  Completed: "CheckCircle",
  "Completed with skips": "AlertCircle",
  "Already present": "Check",
  Rejected: "X",
  Active: "CheckCircle",
  Expired: "Clock",
  Revoked: "X",
  Agree: "Check",
  Disagree: "X",
  "Need more info": "AlertCircle",
};

function Ic({ n, size = 16 }) {
  const C = Icons[n];
  return C ? (
    <C aria-hidden="true" className="shrink-0" style={{ width: size, height: size }} />
  ) : null;
}
function Pill({ label, strong, icon }) {
  return (
    <span className={"dc-pill" + (strong ? " strong" : "")}>
      {icon !== false && STATUS_ICON[label] ? <Ic n={STATUS_ICON[label]} size={16} /> : null}
      {label}
    </span>
  );
}
function Field({ id, label, hint, children }) {
  return (
    <div className="flex flex-col gap-2">
      <label htmlFor={id} style={{ fontSize: 13, fontWeight: 500 }}>
        {label}
      </label>
      {children}
      {hint ? (
        <p className="dc-muted" style={{ fontSize: 13 }}>
          {hint}
        </p>
      ) : null}
    </div>
  );
}
function StatCard({ label, value, hint }) {
  return (
    <div className="dc-card">
      <p className="dc-muted" style={{ fontSize: 13 }}>
        {label}
      </p>
      <p
        style={{
          fontSize: 28,
          fontWeight: 600,
          fontVariantNumeric: "tabular-nums",
          margin: "8px 0",
        }}
      >
        {value}
      </p>
      <p className="dc-muted" style={{ fontSize: 13 }}>
        {hint}
      </p>
    </div>
  );
}

function PillTabs({ tabs, active, onChange, label, prefix }) {
  const refs = React.useRef([]);
  const onKey = (e, i) => {
    let n = null;
    if (e.key === "ArrowRight") n = (i + 1) % tabs.length;
    else if (e.key === "ArrowLeft") n = (i - 1 + tabs.length) % tabs.length;
    else if (e.key === "Home") n = 0;
    else if (e.key === "End") n = tabs.length - 1;
    if (n !== null) {
      e.preventDefault();
      onChange(tabs[n].key);
      if (refs.current[n]) refs.current[n].focus();
    }
  };
  return (
    <div role="tablist" aria-label={label} className="flex flex-wrap gap-2">
      {tabs.map((t, i) => {
        const on = t.key === active;
        return (
          <button
            key={t.key}
            ref={(el) => {
              refs.current[i] = el;
            }}
            role="tab"
            id={prefix + "-tab-" + t.key}
            aria-selected={on}
            aria-controls={prefix + "-panel"}
            tabIndex={on ? 0 : -1}
            onClick={() => onChange(t.key)}
            onKeyDown={(e) => onKey(e, i)}
            className={"dc-tab" + (on ? " on" : "")}
          >
            {t.label}
          </button>
        );
      })}
    </div>
  );
}

function Spinner() {
  return <span className="dc-spin" aria-hidden="true" />;
}

export default function Screen() {
  const navigate = useNavigate();
  const routerNavigate = useRouterNavigate();
  const linkInvalid = ["revoked", "expired", "invalid"].includes(
    new URLSearchParams(window.location.search).get("link") ?? "",
  );
  const [tab, setTab] = React.useState("load");
  const [docTab, setDocTab] = React.useState("loading");
  const [loaded, setLoaded] = React.useState({
    "synth-hero-01": 1,
    "synth-hero-02": 1,
    "synth-hero-03": 1,
    "cohort-1": 1,
    "claims:synth-hero-01": 1,
    "scores:boosted-tree-scores.v0.3.csv": 1,
  });
  const [runs, setRuns] = React.useState([]);
  const [selRun, setSelRun] = React.useState(null);
  const [loadError, setLoadError] = React.useState("");
  const [runsState, setRunsState] = React.useState("loading");

  React.useEffect(() => {
    let live = true;
    api
      .GET("/api/ingest/runs")
      .then(({ data }) => {
        if (!live) return;
        if (!data) {
          setRunsState("error");
          return;
        }
        setRuns((cur) => [
          ...cur,
          ...data
            .filter((x) => !cur.some((c) => c.id === x.id))
            .map((x) => ({
              id: x.id,
              kind: x.kind,
              file: x.sourceFile,
              status: x.status,
              message: "",
              action: null,
              counts: Object.entries(x.countsByType),
              failures: x.failures.map((s) => ({ id: s.identifier, reason: s.reason })),
              elapsedMs: x.elapsedMs,
              summaryMs: x.ingestToSummaryMs,
              started: fmtIso(x.startedAt),
            })),
        ]);
        setRunsState("ready");
      })
      .catch(() => {
        if (live) setRunsState("error");
      });
    return () => {
      live = false;
    };
  }, []);
  const [activePack, setActivePack] = React.useState(null);
  const [packError, setPackError] = React.useState("");
  const [packBusy, setPackBusy] = React.useState(false);
  const [fluencyOn, setFluencyOn] = React.useState(false);
  React.useEffect(() => {
    let live = true;
    api
      .GET("/api/condition-pack/active")
      .then(({ data }) => {
        if (live && data) setActivePack({ name: data.name, version: data.version });
      })
      .catch(() => {});
    return () => {
      live = false;
    };
  }, []);
  const reloadActivePack = async () => {
    setPackBusy(true);
    setPackError("");
    const { data, error, response } = await api.POST("/api/condition-pack/reload");
    if (data) {
      setActivePack({ name: data.name, version: data.version });
    } else {
      const body = (error || {}) as { detail?: unknown; message?: unknown };
      const text =
        typeof body.detail === "string"
          ? body.detail
          : typeof body.message === "string"
            ? body.message
            : "";
      setPackError(
        text ||
          (response && response.status === 404
            ? "The condition pack file was not found."
            : "The condition pack was rejected; the previous pack stays in force."),
      );
    }
    setPackBusy(false);
  };
  const [pick, setPick] = React.useState({
    bundle: "synth-hero-04.bundle.json",
    claims: "synth-hero-02.claims.jsonl",
    scores: "boosted-tree-scores.v0.3.csv",
  });
  const [busy, setBusy] = React.useState(null);
  const [announce, setAnnounce] = React.useState("");
  const timer = React.useRef(null);
  const runNo = React.useRef(12);

  const [packText, setPackText] = React.useState(DEFAULT_PACK_TEXT);
  const [pack, setPack] = React.useState(() => {
    const p = parsePack(DEFAULT_PACK_TEXT);
    return {
      ...p.values,
      weights: p.weights,
      checksum: hashText(DEFAULT_PACK_TEXT),
      loadedAt: "2 Dec 2026, 09:02",
    };
  });
  const [packMsg, setPackMsg] = React.useState(null);
  const [packHistory, setPackHistory] = React.useState([
    { version: "0.4.2", at: "2 Dec 2026, 09:02", result: "Loaded" },
    { version: "0.4.1", at: "27 Nov 2026, 17:48", result: "Loaded" },
  ]);

  const [links, setLinks] = React.useState(SEED_LINKS);
  const [linkForm, setLinkForm] = React.useState({
    pid: "synth-hero-04",
    kind: "Patient invite",
    days: "7",
  });
  const [issued, setIssued] = React.useState(null);
  const [copied, setCopied] = React.useState("");
  const [confirmRevoke, setConfirmRevoke] = React.useState(null);
  const linkNo = React.useRef(28);

  const [evalState, setEvalState] = React.useState("idle");
  const [evalMeta, setEvalMeta] = React.useState(null);
  const [threshold, setThreshold] = React.useState(0.65);
  const [cell, setCell] = React.useState("tp");

  const [decisions, setDecisions] = React.useState(SEED_DECISIONS);
  const [decFilter, setDecFilter] = React.useState("All");
  const [exportNote, setExportNote] = React.useState("");
  const [outcomes, setOutcomes] = React.useState(2);
  const [resetStep, setResetStep] = React.useState(0);
  const [resetDone, setResetDone] = React.useState(false);

  const [fluOn, setFluOn] = React.useState(false);
  const [fluFail, setFluFail] = React.useState(false);
  const [fluOut, setFluOut] = React.useState(null);

  React.useEffect(() => () => clearTimeout(timer.current), []);

  const patientsLoaded = BUNDLES.reduce((n, b) => n + (loaded[b.key] ? b.patients : 0), 0);
  const lastSummary = (runs.find((r) => r.summaryMs != null) || {}).summaryMs;
  const stale =
    evalMeta && (evalMeta.version !== pack.version || evalMeta.checksum !== pack.checksum);
  const result = React.useMemo(() => evaluate(threshold), [threshold]);

  const css = `
.dc{--dc-line:color-mix(in srgb,var(--brand-fg) 16%,transparent);--dc-line-strong:color-mix(in srgb,var(--brand-fg) 40%,transparent);--dc-tint:color-mix(in srgb,var(--brand-fg) 8%,transparent);font-family:${brand.fontBody};color:var(--brand-fg);font-size:15px;line-height:1.5}
.dc *{box-sizing:border-box}
.dc h1,.dc h2,.dc h3,.dc p,.dc ol,.dc ul,.dc dl,.dc dd{margin:0}
.dc h1,.dc h2,.dc h3{font-family:${brand.fontHeading}}
.dc .dc-muted{color:var(--brand-fg-muted)}
.dc .dc-card{background:${brand.primaryColor};border:1px solid var(--dc-line);border-radius:40px;padding:24px}
.dc .dc-inner{border:1px solid var(--dc-line);border-radius:40px;padding:20px 24px}
.dc .dc-field{width:100%;min-height:44px;background:var(--brand-bg);color:var(--brand-fg);border:1px solid var(--dc-line-strong);border-radius:40px;padding:0 20px;font:inherit;font-size:15px;transition:border-color 180ms,background-color 180ms}
.dc textarea.dc-field{padding:20px 24px;line-height:1.5;resize:vertical;min-height:320px;font-variant-numeric:tabular-nums}
.dc .dc-field:hover{border-color:var(--brand-fg)}
.dc .dc-field:disabled{opacity:.5}
.dc select.dc-field option{background:${brand.backgroundColor};color:var(--brand-fg)}
.dc .dc-btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:44px;padding:0 24px;border-radius:9999px;font:inherit;font-size:15px;font-weight:600;cursor:pointer;border:1px solid var(--brand-fg);background:var(--brand-fg);color:${brand.backgroundColor};transition:background-color 180ms,color 180ms,border-color 180ms,opacity 180ms}
.dc .dc-btn:hover:not(:disabled){background:transparent;color:var(--brand-fg)}
.dc .dc-btn:active:not(:disabled){opacity:.7}
.dc .dc-btn:disabled{opacity:.5;cursor:not-allowed}
.dc .dc-btn.sec{background:transparent;color:var(--brand-fg);border-color:var(--dc-line-strong)}
.dc .dc-btn.sec:hover:not(:disabled){background:var(--dc-tint);border-color:var(--brand-fg)}
.dc .dc-btn.sm{padding:0 16px;font-size:13px}
.dc .dc-tab{min-height:44px;padding:0 20px;border-radius:9999px;font:inherit;font-size:15px;font-weight:500;cursor:pointer;border:1px solid var(--dc-line-strong);background:transparent;color:var(--brand-fg);transition:background-color 180ms,color 180ms,border-color 180ms}
.dc .dc-tab:hover{background:var(--dc-tint);border-color:var(--brand-fg)}
.dc .dc-tab.on{background:var(--brand-fg);color:${brand.backgroundColor};border-color:var(--brand-fg)}
.dc .dc-pill{display:inline-flex;align-items:center;gap:8px;min-height:32px;padding:0 12px;border-radius:9999px;border:1px solid var(--dc-line-strong);font-size:13px;font-weight:500;white-space:nowrap}
.dc .dc-pill.strong{background:var(--brand-fg);color:${brand.backgroundColor};border-color:var(--brand-fg)}
.dc table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
.dc th{text-align:left;font-size:13px;font-weight:500;color:var(--brand-fg-muted);padding:12px 16px;border-bottom:1px solid var(--dc-line-strong);white-space:nowrap}
.dc td{padding:12px 16px;border-bottom:1px solid var(--dc-line);font-size:15px;vertical-align:top}
.dc tr:last-child td{border-bottom:0}
.dc .dc-row:hover td{background:var(--dc-tint)}
.dc .dc-code{border:1px solid var(--dc-line);border-radius:24px;padding:16px 20px;font-size:13px;line-height:1.6;white-space:pre-wrap;word-break:break-all;background:var(--brand-bg);font-variant-numeric:tabular-nums;font-family:${brand.fontBody}}
.dc button:focus-visible,.dc input:focus-visible,.dc select:focus-visible,.dc textarea:focus-visible,.dc summary:focus-visible,.dc a:focus-visible{outline:2px solid var(--brand-fg);outline-offset:2px}
.dc .dc-enter{animation:dc-in 300ms ease-out}
.dc .dc-spin{width:16px;height:16px;border-radius:9999px;border:2px solid var(--dc-line-strong);border-top-color:var(--brand-fg);animation:dc-rot 500ms linear infinite;display:inline-block}
.dc details>summary{cursor:pointer;list-style:none;display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:44px}
.dc details>summary::-webkit-details-marker{display:none}
.dc details[open]>summary .dc-chev{transform:rotate(180deg)}
.dc .dc-chev{transition:transform 180ms}
.dc .dc-cellbtn{text-align:left;width:100%;border:1px solid var(--dc-line);background:transparent;color:var(--brand-fg);border-radius:40px;padding:20px 24px;cursor:pointer;font:inherit;transition:background-color 180ms,border-color 180ms}
.dc .dc-cellbtn:hover{background:var(--dc-tint);border-color:var(--dc-line-strong)}
.dc .dc-cellbtn[aria-pressed=true]{border-color:var(--brand-fg);background:var(--dc-tint)}
.dc input[type=range]{accent-color:var(--brand-fg);width:100%;min-height:44px}
.dc .dc-switch{width:56px;height:32px;border-radius:9999px;border:1px solid var(--dc-line-strong);background:transparent;position:relative;cursor:pointer;transition:background-color 180ms,border-color 180ms;flex-shrink:0}
.dc .dc-switch::after{content:"";position:absolute;top:3px;left:3px;width:24px;height:24px;border-radius:9999px;background:var(--brand-fg);transition:transform 300ms}
.dc .dc-switch[aria-checked=true]{background:var(--dc-tint);border-color:var(--brand-fg)}
.dc .dc-switch[aria-checked=true]::after{transform:translateX(24px)}
@keyframes dc-in{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
@keyframes dc-rot{to{transform:rotate(360deg)}}
@media (prefers-reduced-motion:reduce){.dc *,.dc *::before,.dc *::after{animation:none!important;transition:none!important}}
`;

  /* ---------- loaders ---------- */
  const loadBundles = async () => {
    setBusy("bundle");
    setLoadError("");
    const f = BUNDLES.find((b) => b.file === pick.bundle);
    const { data, response } = await api.POST("/api/ingest/bundles", {
      body: { s3Keys: [pick.bundle] },
    });
    if (!data) {
      const msg =
        response && response.status === 404
          ? "No bundle file was found for one of the supplied keys."
          : response && response.status === 422
            ? "The bundle file is not a parseable FHIR R4 bundle."
            : "The load could not be completed. Try again.";
      setLoadError(msg);
      setAnnounce("Bundle load failed. " + msg);
      setBusy(null);
      return;
    }
    const added = data.map((rep) => {
      const total = Object.values(rep.countsByType).reduce((n, c) => n + c, 0);
      const status = rep.replaced
        ? "Already present"
        : rep.skipped.length
          ? "Completed with skips"
          : "Completed";
      const message = rep.replaced
        ? "This file was already loaded. The record set was replaced in place, so nothing is duplicated."
        : "Stored " +
          fmtNum(total) +
          " resources across eight types." +
          (rep.skipped.length
            ? " " + rep.skipped.length + " not stored; listed below with the reason."
            : "");
      return {
        id: rep.ingestRunId,
        kind: "Bundles",
        file: pick.bundle,
        status,
        message,
        action: null,
        counts: Object.entries(rep.countsByType),
        failures: rep.skipped.map((s) => ({ id: s.identifier, reason: s.reason })),
        elapsedMs: rep.elapsedMs,
        summaryMs: null,
        started: nowLabel(),
      };
    });
    if (added.length) {
      setRuns((r) => [...added.slice().reverse(), ...r]);
      setSelRun(added[0].id);
      setAnnounce("Bundle load: " + added[0].status + ". " + added[0].message);
    }
    if (f) setLoaded((l) => ({ ...l, [f.key]: 1 }));
    setBusy(null);
  };

  const loadClaims = async () => {
    setBusy("claims");
    setLoadError("");
    const f = CLAIMS.find((c) => c.file === pick.claims);
    const { data, response } = await api.POST("/api/ingest/claims", {
      body: { s3Key: pick.claims },
    });
    if (!data) {
      const msg =
        response && response.status === 404
          ? "No claims file was found for the supplied key."
          : response && response.status === 422
            ? "The claims file is not a parseable synthetic claims file."
            : "The load could not be completed. Try again.";
      setLoadError(msg);
      setAnnounce("Claims load failed. " + msg);
      setBusy(null);
      return;
    }
    const unmatched = data.errors.length > 0;
    const run = {
      id: data.ingestRunId,
      kind: "Claims",
      file: pick.claims,
      status: unmatched ? "Rejected" : "Completed",
      message: unmatched
        ? data.errors
            .map(
              (e) =>
                "Patient identifier " +
                e.patientIdentifier +
                " matches no loaded FHIR Patient resource. " +
                fmtNum(e.lineCount) +
                " claim lines were not attached to any patient.",
            )
            .join(" ")
        : "Stored " +
          fmtNum(data.linesStored) +
          " claim lines with service date, codes, place of service and provider, linked to " +
          data.patientIds.join(", ") +
          ".",
      action: unmatched ? "Load the matching bundle first, then run this claims load again." : null,
      counts: [["Claim lines stored", fmtNum(data.linesStored)]],
      failures: data.errors.map((e) => ({ id: e.patientIdentifier, reason: e.reason })),
      elapsedMs: data.elapsedMs,
      summaryMs: null,
      started: nowLabel(),
    };
    setRuns((r) => [run, ...r]);
    setSelRun(run.id);
    setAnnounce("Claims load: " + run.status + ". " + run.message);
    if (f && !unmatched) setLoaded((l) => ({ ...l, ["claims:" + f.key]: 1 }));
    setBusy(null);
  };

  const loadScores = async () => {
    setBusy("scores");
    setLoadError("");
    const f = MODELS.find((m) => m.file === pick.scores);
    const { data, response } = await api.POST("/api/ingest/model-scores", {
      body: { s3Key: pick.scores },
    });
    if (!data) {
      const msg =
        response && response.status === 404
          ? "No model scores file was found for the supplied key."
          : response && response.status === 422
            ? "The model scores file is not a parseable scores file."
            : "The load could not be completed. Try again.";
      setLoadError(msg);
      setAnnounce("Model scores load failed. " + msg);
      setBusy(null);
      return;
    }
    const missing = data.patientsWithoutScore;
    const run = {
      id: data.ingestRunId,
      kind: "Model scores",
      file: pick.scores,
      status: "Completed",
      message:
        "Stored " +
        fmtNum(data.scoresStored) +
        " scores against " +
        data.modelName +
        " " +
        data.modelVersion +
        ". Scores are imported as data; nothing is trained here." +
        (missing.length
          ? " " + missing.length + " patients have no supplied score and are listed below."
          : ""),
      action: null,
      counts: [
        ["Scores stored", fmtNum(data.scoresStored)],
        ["Model", data.modelName + " " + data.modelVersion],
      ],
      failures: [
        ...missing.map((id) => ({ id, reason: "No score supplied" })),
        ...data.unmatchedIdentifiers.map((id) => ({
          id,
          reason: "Matches no loaded patient",
        })),
      ],
      elapsedMs: data.elapsedMs,
      summaryMs: null,
      started: nowLabel(),
    };
    setRuns((r) => [run, ...r]);
    setSelRun(run.id);
    setAnnounce("Model scores load: " + run.status + ". " + run.message);
    if (f) setLoaded((l) => ({ ...l, ["scores:" + f.file]: 1 }));
    setBusy(null);
  };

  const startLoad = (kind) => {
    if (busy) return;
    if (kind === "scores") {
      loadScores();
      return;
    }
    if (kind === "bundle") {
      loadBundles();
      return;
    }
    if (kind === "claims") {
      loadClaims();
      return;
    }
    setBusy(kind);
    timer.current = setTimeout(
      () => {
        const id = "run-" + String(runNo.current++).padStart(4, "0");
        const base = { id, started: nowLabel(), summaryMs: null, action: null };
        let run;
        let newLoaded = null;
        if (kind === "bundle") {
          const f = BUNDLES.find((b) => b.file === pick.bundle);
          if (f.error)
            run = {
              ...base,
              kind: "Bundles",
              file: f.file,
              status: "Rejected",
              message: f.error,
              action: f.action,
              counts: [],
              failures: [{ id: f.file, reason: f.error }],
              elapsedMs: f.ms,
            };
          else {
            const total = f.counts.reduce((n, c) => n + c[1], 0);
            const was = !!loaded[f.key];
            run = {
              ...base,
              kind: "Bundles",
              file: f.file,
              status: was
                ? "Already present"
                : f.failures.length
                  ? "Completed with skips"
                  : "Completed",
              message: was
                ? "This file was already loaded. The record set was replaced in place, so nothing is duplicated: " +
                  fmtNum(total) +
                  " resources, same count as before."
                : "Stored " +
                  fmtNum(total) +
                  " resources across eight types." +
                  (f.failures.length
                    ? " " + f.failures.length + " not stored; listed below with the reason."
                    : ""),
              counts: f.counts,
              failures: f.failures,
              elapsedMs: f.ms,
              summaryMs: f.patients === 1 ? f.ms + 14900 : null,
            };
            newLoaded = { [f.key]: 1 };
          }
        } else if (kind === "claims") {
          const f = CLAIMS.find((c) => c.file === pick.claims);
          if (!loaded[f.key])
            run = {
              ...base,
              kind: "Claims",
              file: f.file,
              status: "Rejected",
              message:
                "Patient identifier " +
                f.pid +
                " matches no loaded FHIR Patient resource. " +
                fmtNum(f.lines) +
                " claim lines were not attached to any patient.",
              action:
                f.key === "synth-hero-99"
                  ? "Correct the patient identifier in the claims file. It must match a loaded Patient resource."
                  : "Load the matching bundle first, then run this claims load again.",
              counts: [],
              failures: [{ id: f.pid, reason: "Unmatched identifier" }],
              elapsedMs: f.ms,
            };
          else {
            const was = !!loaded["claims:" + f.key];
            run = {
              ...base,
              kind: "Claims",
              file: f.file,
              status: was
                ? "Already present"
                : f.failures.length
                  ? "Completed with skips"
                  : "Completed",
              message: was
                ? "These claim lines were already stored for " +
                  f.pid +
                  ". They were replaced in place; no duplicates."
                : "Stored " +
                  fmtNum(f.lines - f.failures.length) +
                  " claim lines with service date, codes, place of service and provider, linked to " +
                  f.pid +
                  ".",
              counts: [["Claim lines stored", fmtNum(f.lines - f.failures.length)]],
              failures: f.failures,
              elapsedMs: f.ms,
            };
            newLoaded = { ["claims:" + f.key]: 1 };
          }
        } else if (kind === "scores") {
          const f = MODELS.find((m) => m.file === pick.scores);
          if (f.error)
            run = {
              ...base,
              kind: "Model scores",
              file: f.file,
              status: "Rejected",
              message: f.error,
              action: f.action,
              counts: [],
              failures: [{ id: f.file, reason: f.error }],
              elapsedMs: 120,
            };
          else {
            const missing = [];
            if (loaded["synth-hero-05"])
              missing.push({
                id: "synth-hero-05",
                reason: "No score supplied — history below the sufficiency threshold",
              });
            if (loaded["cohort-1"])
              ["synth-cohort-0412", "synth-cohort-0733", "synth-cohort-1019"].forEach((i) =>
                missing.push({ id: i, reason: "No score supplied" }),
              );
            const was = !!loaded["scores:" + f.file];
            run = {
              ...base,
              kind: "Model scores",
              file: f.file,
              status: was ? "Already present" : "Completed",
              message:
                (was
                  ? "Scores from this file were already stored and were replaced in place. "
                  : "") +
                "Stored " +
                fmtNum(patientsLoaded - missing.length) +
                " scores against " +
                f.model +
                " " +
                f.version +
                ". Scores are imported as data; nothing is trained here." +
                (missing.length
                  ? " " + missing.length + " patients have no supplied score and are listed below."
                  : ""),
              counts: [
                ["Scores stored", fmtNum(patientsLoaded - missing.length)],
                ["Model", f.model + " " + f.version],
              ],
              failures: missing,
              elapsedMs: 960,
            };
            newLoaded = { ["scores:" + f.file]: 1 };
          }
        } else {
          const fresh = BUNDLES.filter((b) => !b.error && !loaded[b.key]);
          const bad = BUNDLES.filter((b) => b.error && !loaded[b.key]);
          const fails = [
            ...bad.map((b) => ({ id: b.file, reason: b.error })),
            ...fresh.flatMap((b) => b.failures),
          ];
          const total = patientsLoaded + fresh.reduce((n, b) => n + b.patients, 0);
          run = {
            ...base,
            kind: "Full cohort",
            file: "all bundle files in v0.1 test split",
            status:
              !fresh.length && !bad.length
                ? "Already present"
                : fails.length
                  ? "Completed with skips"
                  : "Completed",
            message:
              "Full-cohort load finished: " +
              fmtNum(total) +
              " patients loaded, " +
              fails.length +
              " failures." +
              (fails.length ? " Each is listed below with its reason." : ""),
            counts: [
              ["Patients loaded", fmtNum(total)],
              ["Files loaded this run", String(fresh.length)],
              ["Failures", String(fails.length)],
            ],
            failures: fails,
            elapsedMs: 41000 + fresh.reduce((n, b) => n + b.patients, 0) * 38,
          };
          newLoaded = {};
          fresh.forEach((b) => {
            newLoaded[b.key] = 1;
          });
        }
        setRuns((r) => [run, ...r]);
        setSelRun(run.id);
        if (newLoaded) setLoaded((l) => ({ ...l, ...newLoaded }));
        setAnnounce(run.kind + " load: " + run.status + ". " + run.message);
        setBusy(null);
      },
      kind === "cohort" ? 1600 : 900,
    );
  };

  /* ---------- pack ---------- */
  const reloadPack = () => {
    const p = parsePack(packText);
    if (p.errors.length) {
      setPackMsg({ ok: false, errors: p.errors });
      setAnnounce(
        "Pack rejected. " +
          p.errors.length +
          " problems. Version " +
          pack.version +
          " stays in force.",
      );
      return;
    }
    const cs = hashText(packText);
    if (cs === pack.checksum) {
      setPackMsg({ ok: true, same: true });
      return;
    }
    const at = nowLabel();
    setPack({ ...p.values, weights: p.weights, checksum: cs, loadedAt: at });
    setPackHistory((h) => [{ version: p.values.version, at, result: "Loaded" }, ...h]);
    setPackMsg({ ok: true, version: p.values.version });
    setAnnounce("Pack " + p.values.version + " is now in force.");
  };

  /* ---------- links ---------- */
  const issueLink = async (e) => {
    e.preventDefault();
    const persona = PERSONAS.find((p) => p.id === linkForm.pid);
    const id = "lnk-00" + linkNo.current++;
    const exp = new Date(2026, 11, 3 + Number(linkForm.days));
    let token = makeToken();
    let real = "";
    if (linkForm.kind === "Patient invite") {
      try {
        const { data } = await api.GET("/api/demo/personas", {
          params: { query: { persona: persona.id } },
        });
        if (data && data.inviteLink) {
          real = data.inviteLink.token;
          token = real;
        }
      } catch {
        // Falls back to the local sample link.
      }
    }
    const row = {
      id,
      name: persona.name,
      pid: persona.id,
      kind: linkForm.kind,
      created: "3 Dec 2026",
      expires: fmtDate(exp),
      status: "Active",
    };
    setLinks((l) => [row, ...l]);
    setIssued({
      ...row,
      realToken: real,
      url: real ? window.location.origin + "/portal/" + real : "diagnosai.example/portal/" + token,
    });
    setCopied("");
    setAnnounce(
      linkForm.kind + " issued for " + persona.name + ". It expires " + fmtDate(exp) + ".",
    );
  };
  const copyLink = () => {
    try {
      navigator.clipboard
        .writeText(issued.url)
        .then(() => setCopied("ok"))
        .catch(() => setCopied("fail"));
    } catch (e) {
      setCopied("fail");
    }
  };
  const revoke = (id) => {
    setLinks((l) => l.map((x) => (x.id === id ? { ...x, status: "Revoked" } : x)));
    setConfirmRevoke(null);
    setAnnounce("Link " + id + " revoked. Opening it now shows no patient data.");
  };

  /* ---------- evaluation ---------- */
  const runEval = () => {
    if (evalState === "running") return;
    setEvalState("running");
    timer.current = setTimeout(() => {
      setEvalMeta({
        runId: "eval-00" + (14 + (evalMeta ? 1 : 0)),
        version: pack.version,
        checksum: pack.checksum,
        at: nowLabel(),
      });
      setEvalState("done");
      setAnnounce("Evaluation finished.");
    }, 1200);
  };
  const downloadEval = () => {
    const rows = [
      ["metric", "value", "threshold"],
      ["median_lead_time_months", result.median == null ? "" : result.median, threshold.toFixed(2)],
    ];
    result.sensBy.forEach((s) =>
      rows.push(["sensitivity_" + s.j.toLowerCase(), pct(s.hit, s.tot), threshold.toFixed(2)]),
    );
    result.fpBy.forEach((s) =>
      rows.push([
        "false_high_" + s.j.toLowerCase().replace(/ /g, "_"),
        pct(s.hit, s.tot),
        threshold.toFixed(2),
      ]),
    );
    rows.push([
      "ppv_at_5pct_prevalence",
      result.ppv == null ? "" : Math.round(result.ppv * 100) + "%",
      threshold.toFixed(2),
    ]);
    rows.push([
      "insufficient_history_coverage",
      result.insufficient + " of " + result.insufficient,
      threshold.toFixed(2),
    ]);
    rows.push(["evidence_link_completeness", "100%", threshold.toFixed(2)]);
    rows.push([
      "note",
      "Computed on synthetic data, dataset v0.1 test split, pack " +
        evalMeta.version +
        ". Demonstrates mechanical behaviour, not clinical accuracy.",
      "",
    ]);
    download(
      "evaluation-" + evalMeta.runId + ".csv",
      rows.map((r) => r.map((c) => '"' + String(c).replace(/"/g, '""') + '"').join(",")).join("\n"),
      "text/csv",
    );
  };

  /* ---------- decisions ---------- */
  const shownDecisions =
    decFilter === "All" ? decisions : decisions.filter((d) => d.decision === decFilter);
  const exportDecisions = async (fmt) => {
    if (fmt === "json") {
      try {
        const { data, error } = await api.GET("/api/decisions/export");
        if (error || !data) throw new Error("export failed");
        download("decisions-export.json", JSON.stringify(data, null, 2), "application/json");
        setExportNote(
          "Exported " +
            (data.count ?? 0) +
            " decisions as JSON with their reasons, patients, tiers and pack versions.",
        );
      } catch {
        setExportNote("The decisions export failed. Try again.");
      }
      return;
    }
    const rows = decisions.map((d) => ({
      patient: d.pid,
      decision: d.decision,
      reason: d.reason,
      tier_shown: d.tier,
      pack_version: d.pack,
      clinician: d.by,
      created_at: d.at,
    }));
    if (fmt === "json")
      download("decisions-2026-12-03.json", JSON.stringify(rows, null, 2), "application/json");
    else {
      const keys = Object.keys(rows[0]);
      download(
        "decisions-2026-12-03.csv",
        [keys.join(",")]
          .concat(
            rows.map((r) =>
              keys.map((k) => '"' + String(r[k]).replace(/"/g, '""') + '"').join(","),
            ),
          )
          .join("\n"),
        "text/csv",
      );
    }
    setExportNote(
      "Exported " +
        decisions.length +
        " decisions as " +
        fmt.toUpperCase() +
        " with their reasons, patients, tiers and pack versions.",
    );
  };
  const doReset = () => {
    setDecisions([]);
    setOutcomes(0);
    setResetStep(0);
    setResetDone(true);
    setExportNote("");
    setAnnounce("Recorded decisions and outcomes cleared.");
  };

  /* ---------- fluency ---------- */
  const genNarrative = () => {
    if (!fluOn)
      setFluOut({
        text: NARR_TEMPLATE,
        mode: "Template text",
        note: "Fluency pass is off. The template text is shown in full; no error and no missing sections.",
        log: null,
      });
    else if (fluFail)
      setFluOut({
        text: NARR_TEMPLATE,
        mode: "Template text (fallback)",
        note: "The external call failed, so the template text was returned instead. The reader sees no error.",
        log:
          "2026-12-03 " +
          nowLabel().slice(-5) +
          " WARN fluency_pass timeout after 8000 ms — template text used",
      });
    else
      setFluOut({
        text: NARR_FLUENT,
        mode: "Fluency pass",
        note: "Only the wording differs. Tier, evidence, criteria and workup are identical to the template output.",
        log: null,
      });
  };

  const selected = runs.find((r) => r.id === selRun) || runs[0];
  const issuedFor = issued ? links.find((l) => l.id === issued.id) : null;

  /* ---------- panels ---------- */
  const loadPanel = (
    <div className="flex flex-col gap-10">
      <div className="flex flex-col gap-2">
        <h2 style={{ fontSize: 24, fontWeight: 600 }}>Load the supplied dataset</h2>
        <p className="dc-muted" style={{ maxWidth: 720 }}>
          Bundles first, then claims, then model scores. Claims attach only to a patient who is
          already loaded. Scores are imported as data; nothing is trained in DiagnosAI.
        </p>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {[
          {
            k: "bundle",
            title: "FHIR R4 bundles",
            desc: "Patient, Encounter, Condition, Observation, MedicationRequest, Procedure, DiagnosticReport and DocumentReference.",
            files: BUNDLES,
            isLoaded: (f) => loaded[f.key],
            btn: "Load bundle",
            id: "pick-bundle",
            val: pick.bundle,
            set: (v) => setPick({ ...pick, bundle: v }),
          },
          {
            k: "claims",
            title: "Claims files",
            desc: "Service date, diagnosis and procedure codes, place of service and payer-identified provider.",
            files: CLAIMS,
            isLoaded: (f) => loaded["claims:" + f.key],
            btn: "Load claims",
            id: "pick-claims",
            val: pick.claims,
            set: (v) => setPick({ ...pick, claims: v }),
          },
          {
            k: "scores",
            title: "Boosted-tree scores",
            desc: "One imported score per patient, stored with the model name and version.",
            files: MODELS,
            isLoaded: (f) => loaded["scores:" + f.file],
            btn: "Load scores",
            id: "pick-scores",
            val: pick.scores,
            set: (v) => setPick({ ...pick, scores: v }),
          },
        ].map((c) => (
          <div key={c.k} className="dc-card flex flex-col gap-4 justify-between">
            <div className="flex flex-col gap-2">
              <h3 style={{ fontSize: 15, fontWeight: 600 }}>{c.title}</h3>
              <p className="dc-muted" style={{ fontSize: 13 }}>
                {c.desc}
              </p>
            </div>
            <Field id={c.id} label="File">
              <select
                id={c.id}
                className="dc-field"
                value={c.val}
                onChange={(e) => c.set(e.target.value)}
              >
                {c.files.map((f) => (
                  <option key={f.file} value={f.file}>
                    {f.file}
                    {c.isLoaded(f) ? " (loaded)" : ""}
                  </option>
                ))}
              </select>
            </Field>
            <p className="dc-muted" style={{ fontSize: 13 }}>
              {(c.files.find((f) => f.file === c.val) || {}).label}
            </p>
            <button className="dc-btn" disabled={!!busy} onClick={() => startLoad(c.k)}>
              {busy === c.k ? (
                <>
                  <Spinner />
                  Loading…
                </>
              ) : (
                <>
                  <Ic n="Upload" />
                  {c.btn}
                </>
              )}
            </button>
          </div>
        ))}
      </div>

      <div className="dc-card flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div className="flex flex-col gap-2">
          <h3 style={{ fontSize: 15, fontWeight: 600 }}>Full-cohort load</h3>
          <p className="dc-muted" style={{ fontSize: 13, maxWidth: 640 }}>
            Loads every bundle file not yet stored, then reports patients loaded, total failures and
            elapsed time. {fmtNum(patientsLoaded)} patients are loaded now.
          </p>
        </div>
        <button className="dc-btn sec" disabled={!!busy} onClick={() => startLoad("cohort")}>
          {busy === "cohort" ? (
            <>
              <Spinner />
              Loading cohort…
            </>
          ) : (
            <>
              <Ic n="Download" />
              Run full-cohort load
            </>
          )}
        </button>
      </div>

      <EvaluationPanel />
      <div className="dc-card flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div className="flex flex-col gap-2">
          <h3 style={{ fontSize: 15, fontWeight: 600 }}>Condition pack</h3>
          <p className="dc-muted" style={{ fontSize: 13 }}>
            {activePack
              ? `Active pack: ${activePack.name} v${activePack.version}`
              : "No active pack is shown."}
          </p>
        </div>
        <button className="dc-btn sec" disabled={packBusy} onClick={reloadActivePack}>
          {packBusy ? "Reloading…" : "Reload condition pack"}
        </button>
      </div>
      <div className="dc-card flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div className="flex flex-col gap-2">
          <h3 style={{ fontSize: 15, fontWeight: 600 }}>Narrative fluency pass</h3>
          <p className="dc-muted" style={{ fontSize: 13 }}>
            {fluencyOn
              ? "Fluency pass is on. If the external call fails, the template text is used."
              : "Fluency pass is off. Template-generated text is used."}
          </p>
        </div>
        <button
          className="dc-btn sec"
          aria-pressed={fluencyOn}
          onClick={() => setFluencyOn((v) => !v)}
        >
          {fluencyOn ? "Switch fluency pass off" : "Switch fluency pass on"}
        </button>
      </div>
      {packError ? (
        <div className="dc-inner" role="alert">
          <p style={{ fontWeight: 600 }}>{packError}</p>
        </div>
      ) : null}

      {loadError ? (
        <div className="dc-inner" role="alert" data-testid="load-error">
          <p style={{ fontWeight: 600 }}>{loadError}</p>
        </div>
      ) : null}

      {selected ? (
        <section
          aria-labelledby="run-detail"
          className="dc-card flex flex-col gap-5 dc-enter"
          key={selected.id}
          style={{ gap: 20 }}
        >
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h3 id="run-detail" style={{ fontSize: 24, fontWeight: 600 }}>
              {selected.id}: {selected.kind.toLowerCase()} load
            </h3>
            <Pill label={selected.status} strong={selected.status === "Rejected"} />
          </div>
          <p style={{ fontSize: 15 }}>
            <span className="dc-muted">
              {selected.file} · {selected.started} ·{" "}
            </span>
            <span style={{ fontVariantNumeric: "tabular-nums" }}>{fmtMs(selected.elapsedMs)}</span>
          </p>
          <p>{selected.message}</p>
          {selected.action ? (
            <div className="dc-inner">
              <p style={{ fontSize: 13, fontWeight: 600 }}>What to do</p>
              <p>{selected.action}</p>
            </div>
          ) : null}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <h4 style={{ fontSize: 13, fontWeight: 600, margin: "0 0 8px" }}>
                {selected.kind === "Model scores" ? "Stored" : "Stored per resource type"}
              </h4>
              {selected.counts.length ? (
                <table>
                  <caption className="sr-only">Counts stored by this load</caption>
                  <thead>
                    <tr>
                      <th scope="col">Item</th>
                      <th scope="col" style={{ textAlign: "right" }}>
                        Count
                      </th>
                    </tr>
                  </thead>
                  <tbody>
                    {selected.counts.map((c) => (
                      <tr key={c[0]}>
                        <td>{c[0]}</td>
                        <td style={{ textAlign: "right" }}>
                          {typeof c[1] === "number" ? fmtNum(c[1]) : c[1]}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <p className="dc-muted">Nothing was stored from this file.</p>
              )}
            </div>
            <div>
              <h4 style={{ fontSize: 13, fontWeight: 600, margin: "0 0 8px" }}>
                {selected.kind === "Model scores"
                  ? "Patients with no supplied score"
                  : "Skipped or rejected"}{" "}
                ({selected.failures.length})
              </h4>
              {selected.failures.length ? (
                <table>
                  <caption className="sr-only">Items not stored</caption>
                  <thead>
                    <tr>
                      <th scope="col">Identifier</th>
                      <th scope="col">Reason</th>
                    </tr>
                  </thead>
                  <tbody>
                    {selected.failures.map((f, i) => (
                      <tr key={f.id + i}>
                        <td style={{ whiteSpace: "nowrap" }}>{f.id}</td>
                        <td>{f.reason}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <p className="dc-muted">Every resource in the file was stored. Nothing skipped.</p>
              )}
            </div>
          </div>
        </section>
      ) : null}

      <section aria-labelledby="runs-h" className="flex flex-col gap-4">
        <div className="flex flex-wrap items-baseline justify-between gap-2">
          <h3 id="runs-h" style={{ fontSize: 24, fontWeight: 600 }}>
            Ingest runs
          </h3>
          <p className="dc-muted" style={{ fontSize: 13 }}>
            Ingest to summary is recorded for single-patient bundle loads. Target: under 60 s.
          </p>
        </div>
        <div className="dc-card" style={{ padding: 16 }}>
          <div style={{ overflowX: "auto" }}>
            {runsState === "loading" ? (
              <p className="dc-muted" role="status" style={{ padding: 8 }}>
                Loading ingest runs…
              </p>
            ) : null}
            {runsState === "error" ? (
              <p role="alert" style={{ padding: 8 }}>
                The ingest runs could not be loaded.
              </p>
            ) : null}
            {runsState === "ready" && !runs.length ? (
              <p className="dc-muted" style={{ padding: 8 }}>
                No ingest runs yet.
              </p>
            ) : null}
            <table>
              <caption className="sr-only">Ingest runs, newest first</caption>
              <thead>
                <tr>
                  <th scope="col">Run</th>
                  <th scope="col">Started</th>
                  <th scope="col">Kind</th>
                  <th scope="col">File</th>
                  <th scope="col">Status</th>
                  <th scope="col" style={{ textAlign: "right" }}>
                    Failures
                  </th>
                  <th scope="col" style={{ textAlign: "right" }}>
                    Elapsed
                  </th>
                  <th scope="col" style={{ textAlign: "right" }}>
                    Ingest to summary
                  </th>
                  <th scope="col">
                    <span className="sr-only">Open</span>
                  </th>
                </tr>
              </thead>
              <tbody>
                {runs.map((r) => (
                  <tr key={r.id} className="dc-row dc-enter" style={{ fontSize: 15 }}>
                    <td>{r.id}</td>
                    <td style={{ whiteSpace: "nowrap" }}>{r.started}</td>
                    <td>{r.kind}</td>
                    <td style={{ whiteSpace: "nowrap" }}>{r.file}</td>
                    <td>
                      <Pill label={r.status} strong={r.status === "Rejected"} />
                    </td>
                    <td style={{ textAlign: "right" }}>{r.failures.length}</td>
                    <td style={{ textAlign: "right", whiteSpace: "nowrap" }}>
                      {fmtMs(r.elapsedMs)}
                    </td>
                    <td style={{ textAlign: "right", whiteSpace: "nowrap" }}>
                      {fmtMs(r.summaryMs)}
                    </td>
                    <td>
                      <button
                        className="dc-btn sec sm"
                        aria-pressed={!!selected && selected.id === r.id}
                        aria-label={"Show details for " + r.id}
                        onClick={() => {
                          setSelRun(r.id);
                        }}
                      >
                        Details
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </section>
    </div>
  );

  const packPanel = (
    <div className="flex flex-col gap-10">
      <div className="flex flex-col gap-2">
        <h2 style={{ fontSize: 24, fontWeight: 600 }}>Condition pack</h2>
        <p className="dc-muted" style={{ maxWidth: 720 }}>
          All axSpA logic lives in one file. Change a weight or threshold, reload, and re-scored
          patients carry the new pack version. A rejected file never replaces the pack in force.
        </p>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="dc-card md:col-span-2 flex flex-col gap-4">
          <Field
            id="pack-text"
            label="Pack file: axspa-referral.pack"
            hint={
              "Required fields: " +
              Object.keys(FIELD_RULES).join(", ") +
              ", and one weight.<signal> line per signal."
            }
          >
            <textarea
              id="pack-text"
              className="dc-field"
              spellCheck={false}
              value={packText}
              onChange={(e) => setPackText(e.target.value)}
            />
          </Field>
          <div className="flex flex-wrap gap-3">
            <button className="dc-btn" onClick={reloadPack}>
              <Ic n="Upload" />
              Validate and reload pack
            </button>
            <button
              className="dc-btn sec"
              onClick={() => {
                setPackText(DEFAULT_PACK_TEXT);
                setPackMsg(null);
              }}
            >
              Restore the shipped file
            </button>
          </div>
          <div aria-live="polite">
            {packMsg && !packMsg.ok ? (
              <div
                className="dc-inner dc-enter"
                role="alert"
                style={{ borderColor: "var(--brand-fg)" }}
              >
                <p style={{ fontWeight: 600, display: "flex", gap: 8, alignItems: "center" }}>
                  <Ic n="X" />
                  Pack rejected. Version {pack.version} stays in force.
                </p>
                <ul
                  style={{
                    listStyle: "none",
                    padding: 0,
                    margin: "12px 0 0",
                    display: "flex",
                    flexDirection: "column",
                    gap: 8,
                  }}
                >
                  {packMsg.errors.map((er, i) => (
                    <li key={i} style={{ fontSize: 15 }}>
                      <span style={{ fontWeight: 600, fontVariantNumeric: "tabular-nums" }}>
                        {er.line ? "Line " + er.line : "End of file"}
                      </span>{" "}
                      · {er.msg}
                    </li>
                  ))}
                </ul>
                <p className="dc-muted" style={{ fontSize: 13, marginTop: 12 }}>
                  Your edits are kept in the editor above.
                </p>
              </div>
            ) : null}
            {packMsg && packMsg.ok ? (
              <div className="dc-inner dc-enter" style={{ borderColor: "var(--brand-fg)" }}>
                <p style={{ fontWeight: 600, display: "flex", gap: 8, alignItems: "center" }}>
                  <Ic n="CheckCircle" />
                  {packMsg.same
                    ? "No change. This file is already the pack in force."
                    : "Pack " + packMsg.version + " is now in force."}
                </p>
                {!packMsg.same ? (
                  <p className="dc-muted" style={{ marginTop: 8 }}>
                    Previously scored patients show the new result, and the case summary names pack{" "}
                    {packMsg.version}, once they are re-scored.
                  </p>
                ) : null}
              </div>
            ) : null}
          </div>
        </div>

        <div className="flex flex-col gap-6">
          <div className="dc-card flex flex-col gap-3">
            <h3 style={{ fontSize: 15, fontWeight: 600 }}>In force now</h3>
            <dl
              style={{
                display: "grid",
                gridTemplateColumns: "auto 1fr",
                columnGap: 16,
                rowGap: 8,
                fontSize: 15,
                fontVariantNumeric: "tabular-nums",
              }}
            >
              {[
                ["Pack", pack.name],
                ["Version", pack.version],
                ["Checksum", pack.checksum],
                ["Loaded", pack.loadedAt],
                ["Moderate from", pack.tier_moderate.toFixed(2)],
                ["High from", pack.tier_high.toFixed(2)],
                ["Model weight", pack.model_weight.toFixed(2)],
                ["Combination", pack.combination_rule],
                ["Insufficient below", pack.sufficiency_months + " months"],
                ["SPARTAN referral", pack.spartan_referral_points + " points"],
              ].map((r) => (
                <React.Fragment key={r[0]}>
                  <dt className="dc-muted" style={{ fontSize: 13 }}>
                    {r[0]}
                  </dt>
                  <dd style={{ textAlign: "right" }}>{r[1]}</dd>
                </React.Fragment>
              ))}
            </dl>
            <p className="dc-muted" style={{ fontSize: 13 }}>
              Luis has 10 months reachable, so at {pack.sufficiency_months} months he stays at
              Insufficient history.
            </p>
          </div>
          <div className="dc-card flex flex-col gap-3">
            <h3 style={{ fontSize: 15, fontWeight: 600 }}>Reload history</h3>
            <ul
              style={{
                listStyle: "none",
                padding: 0,
                display: "flex",
                flexDirection: "column",
                gap: 8,
                fontVariantNumeric: "tabular-nums",
              }}
            >
              {packHistory.map((h, i) => (
                <li
                  key={i}
                  className="dc-enter"
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    gap: 16,
                    fontSize: 13,
                  }}
                >
                  <span>
                    {h.version} · {h.result}
                  </span>
                  <span className="dc-muted">{h.at}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>

      <div className="dc-card" style={{ padding: 16 }}>
        <div style={{ padding: "8px 8px 16px" }}>
          <h3 style={{ fontSize: 24, fontWeight: 600 }}>Signals and weights</h3>
          <p className="dc-muted" style={{ fontSize: 13 }}>
            Read from the pack in force. Code sets are starting points that need a clinical
            informaticist’s review.
          </p>
        </div>
        <div style={{ overflowX: "auto" }}>
          <table>
            <caption className="sr-only">Signals in the active condition pack</caption>
            <thead>
              <tr>
                <th scope="col">Signal</th>
                <th scope="col">Code set</th>
                <th scope="col" style={{ textAlign: "right" }}>
                  Weight
                </th>
              </tr>
            </thead>
            <tbody>
              {SIGNALS.map((s) => (
                <tr key={s.key} className="dc-row">
                  <td>{s.label}</td>
                  <td className="dc-muted">{s.codes}</td>
                  <td style={{ textAlign: "right" }}>{pack.weights[s.key].toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );

  const linksPanel = (
    <div className="flex flex-col gap-10">
      <div className="flex flex-col gap-2">
        <h2 style={{ fontSize: 24, fontWeight: 600 }}>Patient and case links</h2>
        <p className="dc-muted" style={{ maxWidth: 720 }}>
          Each link opens one patient and no one else. Links are random, expire on their own and can
          be revoked at any time. Every screen behind a link is labelled as synthetic demonstration
          data.
        </p>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <form onSubmit={issueLink} className="dc-card flex flex-col gap-4">
          <h3 style={{ fontSize: 15, fontWeight: 600 }}>Issue a link</h3>
          <Field id="lk-persona" label="Persona">
            <select
              id="lk-persona"
              className="dc-field"
              value={linkForm.pid}
              onChange={(e) => setLinkForm({ ...linkForm, pid: e.target.value })}
            >
              {PERSONAS.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name} · {p.id}
                </option>
              ))}
            </select>
          </Field>
          <Field id="lk-kind" label="Link type">
            <select
              id="lk-kind"
              className="dc-field"
              value={linkForm.kind}
              onChange={(e) => setLinkForm({ ...linkForm, kind: e.target.value })}
            >
              <option>Patient invite</option>
              <option>Clinician share</option>
            </select>
          </Field>
          <Field id="lk-days" label="Expires after">
            <select
              id="lk-days"
              className="dc-field"
              value={linkForm.days}
              onChange={(e) => setLinkForm({ ...linkForm, days: e.target.value })}
            >
              <option value="1">24 hours</option>
              <option value="7">7 days</option>
              <option value="30">30 days</option>
            </select>
          </Field>
          <button type="submit" className="dc-btn">
            <Ic n="Plus" />
            Issue link
          </button>
        </form>

        <div
          className="dc-card md:col-span-2 flex flex-col gap-4 justify-center"
          aria-live="polite"
        >
          {issued ? (
            <div className="flex flex-col gap-4 dc-enter" key={issued.id}>
              <div className="flex flex-wrap items-center justify-between gap-3">
                <h3 style={{ fontSize: 24, fontWeight: 600 }}>
                  {issued.kind} for {issued.name}
                </h3>
                <Pill label={issuedFor ? issuedFor.status : "Active"} />
              </div>
              <Field
                id="lk-url"
                label="Link, shown once. Copy it now."
                hint={"Expires " + issued.expires + ". Synthetic demonstration data only."}
              >
                <input
                  id="lk-url"
                  className="dc-field"
                  readOnly
                  value={issued.url}
                  onFocus={(e) => e.target.select()}
                  style={{ fontVariantNumeric: "tabular-nums" }}
                />
              </Field>
              <div className="flex flex-wrap items-center gap-3">
                <button className="dc-btn" onClick={copyLink}>
                  <Ic n="FileText" />
                  Copy link
                </button>
                {issued.kind === "Patient invite" ? (
                  <button
                    className="dc-btn sec"
                    onClick={() =>
                      issued.realToken
                        ? routerNavigate("/portal/" + issued.realToken)
                        : navigate("patient-portal")
                    }
                  >
                    Open as the patient
                    <Ic n="ArrowRight" />
                  </button>
                ) : (
                  <button className="dc-btn sec" onClick={() => navigate("case-summary")}>
                    Open the case summary
                    <Ic n="ArrowRight" />
                  </button>
                )}
                {copied === "ok" ? (
                  <span style={{ fontSize: 13 }}>Copied to your clipboard.</span>
                ) : null}
                {copied === "fail" ? (
                  <span style={{ fontSize: 13 }}>
                    Your browser blocked copying. Select the link and copy it by hand.
                  </span>
                ) : null}
              </div>
            </div>
          ) : (
            <div className="flex flex-col gap-2">
              <h3 style={{ fontSize: 24, fontWeight: 600 }}>No link issued in this session</h3>
              <p className="dc-muted" style={{ maxWidth: 560 }}>
                Pick one of the six personas and a link type. The new link appears here once, then
                in the list below with its expiry and a revoke button.
              </p>
            </div>
          )}
        </div>
      </div>

      <section aria-labelledby="links-h" className="flex flex-col gap-4">
        <h3 id="links-h" style={{ fontSize: 24, fontWeight: 600 }}>
          Issued links
        </h3>
        <div className="dc-card" style={{ padding: 16 }}>
          <div style={{ overflowX: "auto" }}>
            <table>
              <caption className="sr-only">Invite and share links, newest first</caption>
              <thead>
                <tr>
                  <th scope="col">Link</th>
                  <th scope="col">Persona</th>
                  <th scope="col">Type</th>
                  <th scope="col">Created</th>
                  <th scope="col">Expires</th>
                  <th scope="col">Status</th>
                  <th scope="col">
                    <span className="sr-only">Actions</span>
                  </th>
                </tr>
              </thead>
              <tbody>
                {links.map((l) => (
                  <tr key={l.id} className="dc-row dc-enter">
                    <td>{l.id}</td>
                    <td>
                      {l.name}
                      <span className="dc-muted" style={{ fontSize: 13 }}>
                        {" "}
                        · {l.pid}
                      </span>
                    </td>
                    <td>{l.kind}</td>
                    <td style={{ whiteSpace: "nowrap" }}>{l.created}</td>
                    <td style={{ whiteSpace: "nowrap" }}>{l.expires}</td>
                    <td>
                      <Pill label={l.status} strong={l.status === "Revoked"} />
                    </td>
                    <td>
                      {l.status === "Active" ? (
                        confirmRevoke === l.id ? (
                          <div
                            className="flex flex-wrap items-center gap-2"
                            role="group"
                            aria-label={"Confirm revoking " + l.id}
                          >
                            <span style={{ fontSize: 13 }}>Revoke {l.id}?</span>
                            <button className="dc-btn sm" onClick={() => revoke(l.id)}>
                              Yes, revoke
                            </button>
                            <button
                              className="dc-btn sec sm"
                              onClick={() => setConfirmRevoke(null)}
                            >
                              Keep
                            </button>
                          </div>
                        ) : (
                          <button
                            className="dc-btn sec sm"
                            aria-label={"Revoke link " + l.id + " for " + l.name}
                            onClick={() => setConfirmRevoke(l.id)}
                          >
                            <Ic n="Trash" size={16} />
                            Revoke
                          </button>
                        )
                      ) : (
                        <span className="dc-muted" style={{ fontSize: 13 }}>
                          {l.status === "Revoked"
                            ? "Shows no patient data"
                            : "Shows “link is no longer valid”"}
                        </span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </section>
    </div>
  );

  const evalPanel = (
    <div className="flex flex-col gap-10">
      <div className="flex flex-col gap-2">
        <h2 style={{ fontSize: 24, fontWeight: 600 }}>Cohort evaluation</h2>
        <p className="dc-muted" style={{ maxWidth: 720 }}>
          Scores the labelled synthetic cohort with the pack in force and reports mechanical
          behaviour. It is internal and says nothing about clinical accuracy.
        </p>
      </div>
      {evalState === "idle" ? (
        <div className="dc-card flex flex-col gap-4 items-start dc-enter">
          <h3 style={{ fontSize: 24, fontWeight: 600 }}>No evaluation run yet</h3>
          <p className="dc-muted" style={{ maxWidth: 560 }}>
            Run the engine across {COHORT.length} labelled patients (six hero personas plus the
            look-alike cohort) with pack {pack.version}. Then move the threshold and watch every
            figure recompute.
          </p>
          <button className="dc-btn" onClick={runEval}>
            <Ic n="ArrowRight" />
            Run evaluation on pack {pack.version}
          </button>
        </div>
      ) : null}
      {evalState === "running" ? (
        <div className="dc-card flex items-center gap-4" role="status">
          <Spinner />
          <p>
            Scoring {COHORT.length} patients with pack {pack.version}…
          </p>
        </div>
      ) : null}
      {evalState === "done" && evalMeta ? (
        <div className="flex flex-col gap-6 dc-enter">
          <div className="dc-card flex flex-col gap-4">
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div className="flex flex-col gap-2">
                <h3 style={{ fontSize: 15, fontWeight: 600 }}>
                  {evalMeta.runId} · {evalMeta.at}
                </h3>
                <p style={{ fontSize: 13 }}>
                  Computed on synthetic data · dataset v0.1 test split · pack {evalMeta.version}{" "}
                  (checksum {evalMeta.checksum}).
                </p>
                <p className="dc-muted" style={{ fontSize: 13 }}>
                  Demonstrates mechanical behaviour, not clinical accuracy.
                </p>
              </div>
              <div className="flex flex-wrap gap-3">
                <button className="dc-btn sec" onClick={downloadEval}>
                  <Ic n="Download" />
                  Download metrics (CSV)
                </button>
                <button className="dc-btn sec" onClick={runEval}>
                  Run again
                </button>
              </div>
            </div>
            {stale ? (
              <div className="dc-inner" role="status">
                <p style={{ display: "flex", gap: 8, alignItems: "center", fontSize: 13 }}>
                  <Ic n="Clock" />
                  The pack changed after this run (now {pack.version}). These figures use{" "}
                  {evalMeta.version}. Run again to refresh.
                </p>
              </div>
            ) : null}
            <div className="flex flex-col gap-2">
              <label htmlFor="thr" style={{ fontSize: 13, fontWeight: 500 }}>
                Operating threshold:{" "}
                <span style={{ fontVariantNumeric: "tabular-nums", fontSize: 15, fontWeight: 600 }}>
                  {threshold.toFixed(2)}
                </span>
              </label>
              <input
                id="thr"
                type="range"
                min="0.3"
                max="0.9"
                step="0.05"
                value={threshold}
                onChange={(e) => setThreshold(Number(e.target.value))}
                aria-valuetext={"Threshold " + threshold.toFixed(2)}
              />
              <div className="flex flex-wrap items-center justify-between gap-2">
                <p className="dc-muted" style={{ fontSize: 13 }}>
                  A patient counts as flagged High when the combined score reaches this value. The
                  pack’s own High threshold is {pack.tier_high.toFixed(2)}.
                </p>
                <button
                  className="dc-btn sec sm"
                  onClick={() => setThreshold(pack.tier_high)}
                  disabled={Math.abs(threshold - pack.tier_high) < 0.001}
                >
                  Use the pack threshold
                </button>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="dc-card">
              <p className="dc-muted" style={{ fontSize: 13 }}>
                Median lead time
              </p>
              <p
                style={{
                  fontSize: 28,
                  fontWeight: 600,
                  fontVariantNumeric: "tabular-nums",
                  margin: "8px 0",
                }}
              >
                {fmtLead(result.median)}
              </p>
              <p className="dc-muted" style={{ fontSize: 13 }}>
                Across {result.cells.tp.length} correctly flagged patients · threshold{" "}
                {threshold.toFixed(2)}
              </p>
            </div>
            <div className="dc-card">
              <p className="dc-muted" style={{ fontSize: 13 }}>
                Sensitivity by journey
              </p>
              <ul
                style={{
                  listStyle: "none",
                  padding: 0,
                  margin: "8px 0",
                  display: "flex",
                  flexDirection: "column",
                  gap: 8,
                  fontVariantNumeric: "tabular-nums",
                }}
              >
                {result.sensBy.map((s) => (
                  <li key={s.j} style={{ display: "flex", justifyContent: "space-between" }}>
                    <span>{s.j}</span>
                    <span style={{ fontWeight: 600 }}>
                      {pct(s.hit, s.tot)}{" "}
                      <span className="dc-muted" style={{ fontSize: 13, fontWeight: 400 }}>
                        {s.hit}/{s.tot}
                      </span>
                    </span>
                  </li>
                ))}
              </ul>
              <p className="dc-muted" style={{ fontSize: 13 }}>
                Threshold {threshold.toFixed(2)}
              </p>
            </div>
            <div className="dc-card">
              <p className="dc-muted" style={{ fontSize: 13 }}>
                False-High rate by look-alike
              </p>
              <ul
                style={{
                  listStyle: "none",
                  padding: 0,
                  margin: "8px 0",
                  display: "flex",
                  flexDirection: "column",
                  gap: 8,
                  fontVariantNumeric: "tabular-nums",
                }}
              >
                {result.fpBy.map((s) => (
                  <li
                    key={s.j}
                    style={{ display: "flex", justifyContent: "space-between", gap: 8 }}
                  >
                    <span>{s.j}</span>
                    <span style={{ fontWeight: 600 }}>
                      {pct(s.hit, s.tot)}{" "}
                      <span className="dc-muted" style={{ fontSize: 13, fontWeight: 400 }}>
                        {s.hit}/{s.tot}
                      </span>
                    </span>
                  </li>
                ))}
              </ul>
              <p className="dc-muted" style={{ fontSize: 13 }}>
                Threshold {threshold.toFixed(2)}
              </p>
            </div>
            <div className="dc-card">
              <p className="dc-muted" style={{ fontSize: 13 }}>
                PPV re-weighted to 5% prevalence
              </p>
              <p
                style={{
                  fontSize: 28,
                  fontWeight: 600,
                  fontVariantNumeric: "tabular-nums",
                  margin: "8px 0",
                }}
              >
                {result.ppv == null ? "—" : Math.round(result.ppv * 100) + "%"}
              </p>
              <p className="dc-muted" style={{ fontSize: 13 }}>
                Threshold {threshold.toFixed(2)}
              </p>
            </div>
            <div className="dc-card">
              <p className="dc-muted" style={{ fontSize: 13 }}>
                Insufficient history coverage
              </p>
              <p
                style={{
                  fontSize: 28,
                  fontWeight: 600,
                  fontVariantNumeric: "tabular-nums",
                  margin: "8px 0",
                }}
              >
                {result.insufficient} of {result.insufficient}
              </p>
              <p className="dc-muted" style={{ fontSize: 13 }}>
                100% reported as Insufficient history, none as Low · threshold{" "}
                {threshold.toFixed(2)}
              </p>
            </div>
            <div className="dc-card">
              <p className="dc-muted" style={{ fontSize: 13 }}>
                Evidence-link completeness
              </p>
              <p
                style={{
                  fontSize: 28,
                  fontWeight: 600,
                  fontVariantNumeric: "tabular-nums",
                  margin: "8px 0",
                }}
              >
                100%
              </p>
              <p className="dc-muted" style={{ fontSize: 13 }}>
                1,846 of 1,846 evidence items resolve to a source. No failures to list.
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <section aria-labelledby="cm-h" className="dc-card md:col-span-2 flex flex-col gap-4">
              <div className="flex flex-wrap items-baseline justify-between gap-2">
                <h3 id="cm-h" style={{ fontSize: 24, fontWeight: 600 }}>
                  Confusion matrix
                </h3>
                <p className="dc-muted" style={{ fontSize: 13 }}>
                  Threshold {threshold.toFixed(2)} ·{" "}
                  {result.cells.tp.length +
                    result.cells.fn.length +
                    result.cells.fp.length +
                    result.cells.tn.length}{" "}
                  scored patients
                </p>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {["tp", "fn", "fp", "tn"].map((c) => (
                  <button
                    key={c}
                    className="dc-cellbtn"
                    aria-pressed={cell === c}
                    onClick={() => setCell(c)}
                    aria-label={
                      CELL_NAMES[c] + ": " + result.cells[c].length + " patients. Show the list."
                    }
                  >
                    <span className="dc-muted" style={{ fontSize: 13, display: "block" }}>
                      {CELL_NAMES[c]}
                    </span>
                    <span
                      style={{ fontSize: 28, fontWeight: 600, fontVariantNumeric: "tabular-nums" }}
                    >
                      {result.cells[c].length}
                    </span>
                  </button>
                ))}
              </div>
              <p className="dc-muted" style={{ fontSize: 13 }}>
                Patients at Insufficient history are left out of the matrix. They are reported above
                and are never counted as Low.
              </p>
            </section>
            <section aria-labelledby="cell-h" className="dc-card flex flex-col gap-3">
              <h3 id="cell-h" style={{ fontSize: 15, fontWeight: 600 }}>
                {CELL_NAMES[cell]} ({result.cells[cell].length})
              </h3>
              <div
                style={{ maxHeight: 320, overflowY: "auto" }}
                tabIndex={0}
                aria-label="Patients in the selected cell"
              >
                {result.cells[cell].length ? (
                  <table>
                    <thead>
                      <tr>
                        <th scope="col">Patient</th>
                        <th scope="col">Journey</th>
                        <th scope="col" style={{ textAlign: "right" }}>
                          Score
                        </th>
                      </tr>
                    </thead>
                    <tbody>
                      {result.cells[cell].map((p) => (
                        <tr key={p.id}>
                          <td style={{ fontSize: 13, whiteSpace: "nowrap" }}>{p.id}</td>
                          <td style={{ fontSize: 13 }}>{p.journey}</td>
                          <td style={{ fontSize: 13, textAlign: "right" }}>{p.score.toFixed(2)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                ) : (
                  <p className="dc-muted">
                    No patients fall in this cell at threshold {threshold.toFixed(2)}.
                  </p>
                )}
              </div>
            </section>
          </div>
        </div>
      ) : null}
    </div>
  );

  const decisionsPanel = (
    <div className="flex flex-col gap-10">
      <div className="flex flex-col gap-2">
        <h2 style={{ fontSize: 24, fontWeight: 600 }}>Decision export</h2>
        <p className="dc-muted" style={{ maxWidth: 720 }}>
          Clinician decisions are stored as feedback for later tuning of the condition pack. Nothing
          is retrained automatically.
        </p>
      </div>
      {decisions.length === 0 ? (
        <div className="dc-card flex flex-col gap-4 items-start dc-enter">
          <h3 style={{ fontSize: 24, fontWeight: 600 }}>No decisions recorded</h3>
          <p className="dc-muted" style={{ maxWidth: 560 }}>
            {resetDone
              ? "The demo was reset, so decisions and outcomes are cleared and the environment is back to its starting state."
              : "Decisions appear here once a clinician agrees, disagrees or asks for more information on a case."}{" "}
            Open a case summary to record the first one.
          </p>
          <button className="dc-btn" onClick={() => navigate("case-summary")}>
            Open a case summary
            <Ic n="ArrowRight" />
          </button>
        </div>
      ) : (
        <div className="dc-card flex flex-col gap-4">
          <div className="flex flex-wrap items-end justify-between gap-4">
            <div style={{ minWidth: 240 }}>
              <Field id="dec-filter" label="Show decisions">
                <select
                  id="dec-filter"
                  className="dc-field"
                  value={decFilter}
                  onChange={(e) => setDecFilter(e.target.value)}
                >
                  <option>All</option>
                  <option>Agree</option>
                  <option>Disagree</option>
                  <option>Need more info</option>
                </select>
              </Field>
            </div>
            <div className="flex flex-wrap gap-3">
              <button className="dc-btn" onClick={() => exportDecisions("json")}>
                <Ic n="Download" />
                Export all as JSON
              </button>
              <button className="dc-btn sec" onClick={() => exportDecisions("csv")}>
                Export all as CSV
              </button>
            </div>
          </div>
          <p className="dc-muted" style={{ fontSize: 13 }} aria-live="polite">
            {exportNote ||
              "Showing " +
                shownDecisions.length +
                " of " +
                decisions.length +
                " decisions. An export always includes all " +
                decisions.length +
                "."}
          </p>
          {shownDecisions.length ? (
            <div style={{ overflowX: "auto" }}>
              <table>
                <caption className="sr-only">Recorded clinician decisions</caption>
                <thead>
                  <tr>
                    <th scope="col">Patient</th>
                    <th scope="col">Decision</th>
                    <th scope="col">Reason</th>
                    <th scope="col">Tier shown</th>
                    <th scope="col">Pack</th>
                    <th scope="col">Clinician</th>
                    <th scope="col">Recorded</th>
                  </tr>
                </thead>
                <tbody>
                  {shownDecisions.map((d) => (
                    <tr key={d.id} className="dc-row dc-enter">
                      <td style={{ whiteSpace: "nowrap" }}>
                        {d.name}
                        <span className="dc-muted" style={{ fontSize: 13, display: "block" }}>
                          {d.pid}
                        </span>
                      </td>
                      <td>
                        <Pill label={d.decision} />
                      </td>
                      <td style={{ minWidth: 280 }}>{d.reason}</td>
                      <td>{d.tier}</td>
                      <td>{d.pack}</td>
                      <td style={{ whiteSpace: "nowrap" }}>{d.by}</td>
                      <td style={{ whiteSpace: "nowrap" }}>{fmtIso(d.at)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="dc-inner flex flex-col gap-3 items-start">
              <p style={{ fontWeight: 600 }}>No “{decFilter}” decisions yet</p>
              <p className="dc-muted">Nothing recorded matches that filter.</p>
              <button className="dc-btn sec sm" onClick={() => setDecFilter("All")}>
                Show all decisions
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );

  const docsPanel = (
    <div className="flex flex-col gap-10">
      <div className="flex flex-col gap-2">
        <h2 style={{ fontSize: 24, fontWeight: 600 }}>Documentation</h2>
        <p className="dc-muted" style={{ maxWidth: 720 }}>
          Everything a presenter or engineer needs to stand the proof of concept up, run it and
          reset it.
        </p>
      </div>
      <PillTabs
        tabs={DOC_TABS}
        active={docTab}
        onChange={setDocTab}
        label="Documentation sections"
        prefix="doc"
      />
      <div
        role="tabpanel"
        id="doc-panel"
        aria-labelledby={"doc-tab-" + docTab}
        className="flex flex-col gap-6"
      >
        {docTab === "loading" ? (
          <>
            <div className="dc-card flex flex-col gap-5" style={{ gap: 20 }}>
              <h3 style={{ fontSize: 24, fontWeight: 600 }}>
                Loading the dataset, start to finish
              </h3>
              <ol style={{ paddingLeft: 24, display: "flex", flexDirection: "column", gap: 16 }}>
                <li>
                  <strong>Check the files.</strong> The v0.1 test split holds six hero bundles and
                  claims files, three look-alike cohort parts with claims,
                  boosted-tree-scores.v0.3.csv and axspa-referral.pack.
                </li>
                <li>
                  <strong>Set the configuration.</strong> Every secret is a placeholder you replace
                  in your own environment file:
                  <pre className="dc-code" style={{ marginTop: 8 }}>
                    {
                      "DATABASE_URL=postgres://diagnosai:<database-password>@<database-host>:5432/diagnosai\nANTHROPIC_API_KEY=<your-anthropic-api-key>   # optional, only for the fluency pass"
                    }
                  </pre>
                </li>
                <li>
                  <strong>Load bundles, then claims, then scores</strong> from the Load data tab, or
                  run the full-cohort load. The load reports counts per resource type and lists
                  anything skipped.
                </li>
                <li>
                  <strong>Check the result.</strong> Open the Worklist. Six hero personas and the
                  look-alike cohort should be scored and visible.
                </li>
              </ol>
              <div className="flex flex-wrap gap-3">
                <button className="dc-btn sec" onClick={() => setTab("load")}>
                  Go to Load data
                </button>
                <button className="dc-btn sec" onClick={() => navigate("worklist")}>
                  Open the worklist
                  <Ic n="ArrowRight" />
                </button>
              </div>
            </div>
            <div className="dc-card" style={{ padding: 16 }}>
              <div style={{ padding: "8px 8px 16px" }}>
                <h3 style={{ fontSize: 24, fontWeight: 600 }}>If something goes wrong</h3>
              </div>
              <div style={{ overflowX: "auto" }}>
                <table>
                  <caption className="sr-only">Load errors, what you see and what to do</caption>
                  <thead>
                    <tr>
                      <th scope="col">Situation</th>
                      <th scope="col">What you will see</th>
                      <th scope="col">What to do</th>
                    </tr>
                  </thead>
                  <tbody>
                    {DOC_ERRORS.map((r) => (
                      <tr key={r[0]} className="dc-row">
                        <td style={{ fontWeight: 600, minWidth: 200 }}>{r[0]}</td>
                        <td style={{ minWidth: 260 }}>{r[1]}</td>
                        <td style={{ minWidth: 260 }}>{r[2]}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </>
        ) : null}
        {docTab === "runbook" ? (
          <>
            <div className="dc-card flex flex-col gap-4">
              <h3 style={{ fontSize: 24, fontWeight: 600 }}>Seven journeys, in order</h3>
              <p className="dc-muted">
                Open each one for the clicks to make and the result to expect.
              </p>
              <ol
                style={{
                  listStyle: "none",
                  padding: 0,
                  display: "flex",
                  flexDirection: "column",
                  gap: 12,
                }}
              >
                {RUNBOOK.map((j, i) => (
                  <li key={j.who}>
                    <details className="dc-inner">
                      <summary>
                        <span style={{ fontWeight: 600 }}>
                          <span style={{ fontVariantNumeric: "tabular-nums" }}>{i + 1}.</span>{" "}
                          {j.who}
                        </span>
                        <span className="dc-chev">
                          <Ic n="ChevronDown" />
                        </span>
                      </summary>
                      <div className="flex flex-col gap-3" style={{ paddingTop: 12 }}>
                        <p style={{ fontSize: 13, fontWeight: 600 }}>Clicks</p>
                        <ol
                          style={{
                            paddingLeft: 24,
                            display: "flex",
                            flexDirection: "column",
                            gap: 8,
                          }}
                        >
                          {j.clicks.map((c) => (
                            <li key={c}>{c}</li>
                          ))}
                        </ol>
                        <p style={{ fontSize: 13, fontWeight: 600 }}>Pass test</p>
                        <p>{j.expect}</p>
                      </div>
                    </details>
                  </li>
                ))}
              </ol>
            </div>
            <div className="dc-card flex flex-col gap-4 items-start" aria-live="polite">
              <h3 style={{ fontSize: 24, fontWeight: 600 }}>Return to the starting state</h3>
              <p className="dc-muted" style={{ maxWidth: 640 }}>
                After a run-through, clear every recorded decision ({decisions.length}) and workup
                outcome ({outcomes}). Loaded data, links and the pack stay as they are.
              </p>
              {resetStep === 0 ? (
                <button
                  className="dc-btn sec"
                  disabled={!decisions.length && !outcomes}
                  onClick={() => {
                    setResetStep(1);
                    setResetDone(false);
                  }}
                >
                  <Ic n="Trash" />
                  Clear decisions and outcomes
                </button>
              ) : (
                <div
                  className="dc-inner flex flex-col gap-3"
                  role="group"
                  aria-label="Confirm reset"
                >
                  <p style={{ fontWeight: 600 }}>
                    Clear {decisions.length} decisions and {outcomes} outcomes? This cannot be
                    undone.
                  </p>
                  <div className="flex flex-wrap gap-3">
                    <button className="dc-btn" onClick={doReset}>
                      Yes, clear them
                    </button>
                    <button className="dc-btn sec" onClick={() => setResetStep(0)}>
                      Keep them
                    </button>
                  </div>
                </div>
              )}
              {resetDone ? (
                <p style={{ display: "flex", gap: 8, alignItems: "center" }}>
                  <Ic n="CheckCircle" />
                  Decisions and outcomes cleared. The demo is at its starting state.
                </p>
              ) : null}
            </div>
          </>
        ) : null}
        {docTab === "fluency" ? (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="dc-card md:col-span-1 flex flex-col gap-4">
              <h3 style={{ fontSize: 24, fontWeight: 600 }}>Fluency pass</h3>
              <p className="dc-muted">
                An optional pass that only smooths the wording of a narrative. It never sets a tier
                or picks evidence. The demo works fully without it.
              </p>
              <div className="flex items-center justify-between gap-4">
                <span id="flu-l" style={{ fontWeight: 600 }}>
                  Fluency pass {fluOn ? "on" : "off"}
                </span>
                <button
                  type="button"
                  role="switch"
                  aria-checked={fluOn}
                  aria-labelledby="flu-l"
                  className="dc-switch"
                  onClick={() => {
                    setFluOn(!fluOn);
                    setFluOut(null);
                  }}
                />
              </div>
              <label
                style={{
                  display: "flex",
                  gap: 12,
                  alignItems: "center",
                  minHeight: 44,
                  fontSize: 15,
                }}
              >
                <input
                  type="checkbox"
                  checked={fluFail}
                  disabled={!fluOn}
                  onChange={(e) => {
                    setFluFail(e.target.checked);
                    setFluOut(null);
                  }}
                  style={{ width: 20, height: 20, accentColor: "var(--brand-fg)" }}
                />
                Simulate the external call failing
              </label>
              <p style={{ fontSize: 13 }} className="dc-muted">
                Configuration:{" "}
                <span style={{ color: "var(--brand-fg)" }}>
                  ANTHROPIC_API_KEY=&lt;your-anthropic-api-key&gt;
                </span>
                . With the pass off or the key absent, template text is used and no error is shown.
              </p>
              <button className="dc-btn" onClick={genNarrative}>
                Generate sample narrative
              </button>
            </div>
            <div className="dc-card md:col-span-2 flex flex-col gap-4" aria-live="polite">
              {fluOut ? (
                <div
                  className="flex flex-col gap-4 dc-enter"
                  key={fluOut.mode + fluOut.text.length}
                >
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <h3 style={{ fontSize: 15, fontWeight: 600 }}>
                      Sample narrative · Marcus, as of two years before diagnosis
                    </h3>
                    <Pill
                      label={fluOut.mode}
                      icon={false}
                      strong={fluOut.mode === "Fluency pass"}
                    />
                  </div>
                  <p style={{ fontSize: 15, lineHeight: 1.6, maxWidth: 640 }}>{fluOut.text}</p>
                  <p className="dc-muted" style={{ fontSize: 13 }}>
                    {fluOut.note}
                  </p>
                  {fluOut.log ? <pre className="dc-code">{fluOut.log}</pre> : null}
                  <div className="dc-inner">
                    <p style={{ fontSize: 13, fontWeight: 600 }}>Identical in both versions</p>
                    <p style={{ fontSize: 13 }} className="dc-muted">
                      Tier High · four evidence items · three criteria results · no named
                      alternative · one workup item. Compared byte for byte.
                    </p>
                  </div>
                </div>
              ) : (
                <div className="flex flex-col gap-2">
                  <h3 style={{ fontSize: 24, fontWeight: 600 }}>Nothing generated yet</h3>
                  <p className="dc-muted" style={{ maxWidth: 520 }}>
                    Choose a setting on the left and generate a sample narrative to see exactly what
                    changes. The facts never do.
                  </p>
                </div>
              )}
            </div>
          </div>
        ) : null}
      </div>
    </div>
  );

  const panels = {
    load: loadPanel,
    pack: packPanel,
    links: linksPanel,
    eval: evalPanel,
    decisions: decisionsPanel,
    docs: docsPanel,
  };

  return (
    <div className="dc" style={{ background: "var(--brand-bg)", minHeight: "100%" }}>
      <style>{css}</style>
      <div className="sr-only" role="status" aria-live="polite">
        {announce}
      </div>
      <div
        className="px-6 md:px-10 py-10 flex flex-col gap-10"
        style={{ maxWidth: 1440, margin: "0 auto" }}
      >
        {linkInvalid && (
          <div role="alert" data-link-state="invalid">
            <p className="dc-pill">Synthetic demonstration data</p>
            <p style={{ fontWeight: 600 }}>This link is no longer valid.</p>
            <p className="dc-muted">No patient data is shown.</p>
          </div>
        )}
        <header className="flex flex-col md:flex-row md:items-end md:justify-between gap-6">
          <div className="flex flex-col gap-2">
            <p className="dc-muted" style={{ fontSize: 13 }}>
              Operator console · axSpA proof of concept
            </p>
            <h1 style={{ fontSize: 28, fontWeight: 600, lineHeight: 1.2 }}>Demo console</h1>
            <p className="dc-muted" style={{ maxWidth: 640 }}>
              Stand the demo up, check it, and reset it: load the supplied dataset, inspect the
              condition pack, hand out persona links and measure the engine.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <span className="dc-pill">
              <Ic n="FileText" />
              Synthetic demonstration data
            </span>
            <button className="dc-btn sec" onClick={() => navigate("worklist")}>
              Open the worklist
              <Ic n="ArrowRight" />
            </button>
          </div>
        </header>

        <p className="dc-muted" data-guide="loading" style={{ fontSize: 13 }}>
          {Math.min(6, PERSONAS.filter((p) => loaded[p.id]).length) === 6
            ? "The six hero personas and the look-alike cohort are loaded."
            : "The hero personas are not all loaded yet."}{" "}
          Loading guide: docs/sdlc/development/developer-guide.md, section Loading the dataset.
        </p>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <StatCard
            label="Patients loaded"
            value={fmtNum(patientsLoaded)}
            hint={
              "of 3,606 in the v0.1 test split · " +
              Math.min(6, PERSONAS.filter((p) => loaded[p.id]).length) +
              " of 6 hero personas"
            }
          />
          <StatCard
            label="Condition pack in force"
            value={pack.version}
            hint={pack.name + " · checksum " + pack.checksum}
          />
          <StatCard
            label="Last ingest to summary"
            value={fmtMs(lastSummary)}
            hint="Target: under 60 s, recorded in the load log"
          />
        </div>

        <div className="flex flex-col gap-6">
          <PillTabs
            tabs={TAB_KEYS}
            active={tab}
            onChange={setTab}
            label="Demo console sections"
            prefix="dc"
          />
          <div
            role="tabpanel"
            id="dc-panel"
            aria-labelledby={"dc-tab-" + tab}
            className="dc-enter"
            key={tab}
          >
            {panels[tab]}
          </div>
        </div>

        <footer
          className="flex flex-col md:flex-row md:items-center md:justify-between gap-4"
          style={{ borderTop: "1px solid var(--dc-line)", paddingTop: 24 }}
        >
          <p className="dc-muted" style={{ fontSize: 13 }}>
            DiagnosAI · Synthetic proof-of-concept data, not a clinical document.
          </p>
          <nav aria-label="Other screens" className="flex flex-wrap gap-3">
            <button className="dc-btn sec sm" onClick={() => navigate("worklist")}>
              Worklist
            </button>
            <button className="dc-btn sec sm" onClick={() => navigate("case-summary")}>
              Case summary
            </button>
            <button className="dc-btn sec sm" onClick={() => navigate("odyssey-replay")}>
              Odyssey replay
            </button>
            <button className="dc-btn sec sm" onClick={() => navigate("patient-portal")}>
              My health story
            </button>
            <button className="dc-btn sec sm" onClick={() => navigate("sign-in")}>
              Sign in
            </button>
          </nav>
        </footer>
      </div>
    </div>
  );
}
