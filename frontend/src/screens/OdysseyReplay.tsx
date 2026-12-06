// @ts-nocheck -- generated from the approved design under its JS runtime contract; not hand-written TypeScript.
/* eslint-disable @typescript-eslint/no-unused-vars */
import React from "react";

import { api } from "@/api/client";
import * as UI from "@/lib/ui";
import { Icons } from "@/lib/icons";
import { brand } from "@/lib/brand";
import { useNavigate } from "@/lib/navigate";

const { Switch } = UI;

const { X } = Icons;

const TAG_R = "Record",
  TAG_C = "Insurance claim",
  TAG_Y = "You told us";
const PACK = {
  name: "axspa-asas-spartan",
  version: "0.4.2",
  sufficiencyMonths: 12,
  moderate: 4,
  high: 8,
};
const TIER_RANK = { "Insufficient history": -1, Low: 0, Moderate: 1, High: 2 };
const toMs = (d) => Date.parse(d + "T00:00:00Z");
const toIso = (m) => new Date(m).toISOString().slice(0, 10);
const fmt = (d) =>
  new Date(toMs(d)).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
    timeZone: "UTC",
  });
const monthsBetween = (a, b) => {
  const A = new Date(toMs(a)),
    B = new Date(toMs(b));
  let m = (B.getUTCFullYear() - A.getUTCFullYear()) * 12 + B.getUTCMonth() - A.getUTCMonth();
  if (B.getUTCDate() < A.getUTCDate()) m--;
  return m;
};
const addMonths = (a, n) => {
  const d = new Date(toMs(a));
  d.setUTCMonth(d.getUTCMonth() + n);
  return toIso(d.getTime());
};
const span = (m) => {
  if (m < 0) m = 0;
  const y = Math.floor(m / 12),
    mo = m % 12;
  const ys = y + (y === 1 ? " year" : " years"),
    ms = mo + (mo === 1 ? " month" : " months");
  return y === 0 ? ms : ys + " " + ms;
};
const ev = (id, date, tags, title, ref, raw, x) => ({
  id,
  date,
  tags,
  title,
  ref,
  raw,
  ...(x || {}),
});
const sg = (id, date, label, pts, evId, rule, note) => ({
  id,
  date,
  label,
  pts,
  ev: evId,
  rule,
  note,
});

const PERSONAS = [
  {
    key: "synth-hero-01",
    name: "Marcus",
    full: "Marcus Whitlock",
    born: "1993-04-12",
    cohort: "Strong-signal journey",
    earliest: "2016-02-09",
    end: "2025-09-18",
    dx: "2025-09-18",
    events: [
      ev("m1", "2016-02-09", [TAG_R], "Primary care visit — low back pain", "Encounter/enc-0147", [
        ["Provider", "Westbrook Family Medicine · Dr. Brandt"],
        ["Condition", "M54.50 Low back pain"],
        ["Note", "Lower back ache for six weeks, stiffer on waking."],
      ]),
      ev("m1b", "2016-09-21", [TAG_C], "Naproxen 500 mg — first fill", "CL-100231", [
        ["Pharmacy", "Dunmore Pharmacy"],
        ["Quantity", "60 tablets"],
        ["Prescriber", "Dr. Brandt"],
      ]),
      ev(
        "m2",
        "2017-05-18",
        [TAG_R, TAG_C],
        "Physiotherapy — lumbar spine, 6 sessions",
        "Encounter/enc-0211 · CL-100388",
        [
          ["Provider", "Riverside Physiotherapy (physiotherapy)"],
          ["Diagnosis", "M54.50"],
          ["Place of service", "Outpatient"],
        ],
      ),
      ev("m3", "2017-11-04", [TAG_C], "Urgent care — back pain", "CL-100402", [
        ["Provider", "Northgate Urgent Care (urgent care)"],
        ["Diagnosis", "M54.50"],
        ["Place of service", "Urgent care"],
      ]),
      ev(
        "m4",
        "2018-06-21",
        [TAG_R],
        "Orthopaedics — lumbar X-ray, no acute findings",
        "DiagnosticReport/dr-0302",
        [
          ["Provider", "Calder Orthopaedics"],
          ["Modality", "X-ray, lumbar spine"],
          ["Report sentence", "No acute osseous abnormality."],
        ],
        { kind: "imaging" },
      ),
      ev("m5", "2018-07-02", [TAG_C], "Naproxen 500 mg — third fill in five months", "CL-100455", [
        ["Fills", "Mar 11, May 19, Jul 2, 2018"],
        ["Pharmacy", "Dunmore Pharmacy"],
        ["Quantity", "60 tablets"],
      ]),
      ev("m6", "2019-01-15", [TAG_C], "Chiropractic visit — lumbar spine", "CL-100491", [
        ["Provider", "Kestrel Chiropractic (chiropractic)"],
        ["Procedure", "98940"],
        ["Diagnosis", "M54.50"],
      ]),
      ev(
        "m7",
        "2019-10-08",
        [TAG_R],
        "Ophthalmology — anterior uveitis, left eye",
        "Condition/cond-0075",
        [
          ["Provider", "Harbor Eye Clinic · Dr. Ito"],
          ["Condition", "H20.00 Acute iridocyclitis"],
          ["Status", "Active"],
        ],
      ),
      ev(
        "m8",
        "2020-02-14",
        [TAG_R],
        "CRP 14 mg/L (reference below 5)",
        "Observation/obs-0412",
        [
          ["LOINC", "1988-5 C-reactive protein"],
          ["Value", "14 mg/L"],
          ["Reference range", "0–5 mg/L"],
          ["Ordered by", "Calder Orthopaedics"],
        ],
        { kind: "lab" },
      ),
      ev("m8b", "2020-11-05", [TAG_C], "Primary care visit — back pain", "CL-100577", [
        ["Provider", "Westbrook Family Medicine"],
        ["Diagnosis", "M54.50"],
      ]),
      ev(
        "m9",
        "2021-08-20",
        [TAG_R],
        "Ophthalmology — uveitis recurrence, right eye",
        "Condition/cond-0109",
        [
          ["Provider", "Harbor Eye Clinic · Dr. Ito"],
          ["Condition", "H20.01 Primary iridocyclitis"],
        ],
      ),
      ev(
        "m10",
        "2021-09-03",
        [TAG_R],
        "HLA-B27 positive",
        "Observation/obs-0455",
        [
          ["Test", "HLA-B27 antigen"],
          ["Result", "Positive"],
          ["Ordered by", "Harbor Eye Clinic, after second uveitis episode"],
        ],
        { kind: "lab" },
      ),
      ev(
        "m11",
        "2022-06-14",
        [TAG_Y],
        "Symptom intake — stiffness, night pain, relief with exercise",
        "Intake/q-02, q-03, q-04",
        [
          ["Morning stiffness", "More than 60 minutes"],
          ["Night pain", "Yes, wakes in the second half of the night"],
          ["Better with exercise", "Yes"],
        ],
        { kind: "intake" },
      ),
      ev("m12", "2023-05-09", [TAG_C], "Primary care visit — back pain", "CL-100702", [
        ["Provider", "Westbrook Family Medicine"],
        ["Diagnosis", "M54.50"],
      ]),
      ev("m13", "2024-03-21", [TAG_C], "Naproxen 500 mg fill", "CL-100790", [
        ["Pharmacy", "Dunmore Pharmacy"],
        ["Quantity", "60 tablets"],
      ]),
      ev(
        "m14",
        "2024-11-12",
        [TAG_R],
        "Primary care visit — back pain persists",
        "Encounter/enc-0688",
        [
          ["Provider", "Westbrook Family Medicine · Dr. Brandt"],
          ["Condition", "M54.50"],
        ],
      ),
      ev(
        "m15",
        "2025-08-27",
        [TAG_R],
        "MRI sacroiliac joints — bone marrow edema",
        "DiagnosticReport/dr-0611",
        [
          ["Provider", "Calder Imaging"],
          ["Modality", "MRI, sacroiliac joints"],
        ],
        {
          kind: "imaging",
          quote: {
            text: "Subchondral bone marrow edema is present along both sacroiliac joints, with no erosions.",
            phrase: "bone marrow edema",
          },
        },
      ),
      ev(
        "m16",
        "2025-09-18",
        [TAG_R],
        "Rheumatology — axSpA diagnosed",
        "Encounter/enc-0733",
        [
          ["Provider", "Lakeshore Rheumatology · Dr. Chen"],
          ["Simulated diagnosis date", "Sep 18, 2025"],
        ],
        { kind: "dx" },
      ),
    ],
    signals: [
      sg(
        "s1",
        "2017-05-18",
        "Chronic back pain, onset under 45, two providers",
        2,
        "m2",
        "back_pain_onset_u45",
      ),
      sg(
        "s2",
        "2018-07-02",
        "Repeat NSAID fills (three in five months)",
        1,
        "m5",
        "nsaid_repeat_fills",
      ),
      sg(
        "s3",
        "2019-01-15",
        "Care-seeking pattern: 6 visits, 4 provider types, 3 years",
        1,
        "m6",
        "care_seeking_pattern",
      ),
      sg("s4", "2019-10-08", "Uveitis (H20.0x)", 2, "m7", "uveitis_h20"),
      sg("s5", "2020-02-14", "CRP elevated (14 mg/L)", 1, "m8", "crp_elevated"),
      sg("s6", "2021-09-03", "HLA-B27 positive", 2, "m10", "hla_b27_positive"),
      sg(
        "s7",
        "2022-06-14",
        "Inflammatory pattern reported: stiffness, night pain, relief with exercise",
        2,
        "m11",
        "intake_inflammatory_features",
      ),
      sg("s8", "2025-08-27", "Sacroiliac bone marrow edema on MRI", 2, "m15", "mri_sij_edema"),
    ],
    facts: [
      {
        text: "Back pain was seen by four provider types — primary care, physiotherapy, urgent care and chiropractic — each filed in a different chart.",
        evs: ["m1", "m2", "m3", "m6"],
      },
      {
        text: "Naproxen was filled three times in five months in 2018, but those pharmacy claims never reached the orthopaedic chart.",
        evs: ["m5", "m4"],
      },
      {
        text: "Uveitis in 2019 and back pain were treated as separate problems. No note links the eye clinic to the spine visits.",
        evs: ["m7", "m1"],
      },
      {
        text: "A CRP of 14 mg/L sat in 2020 without follow-up; HLA-B27 came back positive a year later, ordered by the eye clinic.",
        evs: ["m8", "m10"],
      },
    ],
  },
  {
    key: "synth-hero-02",
    name: "Priya",
    full: "Priya Raman",
    born: "1988-09-30",
    cohort: "Conflicting-label journey",
    earliest: "2015-03-10",
    end: "2025-03-04",
    dx: "2025-03-04",
    events: [
      ev(
        "p1",
        "2015-03-10",
        [TAG_R],
        "Primary care — low back and buttock pain, 8 weeks",
        "Encounter/enc-0912",
        [
          ["Provider", "Lakeside Primary Care · Dr. Okonkwo"],
          ["Condition", "M54.50 Low back pain"],
        ],
      ),
      ev("p1b", "2015-12-02", [TAG_C], "Primary care follow-up — back pain", "CL-210044", [
        ["Provider", "Lakeside Primary Care"],
        ["Diagnosis", "M54.50"],
      ]),
      ev(
        "p2",
        "2016-08-22",
        [TAG_R, TAG_C],
        "Physiotherapy — lumbar spine, 8 sessions",
        "Encounter/enc-0955 · CL-210131",
        [
          ["Provider", "Elm Street Physio (physiotherapy)"],
          ["Diagnosis", "M54.50"],
        ],
      ),
      ev(
        "p3",
        "2017-04-03",
        [TAG_R],
        "Podiatry — heel pain at the Achilles insertion",
        "Condition/cond-0231",
        [
          ["Provider", "Foothill Podiatry"],
          ["Condition", "M76.6 Achilles tendinitis"],
        ],
      ),
      ev("p4", "2018-03-27", [TAG_C], "Ibuprofen 600 mg — third fill in four months", "CL-210311", [
        ["Pharmacy", "Cedar Pharmacy"],
        ["Fills", "Dec 2017, Feb 2018, Mar 2018"],
      ]),
      ev("p5", "2018-08-14", [TAG_C], "Emergency department — acute back pain", "CL-210377", [
        ["Provider", "St. Aldric Hospital (emergency)"],
        ["Diagnosis", "M54.50"],
      ]),
      ev(
        "p6",
        "2018-11-14",
        [TAG_R],
        "Fibromyalgia added to the problem list",
        "Condition/cond-0288",
        [
          ["Condition", "M79.7 Fibromyalgia"],
          ["Recorded by", "Lakeside Primary Care"],
        ],
      ),
      ev("p7", "2019-06-03", [TAG_R], "Anxiety added to the problem list", "Condition/cond-0301", [
        ["Condition", "F41.1 Generalized anxiety disorder"],
        ["Recorded by", "Lakeside Primary Care"],
      ]),
      ev("p7b", "2019-12-10", [TAG_C], "Ibuprofen 600 mg fill", "CL-210502", [
        ["Pharmacy", "Cedar Pharmacy"],
      ]),
      ev(
        "p8",
        "2020-07-09",
        [TAG_R],
        "HLA-B27 negative; CRP 3 mg/L (reference below 5)",
        "Observation/obs-0644, obs-0645",
        [
          ["HLA-B27", "Negative"],
          ["CRP", "3 mg/L, reference 0–5 mg/L"],
          ["LOINC", "1988-5"],
        ],
        { kind: "lab" },
      ),
      ev(
        "p9",
        "2022-10-11",
        [TAG_Y],
        "Symptom intake — stiffness about 90 minutes, night pain, alternating buttock pain",
        "Intake/q-02, q-03, q-05",
        [
          ["Morning stiffness", "About 90 minutes"],
          ["Night pain", "Yes"],
          ["Alternating buttock pain", "Yes"],
          ["Ibuprofen response", "Eases back pain within a day; little effect on heel pain"],
        ],
        { kind: "intake" },
      ),
      ev(
        "p10",
        "2025-03-04",
        [TAG_R],
        "Rheumatology — axSpA diagnosed",
        "Encounter/enc-1204",
        [
          ["Provider", "Lakeshore Rheumatology · Dr. Chen"],
          ["Simulated diagnosis date", "Mar 4, 2025"],
        ],
        { kind: "dx" },
      ),
    ],
    signals: [
      sg(
        "s1",
        "2016-08-22",
        "Chronic back pain, onset under 45, two providers",
        2,
        "p2",
        "back_pain_onset_u45",
      ),
      sg("s2", "2017-04-03", "Enthesitis-type code (M76.6)", 1, "p3", "enthesitis_code"),
      sg("s3", "2018-03-27", "Repeat NSAID fills", 1, "p4", "nsaid_repeat_fills"),
      sg(
        "s4",
        "2018-08-14",
        "Care-seeking pattern: 6 visits, 4 provider types, 3 years",
        1,
        "p5",
        "care_seeking_pattern",
      ),
      sg(
        "s5",
        "2018-11-14",
        "Conflicting label: fibromyalgia",
        -1,
        "p6",
        "conflicting_label_fibromyalgia",
        "A fibromyalgia label can sit alongside axSpA. It lowers the score; it does not rule axSpA out.",
      ),
      sg(
        "s6",
        "2020-07-09",
        "CRP normal (3 mg/L)",
        -1,
        "p8",
        "crp_normal",
        "A normal CRP does not rule out axSpA.",
      ),
      sg(
        "s7",
        "2020-07-09",
        "HLA-B27 negative",
        -1,
        "p8",
        "hla_b27_negative",
        "A negative HLA-B27 does not rule out axSpA.",
      ),
      sg(
        "s8",
        "2022-10-11",
        "Inflammatory pattern reported: stiffness over 60 minutes, night pain",
        2,
        "p9",
        "intake_inflammatory_features",
      ),
      sg(
        "s9",
        "2022-10-11",
        "Alternating buttock pain reported",
        1,
        "p9",
        "intake_alternating_buttock",
      ),
    ],
    facts: [
      {
        text: "Fibromyalgia (2018) and anxiety (2019) were added to the problem list while back pain, heel pain and repeat ibuprofen fills stayed in separate charts.",
        evs: ["p6", "p7", "p2", "p3", "p4"],
      },
      {
        text: "A negative HLA-B27 and a normal CRP in 2020 were taken as closing the question, but neither rules out axSpA.",
        evs: ["p8"],
      },
      {
        text: "Alternating buttock pain and morning stiffness were not asked about until her own intake in 2022.",
        evs: ["p9"],
      },
    ],
  },
  {
    key: "synth-hero-03",
    name: "Hannah",
    full: "Hannah Lindqvist",
    born: "1991-07-22",
    cohort: "Look-alike cohort",
    earliest: "2017-01-12",
    end: "2024-03-05",
    dx: null,
    events: [
      ev("h0", "2017-01-12", [TAG_R], "Annual exam — no back complaints", "Encounter/enc-0301", [
        ["Provider", "Pinecrest Family Practice"],
        ["Note", "No musculoskeletal complaints."],
      ]),
      ev(
        "h1",
        "2023-01-18",
        [TAG_R],
        "Delivery — uncomplicated vaginal birth",
        "Encounter/enc-0455",
        [
          ["Provider", "Harbor Women's Health"],
          ["Procedure", "Vaginal delivery"],
        ],
      ),
      ev(
        "h2",
        "2023-06-20",
        [TAG_R],
        "Primary care — low back and buttock pain, five months after delivery",
        "Encounter/enc-0471",
        [
          ["Provider", "Pinecrest Family Practice"],
          ["Note", "Pain worse with standing, eases lying down."],
        ],
      ),
      ev("h2b", "2023-08-14", [TAG_C], "Emergency department — back pain flare", "CL-330118", [
        ["Provider", "Bayview Hospital (emergency)"],
        ["Diagnosis", "M54.50"],
      ]),
      ev(
        "h3",
        "2023-10-05",
        [TAG_R, TAG_C],
        "Physiotherapy — lumbar and pelvic, 6 sessions",
        "Encounter/enc-0502 · CL-330207",
        [
          ["Provider", "Anchor Physio (physiotherapy)"],
          ["Diagnosis", "M54.50"],
        ],
      ),
      ev("h4", "2023-11-30", [TAG_C], "Ibuprofen 600 mg — third fill in two months", "CL-330266", [
        ["Pharmacy", "Marlow Pharmacy"],
      ]),
      ev(
        "h5",
        "2024-01-09",
        [TAG_R],
        "HLA-B27 positive; CRP 2 mg/L (reference below 5)",
        "Observation/obs-0801, obs-0802",
        [
          ["HLA-B27", "Positive"],
          ["CRP", "2 mg/L, reference 0–5 mg/L"],
        ],
        { kind: "lab" },
      ),
      ev(
        "h6",
        "2024-02-02",
        [TAG_R],
        "Orthopaedics — sacroiliac region assessment",
        "Encounter/enc-0530",
        [
          ["Provider", "Calder Orthopaedics"],
          ["Condition", "M53.3 Sacrococcygeal disorder"],
        ],
      ),
      ev(
        "h7",
        "2024-02-21",
        [TAG_R],
        "MRI sacroiliac joints — sclerosis, iliac side only",
        "DiagnosticReport/dr-0517",
        [
          ["Provider", "Calder Imaging"],
          ["Modality", "MRI, sacroiliac joints"],
        ],
        {
          kind: "imaging",
          quote: {
            text: "Sclerosis along the iliac side only of both sacroiliac joints, with no erosions.",
            phrase: "iliac side only",
          },
        },
      ),
      ev(
        "h8",
        "2024-03-05",
        [TAG_Y],
        "Symptom intake — family history of psoriasis (mother)",
        "Intake/q-08",
        [
          ["Family history", "Psoriasis — mother"],
          ["Reported on", "Mar 5, 2024"],
        ],
        { kind: "intake" },
      ),
    ],
    signals: [
      sg("s1", "2023-06-20", "Onset five months after delivery", -1, "h2", "postpartum_onset"),
      sg("s2", "2023-06-20", "Pain worse with standing", -1, "h2", "pain_worse_standing"),
      sg(
        "s3",
        "2023-10-05",
        "Chronic back pain, onset under 45, two providers",
        2,
        "h3",
        "back_pain_onset_u45",
      ),
      sg("s4", "2023-11-30", "Repeat NSAID fills", 1, "h4", "nsaid_repeat_fills"),
      sg("s5", "2024-01-09", "HLA-B27 positive", 2, "h5", "hla_b27_positive"),
      sg(
        "s6",
        "2024-01-09",
        "CRP normal (2 mg/L)",
        -1,
        "h5",
        "crp_normal",
        "A normal CRP does not rule out axSpA.",
      ),
      sg(
        "s7",
        "2024-02-02",
        "Care-seeking pattern: 5 visits, 4 provider types, 8 months",
        1,
        "h6",
        "care_seeking_pattern",
      ),
      sg("s8", "2024-02-21", "Sacroiliac changes on MRI (sclerosis)", 2, "h7", "mri_sij_changes"),
      sg("s9", "2024-02-21", "Sclerosis on the iliac side only", -1, "h7", "iliac_side_only"),
      sg("s10", "2024-02-21", "No erosions on MRI", -1, "h7", "no_erosions"),
      sg("s11", "2024-03-05", "Family history of psoriasis reported", 1, "h8", "family_psoriasis"),
    ],
    facts: [
      {
        text: "HLA-B27 positive and sacroiliac changes were both on file. Onset after delivery and sclerosis on the iliac side only argue the other way, and no one had both sides on one page.",
        evs: ["h5", "h7", "h2"],
      },
      {
        text: "Her family history of psoriasis appears only in her own intake. No record or claim carries it.",
        evs: ["h8"],
      },
    ],
  },
  {
    key: "synth-hero-04",
    name: "Maya",
    full: "Maya Alvarez",
    born: "1990-02-14",
    cohort: "Side-door journey",
    earliest: "2018-04-02",
    end: "2025-06-12",
    dx: "2025-06-12",
    events: [
      ev("y1", "2018-04-02", [TAG_R], "Annual exam — no concerns recorded", "Encounter/enc-0610", [
        ["Provider", "Oakmont Primary Care"],
      ]),
      ev(
        "y2",
        "2020-06-09",
        [TAG_R],
        "Primary care — back stiffness mentioned in passing",
        "Encounter/enc-0644",
        [
          ["Provider", "Oakmont Primary Care"],
          ["Note", "Stiff back mentioned at end of visit; no workup."],
        ],
      ),
      ev(
        "y3",
        "2021-03-11",
        [TAG_R],
        "Ophthalmology — anterior uveitis, right eye",
        "Condition/cond-0402",
        [
          ["Provider", "Meridian Eye Associates"],
          ["Condition", "H20.01 Primary iridocyclitis"],
        ],
      ),
      ev(
        "y3b",
        "2021-12-14",
        [TAG_R],
        "Ophthalmology follow-up — uveitis resolved",
        "Encounter/enc-0701",
        [["Provider", "Meridian Eye Associates"]],
      ),
      ev(
        "y4",
        "2022-09-27",
        [TAG_R],
        "Ophthalmology — uveitis recurrence, left eye",
        "Condition/cond-0455",
        [
          ["Provider", "Meridian Eye Associates"],
          ["Condition", "H20.00 Acute iridocyclitis"],
        ],
      ),
      ev(
        "y5",
        "2024-11-05",
        [TAG_Y],
        "Symptom intake — weekly chiropractic since 2019, paid in cash",
        "Intake/q-01, q-02, q-03",
        [
          ["Back care", "Chiropractic, about weekly, since 2019"],
          ["Payment", "Cash — no claim filed"],
          ["Morning stiffness", "About 60 minutes"],
          ["Night pain", "Yes"],
        ],
        { kind: "intake", notIn: true },
      ),
      ev(
        "y6",
        "2025-06-12",
        [TAG_R],
        "Rheumatology — axSpA diagnosed",
        "Encounter/enc-0955",
        [
          ["Provider", "Lakeshore Rheumatology · Dr. Chen"],
          ["Simulated diagnosis date", "Jun 12, 2025"],
        ],
        { kind: "dx" },
      ),
    ],
    signals: [
      sg("s1", "2021-03-11", "Uveitis (H20.0x)", 2, "y3", "uveitis_h20"),
      sg("s2", "2022-09-27", "Recurrent uveitis", 1, "y4", "uveitis_recurrent"),
      sg(
        "s3",
        "2024-11-05",
        "Chronic back pain, onset under 45 — chiropractic care reported at intake only",
        2,
        "y5",
        "back_pain_onset_u45",
      ),
      sg(
        "s4",
        "2024-11-05",
        "Morning stiffness reported (about 60 minutes)",
        1,
        "y5",
        "intake_morning_stiffness",
      ),
      sg("s5", "2024-11-05", "Night pain reported", 1, "y5", "intake_night_pain"),
    ],
    facts: [
      {
        text: "Weekly chiropractic care since 2019 was paid in cash. It appears in no record or claim, only in her own intake.",
        evs: ["y5"],
      },
      {
        text: "Two uveitis episodes, in 2021 and 2022, sat in the eye clinic chart with no link to her back care.",
        evs: ["y3", "y4"],
      },
    ],
  },
  {
    key: "synth-hero-05",
    name: "Luis",
    full: "Luis Ferreira",
    born: "1994-11-08",
    cohort: "Thin-history journey",
    earliest: "2026-02-03",
    end: "2026-12-03",
    dx: null,
    unreachable:
      "Before Feb 3, 2026 — records from the previous employer and insurer cannot be reached.",
    needNote: "Records from before the insurer change (earlier than Feb 3, 2026)",
    events: [
      ev(
        "l1",
        "2026-02-03",
        [TAG_R],
        "Primary care — low back pain, 4 weeks",
        "Encounter/enc-0901",
        [
          ["Provider", "Stonebridge Health · Dr. Haddad"],
          ["Condition", "M54.50 Low back pain"],
        ],
      ),
      ev("l2", "2026-04-17", [TAG_C], "Naproxen 500 mg fill", "CL-440012", [
        ["Pharmacy", "Fieldhouse Pharmacy"],
        ["Quantity", "60 tablets"],
      ]),
      ev("l3", "2026-06-30", [TAG_C], "Physiotherapy — lumbar spine", "CL-440088", [
        ["Provider", "Northline Physio (physiotherapy)"],
        ["Diagnosis", "M54.50"],
      ]),
      ev(
        "l4",
        "2026-09-15",
        [TAG_R],
        "Primary care follow-up — back pain persists",
        "Encounter/enc-0944",
        [
          ["Provider", "Stonebridge Health · Dr. Haddad"],
          ["Condition", "M54.50"],
        ],
      ),
    ],
    signals: [
      sg(
        "s1",
        "2026-06-30",
        "Back pain across two providers, 5 months",
        2,
        "l3",
        "back_pain_onset_u45",
      ),
    ],
    facts: [
      {
        text: "Back pain, a naproxen fill and physiotherapy all fall in 2026, but nothing before February 2026 can be reached, so the pattern cannot be judged yet.",
        evs: ["l1", "l2", "l3"],
      },
    ],
  },
  {
    key: "synth-hero-06",
    name: "Dana",
    full: "Dana Kowalczyk",
    born: "1985-12-01",
    cohort: "Look-alike cohort",
    earliest: "2016-05-04",
    end: "2020-06-22",
    dx: null,
    events: [
      ev(
        "d1",
        "2016-05-04",
        [TAG_R],
        "Primary care — widespread aching and poor sleep",
        "Encounter/enc-0188",
        [
          ["Provider", "Ridgeview Medical · Dr. Mensah"],
          ["Note", "Aching in neck, shoulders, back and legs; sleeping badly."],
        ],
      ),
      ev(
        "d2",
        "2017-02-09",
        [TAG_R, TAG_C],
        "Physiotherapy — lumbar spine, 5 sessions",
        "Encounter/enc-0212 · CL-550031",
        [
          ["Provider", "Harlow Physio (physiotherapy)"],
          ["Diagnosis", "M54.50"],
        ],
      ),
      ev("d3", "2017-09-12", [TAG_C], "Naproxen 500 mg — third fill in three months", "CL-550102", [
        ["Pharmacy", "Wickham Pharmacy"],
      ]),
      ev(
        "d4",
        "2018-04-18",
        [TAG_R],
        "CRP 2 mg/L and ESR 8 mm/h — both normal",
        "Observation/obs-0301, obs-0302",
        [
          ["CRP", "2 mg/L, reference 0–5 mg/L"],
          ["ESR", "8 mm/h, reference 0–20 mm/h"],
        ],
        { kind: "lab" },
      ),
      ev(
        "d5",
        "2018-10-30",
        [TAG_R],
        "Pain clinic — chronic pain assessment",
        "Encounter/enc-0260",
        [["Provider", "Summit Pain Clinic (pain)"]],
      ),
      ev("d6", "2019-03-11", [TAG_R], "Podiatry — Achilles tendon pain", "Condition/cond-0150", [
        ["Provider", "Foothill Podiatry"],
        ["Condition", "M76.6 Achilles tendinitis"],
      ]),
      ev("d6b", "2019-11-04", [TAG_C], "Primary care follow-up", "CL-550255", [
        ["Provider", "Ridgeview Medical"],
      ]),
      ev(
        "d7",
        "2020-06-22",
        [TAG_Y],
        "Symptom intake — stiffness 45 minutes, pain all over, NSAIDs barely helped",
        "Intake/q-02, q-05, q-08",
        [
          ["Morning stiffness", "About 45 minutes"],
          ["Where it hurts", "Neck, shoulders, back, hips, legs"],
          ["NSAID response", "Barely helped"],
          ["Family history", "Sister with axSpA"],
        ],
        { kind: "intake" },
      ),
    ],
    signals: [
      sg("s1", "2016-05-04", "Widespread non-axial pain", -1, "d1", "widespread_pain"),
      sg(
        "s2",
        "2017-02-09",
        "Chronic back pain, onset under 45, two providers",
        2,
        "d2",
        "back_pain_onset_u45",
      ),
      sg("s3", "2017-09-12", "Repeat NSAID fills", 1, "d3", "nsaid_repeat_fills"),
      sg(
        "s4",
        "2018-04-18",
        "CRP and ESR normal",
        -1,
        "d4",
        "labs_normal",
        "Normal labs do not rule out axSpA.",
      ),
      sg(
        "s5",
        "2018-10-30",
        "Care-seeking pattern: 5 visits, 4 provider types, 2 years",
        1,
        "d5",
        "care_seeking_pattern",
      ),
      sg("s6", "2019-03-11", "Enthesitis-type code (M76.6)", 1, "d6", "enthesitis_code"),
      sg(
        "s7",
        "2020-06-22",
        "Morning stiffness reported (about 45 minutes)",
        1,
        "d7",
        "intake_morning_stiffness",
      ),
      sg("s8", "2020-06-22", "Family history of axSpA reported", 1, "d7", "intake_family_history"),
      sg("s9", "2020-06-22", "Poor NSAID response reported", -1, "d7", "poor_nsaid_response"),
    ],
    facts: [
      {
        text: "Normal labs, a poor NSAID response and widespread pain were each on file in a different year. Together they hold this pattern at Moderate at most.",
        evs: ["d1", "d4", "d7"],
      },
      {
        text: "Back pain, naproxen fills and an Achilles code were each real, but they sit alongside whole-body aching and poor sleep from 2016.",
        evs: ["d2", "d3", "d6"],
      },
    ],
  },
];

function scoreAt(p, asOf) {
  const months = monthsBetween(p.earliest, asOf);
  const sigs = p.signals.filter((s) => s.date <= asOf);
  const forS = sigs
    .filter((s) => s.pts > 0)
    .sort((a, b) => b.pts - a.pts || a.date.localeCompare(b.date));
  const againstS = sigs.filter((s) => s.pts < 0).sort((a, b) => a.date.localeCompare(b.date));
  const pos = forS.reduce((n, s) => n + s.pts, 0);
  const neg = againstS.reduce((n, s) => n + s.pts, 0);
  const total = pos + neg;
  let tier,
    capped = false;
  if (months < PACK.sufficiencyMonths) tier = "Insufficient history";
  else {
    tier = total >= PACK.high ? "High" : total >= PACK.moderate ? "Moderate" : "Low";
    if (tier === "High" && againstS.length >= 3) {
      tier = "Moderate";
      capped = true;
    }
  }
  return { asOf, months, forS, againstS, pos, neg, total, tier, capped };
}

function runReplay(p) {
  const dates = new Set(p.signals.map((s) => s.date));
  const suff = addMonths(p.earliest, PACK.sufficiencyMonths);
  if (suff <= p.end) dates.add(suff);
  let prev = scoreAt(p, p.earliest).tier,
    firstMod = null,
    firstHigh = null;
  const steps = [...dates].sort().map((d) => {
    const r = scoreAt(p, d);
    const reaches = [];
    if (!firstMod && TIER_RANK[r.tier] >= 1) {
      firstMod = d;
      reaches.push("Moderate");
    }
    if (!firstHigh && r.tier === "High") {
      firstHigh = d;
      reaches.push("High");
    }
    const step = {
      date: d,
      tier: r.tier,
      prev,
      total: r.total,
      added: p.signals.filter((s) => s.date === d),
      reaches,
      sufficiency: d === suff,
    };
    prev = r.tier;
    return step;
  });
  return { steps, firstMod, firstHigh, suff, startTier: scoreAt(p, p.earliest).tier };
}

function gapsOf(p) {
  const evs = [...p.events].sort((a, b) => a.date.localeCompare(b.date)),
    out = [];
  for (let i = 0; i < evs.length - 1; i++) {
    const m = monthsBetween(evs[i].date, evs[i + 1].date);
    if (m >= 12) out.push({ start: evs[i].date, end: evs[i + 1].date, months: m });
  }
  return out;
}

const CSS = `
.oy-root *{box-sizing:border-box}
.oy-root button,.oy-root input,.oy-root select{font:inherit;color:inherit}
.oy-btn{cursor:pointer;transition:background-color 180ms ease,color 180ms ease,border-color 180ms ease,opacity 180ms ease}
.oy-btn:hover{border-color:var(--oy-fg)!important}
.oy-btn-fill:hover{opacity:.86}
.oy-btn:focus-visible,.oy-field:focus-visible{outline:2px solid var(--oy-fg);outline-offset:2px}
.oy-link:hover{text-decoration:underline}
.oy-g3{display:grid;grid-template-columns:1fr;gap:16px}
@media(min-width:900px){.oy-g3{grid-template-columns:repeat(3,minmax(0,1fr))}.oy-span2{grid-column:span 2}}
.oy-year{display:grid;grid-template-columns:1fr;gap:12px;padding:16px 0;border-top:1px solid var(--oy-hair)}
@media(min-width:900px){.oy-year{grid-template-columns:72px minmax(0,1fr) minmax(0,1fr);gap:24px}.oy-capm{display:none!important}.oy-left{border-right:1px solid var(--oy-hair);padding-right:24px}}
.oy-card{background:var(--oy-surface);border:1px solid var(--oy-hair);border-radius:40px;padding:24px}
@media(min-width:900px){.oy-card{padding:24px 40px}}
.oy-enter{animation:oy-in 500ms ease both}
.oy-slide{animation:oy-slide 300ms ease both}
.oy-pulse{animation:oy-pulse 1.6s ease-in-out infinite}
.oy-ribbon>div{transition:width 500ms ease}
.oy-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.oy-range{width:100%;height:44px;accent-color:var(--oy-fg);cursor:pointer}
@keyframes oy-in{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
@keyframes oy-slide{from{opacity:0;transform:translateX(40px)}to{opacity:1;transform:none}}
@keyframes oy-pulse{0%,100%{opacity:.45}50%{opacity:1}}
@media (prefers-reduced-motion:reduce){.oy-root *{animation:none!important;transition:none!important}}
`;

export default function Screen() {
  const navigate = useNavigate();
  const [role, setRole] = React.useState("demo-viewer");
  const [pKey, setPKey] = React.useState(PERSONAS[0].key);
  const initRep = React.useMemo(() => runReplay(PERSONAS[0]), []);
  const [asOf, setAsOf] = React.useState(initRep.firstHigh || initRep.firstMod || PERSONAS[0].end);
  const [draft, setDraft] = React.useState(
    initRep.firstHigh || initRep.firstMod || PERSONAS[0].end,
  );
  const [loading, setLoading] = React.useState(true);
  const [src, setSrc] = React.useState(null);
  const [live, setLive] = React.useState(null);
  const [refusal, setRefusal] = React.useState(false);
  const [check, setCheck] = React.useState(null);
  const trigger = React.useRef(null);
  const closeRef = React.useRef(null);
  const panelRef = React.useRef(null);

  const p = PERSONAS.find((x) => x.key === pKey);
  const rep = React.useMemo(() => runReplay(p), [p]);
  const gaps = React.useMemo(() => gapsOf(p), [p]);
  const cur = scoreAt(p, asOf);
  const isThin = !!p.unreachable;

  React.useEffect(() => {
    if (!loading) return undefined;
    const t = setTimeout(() => setLoading(false), 500);
    return () => clearTimeout(t);
  }, [loading, pKey]);

  React.useEffect(() => {
    let alive = true;
    setLive(null);
    Promise.resolve()
      .then(() =>
        api.GET("/api/patients/{patient_id}/replay", {
          params: { path: { patient_id: pKey } },
        }),
      )
      .then((res) => {
        const d = res && res.data;
        if (alive && d && Array.isArray(d.earliestTiers)) setLive(d);
      })
      .catch(() => {});
    return () => {
      alive = false;
    };
  }, [pKey]);

  React.useEffect(() => {
    if (src && closeRef.current) closeRef.current.focus();
  }, [src]);

  const fgv = "var(--oy-fg)";
  const muted = "var(--oy-muted)";
  const hair = "var(--oy-hair)";

  const selectPersona = (k) => {
    if (k === pKey) return;
    const np = PERSONAS.find((x) => x.key === k);
    const r = runReplay(np);
    const start = r.firstHigh || r.firstMod || np.end;
    setPKey(k);
    setAsOf(start);
    setDraft(start);
    setCheck(null);
    setSrc(null);
    setLoading(true);
  };
  const jump = (d) => {
    setAsOf(d);
    setDraft(d);
    setCheck(null);
  };
  const onDraft = (v) => {
    setDraft(v);
    if (/^\d{4}-\d{2}-\d{2}$/.test(v) && v >= p.earliest && v <= p.end) {
      setAsOf(v);
      setCheck(null);
    }
  };
  let draftErr = "";
  if (!/^\d{4}-\d{2}-\d{2}$/.test(draft))
    draftErr =
      "Enter a full date, for example " +
      toIso(
        toMs(p.earliest) + 400 * 86400000 > toMs(p.end)
          ? toMs(p.end)
          : toMs(p.earliest) + 400 * 86400000,
      ) +
      ".";
  else if (draft < p.earliest)
    draftErr =
      "That is before the first reachable item (" +
      fmt(p.earliest) +
      "), so there was nothing to score. Your date is kept; pick " +
      fmt(p.earliest) +
      " or later.";
  else if (draft > p.end)
    draftErr =
      "The replay for " +
      p.name +
      " ends on " +
      fmt(p.end) +
      ". Your date is kept; pick a date on or before it.";

  const totalDays = Math.round((toMs(p.end) - toMs(p.earliest)) / 86400000);
  const offset = Math.round((toMs(asOf) - toMs(p.earliest)) / 86400000);
  const pct = (d) =>
    Math.max(
      0,
      Math.min(100, ((toMs(d) - toMs(p.earliest)) / (toMs(p.end) - toMs(p.earliest))) * 100),
    );

  const runCheck = () => {
    const sig = (r) =>
      r.tier +
      "|" +
      r.total +
      "|" +
      r.forS
        .concat(r.againstS)
        .map((s) => s.id)
        .join(",");
    const a = sig(scoreAt(p, asOf)),
      b = sig(scoreAt(p, asOf));
    setCheck({
      key: pKey + asOf,
      same: a === b,
      tier: cur.tier,
      n: cur.forS.length + cur.againstS.length,
    });
  };

  const openSrc = (id, e) => {
    trigger.current = e.currentTarget;
    setSrc(id);
  };
  const closeSrc = () => {
    setSrc(null);
    const t = trigger.current;
    if (t && t.focus) setTimeout(() => t.focus(), 0);
  };
  const onPanelKey = (e) => {
    if (e.key === "Escape") {
      e.stopPropagation();
      closeSrc();
      return;
    }
    if (e.key === "Tab" && panelRef.current) {
      const f = panelRef.current.querySelectorAll("button,[href],input,select");
      if (!f.length) return;
      const first = f[0],
        last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    }
  };
  const srcEv = src ? p.events.find((x) => x.id === src) : null;

  const pill = {
    display: "inline-flex",
    alignItems: "center",
    gap: 8,
    padding: "8px 12px",
    borderRadius: 9999,
    border: "1px solid " + hair,
    fontSize: 13,
    lineHeight: "16px",
    whiteSpace: "nowrap",
  };
  const btnBase = {
    display: "inline-flex",
    alignItems: "center",
    justifyContent: "center",
    gap: 8,
    minHeight: 44,
    padding: "12px 20px",
    borderRadius: 9999,
    fontSize: 15,
    lineHeight: "20px",
    background: "transparent",
    border: "1px solid " + muted,
    color: fgv,
  };
  const btnFill = {
    ...btnBase,
    background: fgv,
    color: "var(--oy-bg)",
    border: "1px solid " + fgv,
    fontWeight: 600,
  };
  const label13 = { fontSize: 13, lineHeight: "20px", color: muted };

  const tierStyle = (t) => {
    if (t === "High") return { background: fgv, color: "var(--oy-bg)", border: "1px solid " + fgv };
    if (t === "Moderate")
      return {
        background: "color-mix(in srgb, var(--oy-fg) 22%, transparent)",
        color: fgv,
        border: "1px solid " + fgv,
      };
    if (t === "Low") return { background: "transparent", color: fgv, border: "1px solid " + muted };
    return { background: "transparent", color: fgv, border: "1px dashed " + fgv };
  };
  const ribbonStyle = (t) => {
    if (t === "High") return { background: fgv };
    if (t === "Moderate")
      return { background: "color-mix(in srgb, var(--oy-fg) 55%, transparent)" };
    if (t === "Low") return { background: "color-mix(in srgb, var(--oy-fg) 20%, transparent)" };
    return {
      backgroundImage:
        "repeating-linear-gradient(90deg, color-mix(in srgb, var(--oy-fg) 50%, transparent) 0 4px, transparent 4px 8px)",
    };
  };
  const tierChip = (t, size) => (
    <span
      style={{
        ...pill,
        ...tierStyle(t),
        fontSize: size === "lg" ? 24 : 13,
        lineHeight: size === "lg" ? "32px" : "16px",
        padding: size === "lg" ? "8px 24px" : "8px 12px",
        fontWeight: 600,
      }}
    >
      {t === "High" && (
        <Icons.AlertCircle
          aria-hidden="true"
          style={{ width: size === "lg" ? 24 : 16, height: size === "lg" ? 24 : 16 }}
        />
      )}
      {t === "Insufficient history" && (
        <Icons.Clock
          aria-hidden="true"
          style={{ width: size === "lg" ? 24 : 16, height: size === "lg" ? 24 : 16 }}
        />
      )}
      {t}
    </span>
  );
  const tagChips = (tags) =>
    tags.map((t) => (
      <span key={t} style={{ ...pill, padding: "4px 12px", color: fgv }}>
        {t}
      </span>
    ));
  const srcBtn = (text, id, aria) => (
    <button
      type="button"
      className="oy-btn oy-link"
      aria-label={aria}
      onClick={(e) => openSrc(id, e)}
      style={{
        background: "none",
        border: "1px solid transparent",
        padding: 0,
        textAlign: "left",
        color: fgv,
        fontSize: 15,
        lineHeight: "24px",
        textDecoration: "underline",
        textUnderlineOffset: 4,
        textDecorationColor: muted,
      }}
    >
      {text}
    </button>
  );
  const evOf = (id) => p.events.find((x) => x.id === id);

  const lead = (() => {
    if (!p.dx) return null;
    const from = rep.firstHigh || rep.firstMod;
    if (!from) return null;
    return {
      from,
      tier: rep.firstHigh ? "High" : "Moderate",
      months: monthsBetween(from, p.dx),
      fromMod: rep.firstMod ? monthsBetween(rep.firstMod, p.dx) : null,
    };
  })();

  // year rows
  const leftItems = [
    ...p.events.map((e) => ({ t: "ev", date: e.date, e })),
    ...gaps.map((g) => ({ t: "gap", date: g.start, g })),
  ].sort((a, b) => a.date.localeCompare(b.date) || (a.t === "gap" ? 1 : -1));
  const y0 = +p.earliest.slice(0, 4),
    y1 = +p.end.slice(0, 4);
  const years = [];
  for (let y = y0; y <= y1; y++) {
    const l = leftItems.filter((i) => +i.date.slice(0, 4) === y);
    const r = rep.steps.filter((s) => +s.date.slice(0, 4) === y);
    if (l.length || r.length) years.push({ y, l, r });
  }

  // needs
  const needs = [];
  if (cur.months < PACK.sufficiencyMonths)
    needs.push(
      "At least " +
        PACK.sufficiencyMonths +
        " months of reachable history (" +
        span(cur.months) +
        " reachable as of this date)",
    );
  if (p.needNote) needs.push(p.needNote);
  if (!p.events.some((e) => e.kind === "intake" && e.date <= asOf))
    needs.push("A completed symptom intake");
  if (!p.events.some((e) => e.kind === "lab" && e.date <= asOf))
    needs.push("A CRP or HLA-B27 result");

  const tiersPresent = isThin
    ? ["Insufficient history"]
    : ["Insufficient history", "Low", "Moderate", "High"];
  const ribbonPts = [{ date: p.earliest, tier: rep.startTier }, ...rep.steps];
  const rootStyle = {
    "--oy-bg": "var(--brand-bg, " + brand.backgroundColor + ")",
    "--oy-fg": "var(--brand-fg, white)",
    "--oy-muted": "color-mix(in srgb, var(--oy-fg) 72%, var(--oy-bg))",
    "--oy-hair": "color-mix(in srgb, var(--oy-fg) 20%, var(--oy-bg))",
    "--oy-surface": brand.primaryColor,
    background: "var(--oy-bg)",
    color: "var(--oy-fg)",
    fontFamily: brand.fontBody,
    fontSize: 15,
    lineHeight: "24px",
    minHeight: "100%",
  };
  const roleLabel = role === "clinician" ? "Clinician" : "Demo viewer";
  const jumpTarget = rep.firstHigh
    ? { d: rep.firstHigh, l: "Jump to first High" }
    : rep.firstMod
      ? { d: rep.firstMod, l: "Jump to first Moderate" }
      : null;

  const statCard = (title, big, hint, action) => (
    <div className="oy-card oy-enter" style={{ display: "flex", flexDirection: "column", gap: 12 }}>
      <p style={{ ...label13, margin: 0 }}>{title}</p>
      <p
        style={{
          margin: 0,
          fontSize: 28,
          lineHeight: "36px",
          fontWeight: 600,
          fontVariantNumeric: "tabular-nums",
        }}
      >
        {big}
      </p>
      <p style={{ margin: 0, fontSize: 13, lineHeight: "20px", color: muted }}>{hint}</p>
      {action}
    </div>
  );

  return (
    <div className="oy-root" style={rootStyle}>
      <style>{CSS}</style>
      <div style={{ maxWidth: 1440, margin: "0 auto", padding: "24px 16px 40px" }}>
        {live && (
          <section aria-label="Earliest tiers from the engine" style={{ marginBottom: 24 }}>
            {live.earliestTiers.map((t) => (
              <div key={t.tier} data-tier={t.tier}>
                <p>{t.statement}</p>
                {t.reached && t.date && (
                  <p>
                    {t.tier}: {t.date}
                  </p>
                )}
                <ul>
                  {t.evidence.map((e, i) => (
                    <li key={e.key || i}>{e.name}</li>
                  ))}
                </ul>
              </div>
            ))}
            <p data-lead-time>{live.leadTimeStatement}</p>
            {live.leadTimeYears != null && live.leadTimeMonths != null && (
              <p>
                Lead time: {live.leadTimeYears} years {live.leadTimeMonths} months
              </p>
            )}
            {(live.unconnectedFacts || []).length > 0 && (
              <div>
                <p>Facts nobody connected</p>
                <ul>
                  {live.unconnectedFacts.map((f, i) => (
                    <li key={i}>
                      {f.description}
                      {(f.sourceLinks || []).map((s) => (
                        <a
                          key={s.sourceType + s.sourceRefId}
                          href={`/api/sources/${s.sourceType}/${s.sourceRefId}`}
                          style={{ marginLeft: 8 }}
                        >
                          {s.tag}
                        </a>
                      ))}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </section>
        )}
        {/* Header */}
        <header
          style={{
            display: "flex",
            flexWrap: "wrap",
            justifyContent: "space-between",
            alignItems: "flex-start",
            gap: 24,
            marginBottom: 24,
          }}
        >
          <div style={{ maxWidth: 720 }}>
            <span style={{ ...pill, marginBottom: 16 }}>
              <Icons.FileText aria-hidden="true" style={{ width: 16, height: 16 }} />
              Synthetic demonstration data · dataset v0.1 test split
            </span>
            <h1
              style={{
                margin: 0,
                fontSize: 28,
                lineHeight: "36px",
                fontWeight: 700,
                letterSpacing: "-0.01em",
              }}
            >
              Odyssey replay
            </h1>
            <p style={{ margin: "8px 0 0", color: muted }}>
              What happened to {p.name}, next to the date each tier would first have fired using
              only the data available on that day.
            </p>
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: 8, alignItems: "flex-end" }}>
            <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
              <UI.Avatar name="Jordan Ellis" />
              <div>
                <p style={{ margin: 0, fontSize: 15, lineHeight: "20px", fontWeight: 600 }}>
                  Jordan Ellis
                </p>
                <p style={{ margin: 0, fontSize: 13, lineHeight: "20px", color: muted }}>
                  Signed in as <strong style={{ color: fgv }}>{roleLabel}</strong>
                </p>
              </div>
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <label htmlFor="oy-role" style={label13}>
                Preview as
              </label>
              <select
                id="oy-role"
                className="oy-field"
                value={role}
                onChange={(e) => {
                  setRole(e.target.value);
                  setRefusal(false);
                }}
                style={{
                  minHeight: 44,
                  padding: "8px 16px",
                  borderRadius: 9999,
                  background: "var(--oy-surface)",
                  border: "1px solid " + muted,
                  fontSize: 13,
                }}
              >
                <option value="demo-viewer">Demo viewer</option>
                <option value="clinician">Clinician</option>
              </select>
            </div>
            <button
              type="button"
              className="oy-btn"
              style={btnBase}
              onClick={() => {
                if (role === "clinician") navigate("case-summary");
                else setRefusal(true);
              }}
            >
              {role === "clinician" ? "Open case summary" : "Case summary · clinicians only"}
              {role === "clinician" ? (
                <Icons.ArrowRight aria-hidden="true" style={{ width: 16, height: 16 }} />
              ) : (
                <Icons.AlertCircle aria-hidden="true" style={{ width: 16, height: 16 }} />
              )}
            </button>
          </div>
        </header>

        {refusal && role !== "clinician" && (
          <div
            role="alert"
            className="oy-card oy-enter"
            style={{ marginBottom: 24, borderStyle: "dashed", borderColor: fgv }}
          >
            <h2 style={{ margin: 0, fontSize: 24, lineHeight: "32px", fontWeight: 700 }}>
              Case summaries are for clinician accounts
            </h2>
            <p style={{ margin: "8px 0 16px", color: muted, maxWidth: 640 }}>
              You are signed in as a demo viewer, so this replay is the view your role opens.
              Nothing from the case summary has been loaded. To read a case, ask the team to sign
              you in with a clinician account.
            </p>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
              <button
                type="button"
                className="oy-btn oy-btn-fill"
                style={btnFill}
                onClick={() => setRefusal(false)}
              >
                Stay on the replay
              </button>
              <button
                type="button"
                className="oy-btn"
                style={btnBase}
                onClick={() => navigate("sign-in")}
              >
                Switch account
              </button>
            </div>
          </div>
        )}

        {/* Persona picker */}
        <section aria-labelledby="oy-persona" style={{ marginBottom: 24 }}>
          <h2 id="oy-persona" className="oy-sr">
            Choose a persona
          </h2>
          <div
            role="group"
            aria-labelledby="oy-persona"
            style={{ display: "flex", flexWrap: "wrap", gap: 8 }}
          >
            {PERSONAS.map((x) => {
              const on = x.key === pKey;
              return (
                <button
                  key={x.key}
                  type="button"
                  className={"oy-btn" + (on ? " oy-btn-fill" : "")}
                  aria-pressed={on}
                  onClick={() => selectPersona(x.key)}
                  style={{
                    ...(on ? btnFill : btnBase),
                    flexDirection: "column",
                    gap: 0,
                    padding: "8px 20px",
                    alignItems: "flex-start",
                  }}
                >
                  <span style={{ fontWeight: 600 }}>{x.name}</span>
                  <span style={{ fontSize: 13, lineHeight: "16px", opacity: on ? 1 : 0.8 }}>
                    {x.key}
                  </span>
                </button>
              );
            })}
          </div>
          <p style={{ ...label13, margin: "12px 0 0" }}>
            {p.full} · born {fmt(p.born)} · {p.cohort} · reachable history from {fmt(p.earliest)}
          </p>
        </section>

        {loading ? (
          <div role="status" aria-live="polite" className="oy-card" style={{ marginBottom: 24 }}>
            <p style={{ margin: "0 0 16px", fontSize: 24, lineHeight: "32px", fontWeight: 700 }}>
              Replaying {span(monthsBetween(p.earliest, p.end))} of {p.name}'s history
            </p>
            <p style={{ margin: "0 0 24px", color: muted }}>
              Scoring each date with pack {PACK.name} v{PACK.version}, using only items dated on or
              before it.
            </p>
            <div className="oy-g3">
              {[0, 1, 2].map((i) => (
                <div
                  key={i}
                  className="oy-pulse"
                  style={{
                    height: 96,
                    borderRadius: 40,
                    border: "1px solid " + hair,
                    animationDelay: i * 180 + "ms",
                  }}
                />
              ))}
            </div>
          </div>
        ) : (
          <>
            {/* Result cards */}
            <section aria-labelledby="oy-results" style={{ marginBottom: 24 }}>
              <h2 id="oy-results" className="oy-sr">
                Replay result for {p.name}
              </h2>
              <div className="oy-g3">
                {isThin ? (
                  <>
                    {statCard(
                      "Tier at every date in the replay",
                      "Insufficient history",
                      "Reachable history is " +
                        span(monthsBetween(p.earliest, p.end)) +
                        "; the pack needs " +
                        PACK.sufficiencyMonths +
                        " months before it will score. A thin record is never read as reassurance.",
                    )}
                    {statCard(
                      "Reachable history",
                      span(monthsBetween(p.earliest, p.end)),
                      "Earliest reachable item: " +
                        fmt(p.earliest) +
                        ". Scoring could begin on " +
                        fmt(rep.suff) +
                        " if no earlier records are found.",
                    )}
                    <div
                      className="oy-card oy-enter"
                      style={{ background: fgv, color: "var(--oy-bg)", borderColor: fgv }}
                    >
                      <p style={{ margin: 0, fontSize: 13, lineHeight: "20px" }}>What we need</p>
                      <ul
                        style={{
                          margin: "12px 0 0",
                          padding: 0,
                          listStyle: "none",
                          display: "flex",
                          flexDirection: "column",
                          gap: 8,
                        }}
                      >
                        {[p.needNote, "A completed symptom intake", "A CRP or HLA-B27 result"].map(
                          (n) => (
                            <li key={n} style={{ display: "flex", gap: 8 }}>
                              <Icons.ChevronRight
                                aria-hidden="true"
                                style={{ width: 16, height: 16, flex: "none", marginTop: 4 }}
                              />
                              {n}
                            </li>
                          ),
                        )}
                      </ul>
                    </div>
                  </>
                ) : (
                  <>
                    {statCard(
                      "First reaches Moderate",
                      rep.firstMod ? fmt(rep.firstMod) : "Not reached",
                      rep.firstMod
                        ? scoreAt(p, rep.firstMod).forS.length +
                            " supporting items were on file that day."
                        : "No date in the replay reaches " + PACK.moderate + " points.",
                      rep.firstMod && (
                        <button
                          type="button"
                          className="oy-btn"
                          style={{ ...btnBase, alignSelf: "flex-start" }}
                          onClick={() => jump(rep.firstMod)}
                        >
                          Score as of this date
                        </button>
                      ),
                    )}
                    {statCard(
                      "First reaches High",
                      rep.firstHigh ? fmt(rep.firstHigh) : "Never reached",
                      rep.firstHigh
                        ? scoreAt(p, rep.firstHigh).forS.length +
                            " supporting items were on file that day."
                        : p.signals.some((s) => s.pts < 0)
                          ? "Counter-evidence held this pattern below High (" +
                            PACK.high +
                            " points)."
                          : "No date in the replay reaches " + PACK.high + " points.",
                      rep.firstHigh && (
                        <button
                          type="button"
                          className="oy-btn"
                          style={{ ...btnBase, alignSelf: "flex-start" }}
                          onClick={() => jump(rep.firstHigh)}
                        >
                          Score as of this date
                        </button>
                      ),
                    )}
                    <div
                      className="oy-card oy-enter"
                      style={{
                        background: fgv,
                        color: "var(--oy-bg)",
                        borderColor: fgv,
                        display: "flex",
                        flexDirection: "column",
                        gap: 12,
                      }}
                    >
                      <p style={{ margin: 0, fontSize: 13, lineHeight: "20px" }}>
                        {lead ? "Lead time at " + lead.tier : "Lead time"}
                      </p>
                      <p
                        style={{
                          margin: 0,
                          fontSize: 28,
                          lineHeight: "36px",
                          fontWeight: 700,
                          fontVariantNumeric: "tabular-nums",
                        }}
                      >
                        {lead ? span(lead.months) : "Not applicable"}
                      </p>
                      <p style={{ margin: 0, fontSize: 13, lineHeight: "20px" }}>
                        {lead
                          ? "From " +
                            fmt(lead.from) +
                            " to the simulated diagnosis on " +
                            fmt(p.dx) +
                            "." +
                            (lead.tier === "High" && lead.fromMod !== null
                              ? " From first Moderate: " + span(lead.fromMod) + "."
                              : "")
                          : p.dx
                            ? "No tier fires before the simulated diagnosis."
                            : "The dataset holds no simulated diagnosis date for " +
                              p.name +
                              ", so there is no odyssey to shorten."}
                      </p>
                      {lead && lead.months >= 24 && (
                        <span
                          style={{
                            ...pill,
                            alignSelf: "flex-start",
                            borderColor: "var(--oy-bg)",
                            color: "var(--oy-bg)",
                          }}
                        >
                          <Icons.Check aria-hidden="true" style={{ width: 16, height: 16 }} />
                          At least 2 years ahead of diagnosis
                        </span>
                      )}
                    </div>
                  </>
                )}
              </div>
            </section>

            {/* Ruler + as-of controls */}
            <section aria-labelledby="oy-ruler" className="oy-card" style={{ marginBottom: 24 }}>
              <h2
                id="oy-ruler"
                style={{ margin: 0, fontSize: 24, lineHeight: "32px", fontWeight: 700 }}
              >
                Tier ribbon, {fmt(p.earliest)} to {fmt(p.end)}
              </h2>
              <p style={{ margin: "8px 0 24px", color: muted, maxWidth: 720 }}>
                Each stretch shows the tier the engine would have held on those days. Move the as-of
                date to replay the score from any point in the history.
              </p>

              <div style={{ position: "relative", height: 136, margin: "0 12px" }}>
                {lead && (
                  <div
                    style={{
                      position: "absolute",
                      top: 0,
                      left: pct(lead.from) + "%",
                      width: Math.max(0, 100 - pct(lead.from)) + "%",
                      height: 24,
                      borderTop: "1px solid " + fgv,
                      borderLeft: "1px solid " + fgv,
                      borderRight: "1px solid " + fgv,
                    }}
                  >
                    <span
                      style={{
                        position: "absolute",
                        top: -2,
                        left: "50%",
                        transform: "translate(-50%,-50%)",
                        background: "var(--oy-surface)",
                        padding: "0 8px",
                        fontSize: 13,
                        lineHeight: "16px",
                        whiteSpace: "nowrap",
                        fontWeight: 600,
                      }}
                    >
                      Lead time {span(lead.months)}
                    </span>
                  </div>
                )}
                {[
                  rep.firstMod && !isThin && { k: "M", l: "First Moderate", d: rep.firstMod },
                  rep.firstHigh && { k: "H", l: "First High", d: rep.firstHigh },
                  p.dx && { k: "Dx", l: "Simulated diagnosis", d: p.dx },
                ]
                  .filter(Boolean)
                  .map((m) => (
                    <span
                      key={m.k}
                      title={m.l + " · " + fmt(m.d)}
                      style={{
                        position: "absolute",
                        top: 36,
                        left: pct(m.d) + "%",
                        transform: "translateX(-50%)",
                        minWidth: 28,
                        height: 28,
                        padding: "0 8px",
                        borderRadius: 9999,
                        border: "1px solid " + fgv,
                        background: m.k === "Dx" ? fgv : "var(--oy-surface)",
                        color: m.k === "Dx" ? "var(--oy-bg)" : fgv,
                        fontSize: 13,
                        lineHeight: "26px",
                        textAlign: "center",
                        fontWeight: 600,
                      }}
                    >
                      <span aria-hidden="true">{m.k}</span>
                      <span className="oy-sr">
                        {m.l}, {fmt(m.d)}
                      </span>
                    </span>
                  ))}
                <div
                  className="oy-ribbon"
                  style={{
                    position: "absolute",
                    top: 72,
                    left: 0,
                    right: 0,
                    height: 16,
                    borderRadius: 9999,
                    overflow: "hidden",
                    display: "flex",
                    border: "1px solid " + hair,
                  }}
                  role="img"
                  aria-label={
                    "Tier over time for " +
                    p.name +
                    ": " +
                    ribbonPts.map((s) => s.tier + " from " + fmt(s.date)).join(", ")
                  }
                >
                  {ribbonPts.map((s, i) => {
                    const next = ribbonPts[i + 1] ? ribbonPts[i + 1].date : p.end;
                    const w = pct(next) - pct(s.date);
                    return w > 0 ? (
                      <div
                        key={s.date + i}
                        style={{ width: w + "%", height: "100%", ...ribbonStyle(s.tier) }}
                      />
                    ) : null;
                  })}
                </div>
                <div
                  style={{
                    position: "absolute",
                    top: 64,
                    left: pct(asOf) + "%",
                    width: 0,
                    height: 32,
                    borderLeft: "2px solid " + fgv,
                    transition: "left 180ms ease",
                  }}
                  aria-hidden="true"
                />
                <span
                  style={{
                    position: "absolute",
                    top: 100,
                    left: pct(asOf) + "%",
                    transform:
                      pct(asOf) > 85
                        ? "translateX(-100%)"
                        : pct(asOf) < 15
                          ? "none"
                          : "translateX(-50%)",
                    fontSize: 13,
                    lineHeight: "20px",
                    whiteSpace: "nowrap",
                    fontWeight: 600,
                    transition: "left 180ms ease",
                  }}
                >
                  ▲ As of {fmt(asOf)}
                </span>
              </div>
              <ul
                style={{
                  listStyle: "none",
                  display: "flex",
                  flexWrap: "wrap",
                  gap: 16,
                  margin: "8px 0 24px",
                  padding: 0,
                }}
                aria-label="Ribbon key"
              >
                {tiersPresent.map((t) => (
                  <li
                    key={t}
                    style={{
                      display: "flex",
                      alignItems: "center",
                      gap: 8,
                      fontSize: 13,
                      lineHeight: "20px",
                    }}
                  >
                    <span
                      aria-hidden="true"
                      style={{
                        width: 24,
                        height: 12,
                        borderRadius: 9999,
                        border: "1px solid " + hair,
                        display: "inline-block",
                        ...ribbonStyle(t),
                      }}
                    />
                    {t}
                  </li>
                ))}
              </ul>

              <div
                style={{ borderTop: "1px solid " + hair, paddingTop: 24, display: "grid", gap: 16 }}
              >
                <div
                  style={{ display: "flex", flexWrap: "wrap", gap: 16, alignItems: "flex-start" }}
                >
                  <div style={{ flex: "0 0 auto" }}>
                    <label
                      htmlFor="oy-asof"
                      style={{ ...label13, display: "block", marginBottom: 4 }}
                    >
                      As-of date
                    </label>
                    <input
                      id="oy-asof"
                      type="date"
                      className="oy-field"
                      value={draft}
                      min={p.earliest}
                      max={p.end}
                      onChange={(e) => onDraft(e.target.value)}
                      aria-invalid={draftErr ? "true" : "false"}
                      aria-describedby={draftErr ? "oy-asof-err" : undefined}
                      style={{
                        minHeight: 44,
                        padding: "8px 20px",
                        borderRadius: 40,
                        background: "var(--oy-surface)",
                        border: "1px solid " + (draftErr ? fgv : muted),
                        fontVariantNumeric: "tabular-nums",
                        colorScheme: "dark",
                      }}
                    />
                  </div>
                  <div style={{ flex: "1 1 280px", minWidth: 0 }}>
                    <label
                      htmlFor="oy-slider"
                      style={{ ...label13, display: "block", marginBottom: 4 }}
                    >
                      Drag through the history
                    </label>
                    <input
                      id="oy-slider"
                      className="oy-range oy-field"
                      type="range"
                      min={0}
                      max={totalDays}
                      step={1}
                      value={Math.max(0, Math.min(totalDays, offset))}
                      aria-valuetext={fmt(asOf)}
                      onChange={(e) =>
                        jump(toIso(toMs(p.earliest) + Number(e.target.value) * 86400000))
                      }
                    />
                  </div>
                </div>
                {draftErr && (
                  <p
                    id="oy-asof-err"
                    role="alert"
                    style={{
                      margin: 0,
                      padding: "12px 20px",
                      border: "1px solid " + fgv,
                      borderRadius: 40,
                      fontSize: 13,
                      lineHeight: "20px",
                    }}
                  >
                    <Icons.AlertCircle
                      aria-hidden="true"
                      style={{
                        width: 16,
                        height: 16,
                        display: "inline",
                        verticalAlign: "-3px",
                        marginRight: 8,
                      }}
                    />
                    {draftErr}
                  </p>
                )}
                <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
                  {jumpTarget && (
                    <button
                      type="button"
                      className="oy-btn oy-btn-fill"
                      style={btnFill}
                      onClick={() => jump(jumpTarget.d)}
                    >
                      {jumpTarget.l}
                    </button>
                  )}
                  <button
                    type="button"
                    className="oy-btn"
                    style={btnBase}
                    onClick={() => jump(p.earliest)}
                  >
                    Start of history
                  </button>
                  <button
                    type="button"
                    className="oy-btn"
                    style={btnBase}
                    onClick={() => jump(p.end)}
                  >
                    {p.dx ? "Diagnosis day" : "Latest data"}
                  </button>
                </div>
              </div>
            </section>

            {/* As-of result */}
            <section aria-labelledby="oy-asof-h" style={{ marginBottom: 24 }}>
              <h2
                id="oy-asof-h"
                style={{ margin: "0 0 16px", fontSize: 24, lineHeight: "32px", fontWeight: 700 }}
              >
                Scored as of {fmt(asOf)}
              </h2>
              <div className="oy-g3">
                <div
                  className="oy-card"
                  key={"t" + asOf + pKey}
                  style={{ display: "flex", flexDirection: "column", gap: 16 }}
                >
                  <p style={{ ...label13, margin: 0 }}>Tier on this date</p>
                  <div>{tierChip(cur.tier, "lg")}</div>
                  {cur.tier === "Insufficient history" ? (
                    <p style={{ margin: 0, color: muted }}>
                      Only {span(cur.months)} of history was reachable. The pack needs{" "}
                      {PACK.sufficiencyMonths} months before it scores, so no Low, Moderate or High
                      is shown for this date.
                    </p>
                  ) : (
                    <>
                      <p style={{ margin: 0, fontVariantNumeric: "tabular-nums" }}>
                        <strong>{cur.total} points</strong>{" "}
                        <span style={{ color: muted }}>
                          = {cur.pos} from evidence for − {Math.abs(cur.neg)} from evidence against
                        </span>
                      </p>
                      <div
                        aria-hidden="true"
                        style={{
                          position: "relative",
                          height: 12,
                          borderRadius: 9999,
                          border: "1px solid " + muted,
                        }}
                      >
                        <div
                          style={{
                            height: "100%",
                            width: Math.max(0, Math.min(100, (cur.total / 12) * 100)) + "%",
                            background: fgv,
                            borderRadius: 9999,
                            transition: "width 300ms ease",
                          }}
                        />
                        {[PACK.moderate, PACK.high].map((t) => (
                          <span
                            key={t}
                            style={{
                              position: "absolute",
                              top: -4,
                              left: (t / 12) * 100 + "%",
                              height: 18,
                              borderLeft: "1px solid " + fgv,
                            }}
                          />
                        ))}
                      </div>
                      <p style={{ ...label13, margin: 0, fontVariantNumeric: "tabular-nums" }}>
                        Moderate from {PACK.moderate} points · High from {PACK.high} points ·{" "}
                        {span(cur.months)} reachable
                      </p>
                      {cur.tier === "Low" && (
                        <p
                          style={{
                            margin: 0,
                            padding: "12px 20px",
                            border: "1px solid " + hair,
                            borderRadius: 40,
                            fontSize: 13,
                            lineHeight: "20px",
                          }}
                        >
                          Low means no flag yet. The absence of a flag is not a negative finding.
                        </p>
                      )}
                      {cur.capped && (
                        <p
                          style={{
                            margin: 0,
                            padding: "12px 20px",
                            border: "1px solid " + hair,
                            borderRadius: 40,
                            fontSize: 13,
                            lineHeight: "20px",
                          }}
                        >
                          Pack rule: three or more counter-evidence items cap the tier at Moderate.
                        </p>
                      )}
                    </>
                  )}
                  <p style={{ ...label13, margin: 0 }}>
                    Pack {PACK.name} v{PACK.version} · rules result only; no imported model score is
                    used in the replay.
                  </p>
                  <div
                    style={{ marginTop: "auto", display: "flex", flexDirection: "column", gap: 8 }}
                  >
                    <button
                      type="button"
                      className="oy-btn"
                      style={{ ...btnBase, alignSelf: "flex-start" }}
                      onClick={runCheck}
                    >
                      Score this date again
                    </button>
                    <p aria-live="polite" style={{ ...label13, margin: 0, minHeight: 20 }}>
                      {check && check.key === pKey + asOf
                        ? check.same
                          ? "Scored twice: identical result — " +
                            check.tier +
                            ", " +
                            check.n +
                            " evidence items."
                          : "The two runs differed."
                        : ""}
                    </p>
                  </div>
                </div>

                <div className="oy-card" key={"f" + asOf + pKey}>
                  <h3 style={{ margin: 0, fontSize: 15, lineHeight: "24px", fontWeight: 600 }}>
                    Evidence for ({cur.forS.length})
                  </h3>
                  {cur.tier === "Insufficient history" && cur.forS.length > 0 && (
                    <p style={{ ...label13, margin: "4px 0 0" }}>Detected, but not scored yet.</p>
                  )}
                  {cur.forS.length === 0 ? (
                    <p style={{ margin: "12px 0 0", color: muted }}>
                      No signals had appeared in the record by this date. Move the as-of date later
                      to see what the engine picks up.
                    </p>
                  ) : (
                    <ul style={{ margin: "12px 0 0", padding: 0, listStyle: "none" }}>
                      {cur.forS.map((s) => {
                        const e = evOf(s.ev);
                        return (
                          <li
                            key={s.id}
                            className="oy-enter"
                            style={{
                              borderTop: "1px solid " + hair,
                              padding: "12px 0",
                              display: "flex",
                              flexDirection: "column",
                              gap: 8,
                            }}
                          >
                            <div
                              style={{ display: "flex", gap: 12, justifyContent: "space-between" }}
                            >
                              {srcBtn(s.label, s.ev, "Open source for " + s.label)}
                              <span style={{ fontVariantNumeric: "tabular-nums", fontWeight: 600 }}>
                                +{s.pts}
                              </span>
                            </div>
                            <div
                              style={{
                                display: "flex",
                                flexWrap: "wrap",
                                gap: 8,
                                alignItems: "center",
                              }}
                            >
                              <span style={{ ...label13, fontVariantNumeric: "tabular-nums" }}>
                                {fmt(s.date)}
                              </span>
                              {tagChips(e.tags)}
                            </div>
                          </li>
                        );
                      })}
                    </ul>
                  )}
                </div>

                {cur.tier === "Insufficient history" ? (
                  <div className="oy-card" key={"n" + asOf + pKey}>
                    <h3 style={{ margin: 0, fontSize: 15, lineHeight: "24px", fontWeight: 600 }}>
                      What we need
                    </h3>
                    <p style={{ ...label13, margin: "4px 0 0" }}>
                      Specific inputs that would let the engine score this date.
                    </p>
                    <ul style={{ margin: "12px 0 0", padding: 0, listStyle: "none" }}>
                      {needs.map((n) => (
                        <li
                          key={n}
                          style={{
                            borderTop: "1px solid " + hair,
                            padding: "12px 0",
                            display: "flex",
                            gap: 8,
                          }}
                        >
                          <Icons.Clock
                            aria-hidden="true"
                            style={{ width: 16, height: 16, flex: "none", marginTop: 4 }}
                          />
                          {n}
                        </li>
                      ))}
                    </ul>
                  </div>
                ) : (
                  <div className="oy-card" key={"a" + asOf + pKey}>
                    <h3 style={{ margin: 0, fontSize: 15, lineHeight: "24px", fontWeight: 600 }}>
                      Evidence against ({cur.againstS.length})
                    </h3>
                    {cur.againstS.length === 0 ? (
                      <p style={{ margin: "12px 0 0", color: muted }}>
                        No counter-evidence had been found by this date. That is stated, not hidden.
                      </p>
                    ) : (
                      <ul style={{ margin: "12px 0 0", padding: 0, listStyle: "none" }}>
                        {cur.againstS.map((s) => {
                          const e = evOf(s.ev);
                          return (
                            <li
                              key={s.id}
                              className="oy-enter"
                              style={{
                                borderTop: "1px solid " + hair,
                                padding: "12px 0",
                                display: "flex",
                                flexDirection: "column",
                                gap: 8,
                              }}
                            >
                              <div
                                style={{
                                  display: "flex",
                                  gap: 12,
                                  justifyContent: "space-between",
                                }}
                              >
                                {srcBtn(s.label, s.ev, "Open source for " + s.label)}
                                <span
                                  style={{ fontVariantNumeric: "tabular-nums", fontWeight: 600 }}
                                >
                                  −{Math.abs(s.pts)}
                                </span>
                              </div>
                              {s.note && <p style={{ ...label13, margin: 0 }}>{s.note}</p>}
                              <div
                                style={{
                                  display: "flex",
                                  flexWrap: "wrap",
                                  gap: 8,
                                  alignItems: "center",
                                }}
                              >
                                <span style={{ ...label13, fontVariantNumeric: "tabular-nums" }}>
                                  {fmt(s.date)}
                                </span>
                                {tagChips(e.tags)}
                                <span style={{ ...label13 }}>Rule {s.rule}</span>
                              </div>
                            </li>
                          );
                        })}
                      </ul>
                    )}
                  </div>
                )}
              </div>
            </section>

            {/* Facts nobody connected */}
            <section aria-labelledby="oy-facts" style={{ marginBottom: 24 }}>
              <h2
                id="oy-facts"
                style={{ margin: "0 0 8px", fontSize: 24, lineHeight: "32px", fontWeight: 700 }}
              >
                Facts nobody connected
              </h2>
              <p style={{ margin: "0 0 16px", color: muted }}>
                Each was already in the chart. Each source opens in one click.
              </p>
              <ol className="oy-g3" style={{ listStyle: "none", margin: 0, padding: 0 }}>
                {p.facts.map((f, i) => (
                  <li
                    key={i}
                    className="oy-card oy-enter"
                    style={{
                      display: "flex",
                      flexDirection: "column",
                      gap: 16,
                      animationDelay: i * 80 + "ms",
                    }}
                  >
                    <span style={{ ...label13, fontVariantNumeric: "tabular-nums" }}>
                      Fact {i + 1} of {p.facts.length}
                    </span>
                    <p style={{ margin: 0 }}>{f.text}</p>
                    <ul
                      style={{
                        listStyle: "none",
                        margin: "auto 0 0",
                        padding: 0,
                        display: "flex",
                        flexWrap: "wrap",
                        gap: 8,
                      }}
                    >
                      {f.evs.map((id) => {
                        const e = evOf(id);
                        return (
                          <li key={id}>
                            <button
                              type="button"
                              className="oy-btn"
                              aria-label={"Open source: " + e.title + ", " + fmt(e.date)}
                              onClick={(ev2) => openSrc(id, ev2)}
                              style={{
                                ...pill,
                                background: "transparent",
                                color: fgv,
                                borderColor: muted,
                              }}
                            >
                              {fmt(e.date)} · {e.tags.join(" + ")}
                              <Icons.ChevronRight
                                aria-hidden="true"
                                style={{ width: 16, height: 16 }}
                              />
                            </button>
                          </li>
                        );
                      })}
                    </ul>
                  </li>
                ))}
              </ol>
            </section>

            {/* Side by side */}
            <section aria-labelledby="oy-tracks" className="oy-card" style={{ marginBottom: 24 }}>
              <h2
                id="oy-tracks"
                style={{ margin: 0, fontSize: 24, lineHeight: "32px", fontWeight: 700 }}
              >
                Side by side, year by year
              </h2>
              <p style={{ margin: "8px 0 24px", color: muted, maxWidth: 720 }}>
                Left: what actually happened. Right: what the engine would have detected and when
                the tier moved. Items after {fmt(asOf)} are marked as not yet available.
              </p>
              <div className="oy-capm" style={{ display: "none" }} />
              <div style={{ display: "none" }} />
              <div
                className="oy-year"
                style={{ borderTop: "none", paddingTop: 0, paddingBottom: 8 }}
              >
                <span className="oy-sr">Year</span>
                <p className="oy-left" style={{ margin: 0, fontWeight: 600, display: "none" }} />
                <h3 style={{ margin: 0, fontSize: 15, fontWeight: 600 }} className="oy-colhead">
                  What happened
                </h3>
                <h3 style={{ margin: 0, fontSize: 15, fontWeight: 600 }} className="oy-colhead">
                  What the copilot would have done
                </h3>
              </div>
              {p.unreachable && (
                <div
                  className="oy-enter"
                  style={{
                    border: "1px dashed " + fgv,
                    borderRadius: 40,
                    padding: "16px 24px",
                    marginBottom: 16,
                    display: "flex",
                    gap: 12,
                  }}
                >
                  <Icons.Clock
                    aria-hidden="true"
                    style={{ width: 16, height: 16, flex: "none", marginTop: 4 }}
                  />
                  <p style={{ margin: 0 }}>
                    <strong>History not reachable.</strong> {p.unreachable}
                  </p>
                </div>
              )}
              {years.map(({ y, l, r }) => (
                <div key={y} className="oy-year">
                  <h3
                    style={{
                      margin: 0,
                      fontSize: 24,
                      lineHeight: "32px",
                      fontWeight: 700,
                      fontVariantNumeric: "tabular-nums",
                    }}
                  >
                    {y}
                  </h3>
                  <div className="oy-left">
                    <p className="oy-capm" style={{ ...label13, margin: "0 0 8px" }}>
                      What happened
                    </p>
                    <ul
                      style={{
                        listStyle: "none",
                        margin: 0,
                        padding: 0,
                        display: "flex",
                        flexDirection: "column",
                        gap: 16,
                      }}
                    >
                      {l.map((it) =>
                        it.t === "gap" ? (
                          <li
                            key={"g" + it.date}
                            style={{
                              border: "1px dashed " + muted,
                              borderRadius: 40,
                              padding: "12px 20px",
                              display: "flex",
                              gap: 8,
                            }}
                          >
                            <Icons.Clock
                              aria-hidden="true"
                              style={{ width: 16, height: 16, flex: "none", marginTop: 2 }}
                            />
                            <p
                              style={{
                                margin: 0,
                                fontSize: 13,
                                lineHeight: "20px",
                                fontVariantNumeric: "tabular-nums",
                              }}
                            >
                              <strong>Gap of {span(it.g.months)}.</strong> No reachable items from{" "}
                              {fmt(it.g.start)} to {fmt(it.g.end)}. This is missing history, not an
                              absence of symptoms.
                            </p>
                          </li>
                        ) : (
                          <li
                            key={it.e.id}
                            style={{ display: "flex", flexDirection: "column", gap: 4 }}
                          >
                            <span style={{ ...label13, fontVariantNumeric: "tabular-nums" }}>
                              {fmt(it.e.date)}
                              {it.e.date > asOf ? " · after the as-of date, not yet available" : ""}
                            </span>
                            <span style={{ color: it.e.date > asOf ? muted : fgv }}>
                              {srcBtn(
                                it.e.title,
                                it.e.id,
                                "Open source: " + it.e.title + ", " + fmt(it.e.date),
                              )}
                            </span>
                            <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
                              {tagChips(it.e.tags)}
                              {it.e.notIn && (
                                <span
                                  style={{
                                    ...pill,
                                    padding: "4px 12px",
                                    borderStyle: "dashed",
                                    borderColor: fgv,
                                  }}
                                >
                                  Not in any record or claim
                                </span>
                              )}
                              {it.e.kind === "dx" && (
                                <span
                                  style={{
                                    ...pill,
                                    padding: "4px 12px",
                                    background: fgv,
                                    color: "var(--oy-bg)",
                                    borderColor: fgv,
                                  }}
                                >
                                  Simulated diagnosis
                                </span>
                              )}
                            </div>
                          </li>
                        ),
                      )}
                      {l.length === 0 && <li style={label13}>No reachable items this year.</li>}
                    </ul>
                  </div>
                  <div>
                    <p className="oy-capm" style={{ ...label13, margin: "0 0 8px" }}>
                      What the copilot would have done
                    </p>
                    <ul
                      style={{
                        listStyle: "none",
                        margin: 0,
                        padding: 0,
                        display: "flex",
                        flexDirection: "column",
                        gap: 16,
                      }}
                    >
                      {r.map((s) => (
                        <li
                          key={s.date}
                          style={{
                            display: "flex",
                            flexDirection: "column",
                            gap: 8,
                            ...(s.reaches.length
                              ? {
                                  border: "1px solid " + fgv,
                                  borderRadius: 40,
                                  padding: "12px 20px",
                                }
                              : {}),
                          }}
                        >
                          <span style={{ ...label13, fontVariantNumeric: "tabular-nums" }}>
                            {fmt(s.date)}
                            {s.date > asOf ? " · after the as-of date, not yet available" : ""}
                          </span>
                          {s.reaches.length > 0 && (
                            <strong>
                              First reaches {s.reaches[s.reaches.length - 1]}
                              {s.reaches.length > 1 ? " (passing Moderate on the same day)" : ""}
                            </strong>
                          )}
                          {s.sufficiency && (
                            <span>
                              Scoring begins: {PACK.sufficiencyMonths} months of history are now
                              reachable.
                            </span>
                          )}
                          {s.added.length > 0 && (
                            <ul
                              style={{
                                listStyle: "none",
                                margin: 0,
                                padding: 0,
                                display: "flex",
                                flexDirection: "column",
                                gap: 4,
                              }}
                            >
                              {s.added.map((a) => (
                                <li
                                  key={a.id}
                                  style={{
                                    display: "flex",
                                    gap: 8,
                                    justifyContent: "space-between",
                                  }}
                                >
                                  <span style={{ color: s.date > asOf ? muted : fgv }}>
                                    {srcBtn(a.label, a.ev, "Open source for " + a.label)}
                                  </span>
                                  <span
                                    style={{ fontVariantNumeric: "tabular-nums", fontWeight: 600 }}
                                  >
                                    {a.pts > 0 ? "+" : "−"}
                                    {Math.abs(a.pts)}
                                  </span>
                                </li>
                              ))}
                            </ul>
                          )}
                          <div
                            style={{
                              display: "flex",
                              flexWrap: "wrap",
                              gap: 8,
                              alignItems: "center",
                            }}
                          >
                            {tierChip(s.tier)}
                            {s.tier === "Insufficient history" && s.added.length > 0 && (
                              <span style={label13}>
                                Detected, not scored: under {PACK.sufficiencyMonths} months of
                                history.
                              </span>
                            )}
                          </div>
                        </li>
                      ))}
                      {r.length === 0 && (
                        <li style={label13}>Nothing new detected this year; the tier holds.</li>
                      )}
                    </ul>
                  </div>
                </div>
              ))}
            </section>
          </>
        )}

        {/* Footer */}
        <footer
          style={{
            borderTop: "1px solid " + hair,
            paddingTop: 24,
            display: "flex",
            flexWrap: "wrap",
            justifyContent: "space-between",
            gap: 24,
          }}
        >
          <div style={{ maxWidth: 720 }}>
            <p style={{ margin: 0, fontWeight: 600 }}>DiagnosAI · synthetic demonstration data</p>
            <p style={{ ...label13, margin: "8px 0 0" }}>
              Every record, claim and intake answer on this screen is synthetic (dataset v0.1 test
              split, pack {PACK.name} v{PACK.version}). The replay shows mechanical behaviour, not
              clinical accuracy. It suggests when to consider axSpA; it never states a diagnosis or
              recommends treatment.
            </p>
          </div>
          <nav
            aria-label="Other views"
            style={{ display: "flex", flexWrap: "wrap", gap: 8, alignItems: "flex-start" }}
          >
            {role === "clinician" && (
              <button
                type="button"
                className="oy-btn"
                style={btnBase}
                onClick={() => navigate("worklist")}
              >
                Worklist
              </button>
            )}
            <button
              type="button"
              className="oy-btn"
              style={btnBase}
              onClick={() => navigate("demo-console")}
            >
              Demo console
            </button>
            <button
              type="button"
              className="oy-btn"
              style={btnBase}
              onClick={() => navigate("sign-in")}
            >
              Sign out
            </button>
          </nav>
        </footer>
      </div>

      {/* Source drawer */}
      {srcEv && (
        <div
          style={{
            position: "fixed",
            inset: 0,
            zIndex: 50,
            display: "flex",
            justifyContent: "flex-end",
          }}
        >
          <div
            onClick={closeSrc}
            aria-hidden="true"
            style={{
              position: "absolute",
              inset: 0,
              background: "color-mix(in srgb, var(--oy-bg) 70%, transparent)",
            }}
          />
          <div
            ref={panelRef}
            role="dialog"
            aria-modal="true"
            aria-labelledby="oy-src-title"
            onKeyDown={onPanelKey}
            className="oy-slide"
            style={{
              position: "relative",
              width: "min(480px, 100vw)",
              height: "100%",
              overflowY: "auto",
              background: "var(--oy-surface)",
              border: "1px solid " + muted,
              borderRadius: "40px 0 0 40px",
              padding: 24,
            }}
          >
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "flex-start",
                gap: 16,
                marginBottom: 16,
              }}
            >
              <div>
                <p style={{ ...label13, margin: 0 }}>Source item · synthetic</p>
                <h2
                  id="oy-src-title"
                  style={{ margin: "4px 0 0", fontSize: 24, lineHeight: "32px", fontWeight: 700 }}
                >
                  {srcEv.title}
                </h2>
              </div>
              <button
                ref={closeRef}
                type="button"
                className="oy-btn"
                onClick={closeSrc}
                style={{ ...btnBase, padding: "12px", flex: "none" }}
                aria-label="Close source panel"
              >
                <Icons.X aria-hidden="true" style={{ width: 16, height: 16 }} />
              </button>
            </div>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginBottom: 16 }}>
              {tagChips(srcEv.tags)}
            </div>
            <dl style={{ margin: 0, display: "grid", gridTemplateColumns: "1fr", gap: 0 }}>
              {[["Date", fmt(srcEv.date)], ["Reference", srcEv.ref], ...srcEv.raw].map(([k, v]) => (
                <div key={k} style={{ borderTop: "1px solid " + hair, padding: "12px 0" }}>
                  <dt style={label13}>{k}</dt>
                  <dd style={{ margin: 0, fontVariantNumeric: "tabular-nums" }}>{v}</dd>
                </div>
              ))}
            </dl>
            {srcEv.quote && (
              <div style={{ borderTop: "1px solid " + hair, padding: "12px 0" }}>
                <p style={{ ...label13, margin: 0 }}>
                  Report text · matched phrase “{srcEv.quote.phrase}”
                </p>
                <p style={{ margin: "8px 0 0" }}>
                  {srcEv.quote.text.split(srcEv.quote.phrase)[0]}
                  <mark style={{ background: fgv, color: "var(--oy-bg)", padding: "0 4px" }}>
                    {srcEv.quote.phrase}
                  </mark>
                  {srcEv.quote.text.split(srcEv.quote.phrase).slice(1).join(srcEv.quote.phrase)}
                </p>
              </div>
            )}
            {srcEv.notIn && (
              <p
                style={{
                  margin: "0 0 12px",
                  padding: "12px 20px",
                  border: "1px dashed " + fgv,
                  borderRadius: 40,
                  fontSize: 13,
                  lineHeight: "20px",
                }}
              >
                Reported by the patient only. This care is not present in any record or claim.
              </p>
            )}
            {p.signals.filter((s) => s.ev === srcEv.id).length > 0 && (
              <div style={{ borderTop: "1px solid " + hair, padding: "12px 0" }}>
                <p style={{ ...label13, margin: 0 }}>Signals this item supports</p>
                <ul style={{ margin: "8px 0 0", padding: 0, listStyle: "none" }}>
                  {p.signals
                    .filter((s) => s.ev === srcEv.id)
                    .map((s) => (
                      <li key={s.id} style={{ fontVariantNumeric: "tabular-nums" }}>
                        {s.pts > 0 ? "+" : "−"}
                        {Math.abs(s.pts)} · {s.label}
                      </li>
                    ))}
                </ul>
              </div>
            )}
            <button
              type="button"
              className="oy-btn oy-btn-fill"
              style={{ ...btnFill, marginTop: 16 }}
              onClick={closeSrc}
            >
              Back to the replay
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
