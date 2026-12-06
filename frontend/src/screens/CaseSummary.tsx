// @ts-nocheck -- generated from the approved design under its JS runtime contract; not hand-written TypeScript.
/* eslint-disable @typescript-eslint/no-unused-vars */
import React from "react";
import { useParams } from "react-router-dom";

import * as UI from "@/lib/ui";
import { Icons } from "@/lib/icons";
import { brand } from "@/lib/brand";
import { useNavigate } from "@/lib/navigate";
import { api } from "@/api/client";

const { Select, Switch } = UI;

const {
  Check,
  X,
  ChevronRight,
  User,
  FileText,
  Package,
  Clock,
  Filter,
  Download,
  ArrowLeft,
  ArrowRight,
  AlertCircle,
  CheckCircle,
} = Icons;

const TODAY = "2026-12-03";
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const MUTED = "color-mix(in srgb, var(--brand-fg) 72%, transparent)";
const HAIR = "color-mix(in srgb, var(--brand-fg) 18%, transparent)";
const STRONG = "color-mix(in srgb, var(--brand-fg) 50%, transparent)";
const R = "Record",
  C = "Insurance claim",
  Y = "You told us";
const CATS = ["Back pain", "Eye", "Medication", "Laboratory", "Imaging", "Other"];
const TIER_ORDER = ["High", "Moderate", "Insufficient history", "Low"];
const CLIN = { name: "Dr. Anita Patel", role: "Primary care physician" };

const PACK = {
  name: "axSpA condition pack",
  version: "0.3.1",
  sufficiency: 12,
  moderate: 35,
  high: 65,
  wRules: 0.7,
  wModel: 0.3,
  spartan: 8,
  model: "axspa-gbt v0.4.2",
  phrases: ["bone marrow edema", "no erosions", "iliac side only", "subchondral sclerosis"],
};

const CRIT = [
  {
    k: "entry",
    l: "Chronic back pain of 3 months or more, onset before age 45",
    pts: 2,
    f: "ASAS entry criterion · SPARTAN item",
    h: "Back-pain onset date not reachable. Records from before the first reachable date are needed",
  },
  {
    k: "ibp",
    l: "Inflammatory back-pain features: morning stiffness, night pain, better with exercise, alternating buttock pain",
    pts: 2,
    f: "ASAS flag · SPARTAN item",
    h: "Morning stiffness duration not asked. Complete the symptom intake",
  },
  {
    k: "nsaid",
    l: "Good response to NSAIDs",
    pts: 2,
    f: "ASAS flag · SPARTAN item",
    h: "NSAID response not asked. Complete the symptom intake",
  },
  {
    k: "fh",
    l: "Family history of axSpA, uveitis, psoriasis or IBD",
    pts: 1,
    f: "ASAS flag · SPARTAN item",
    h: "Family history not asked. Complete the symptom intake",
  },
  {
    k: "hla",
    l: "HLA-B27 positive",
    pts: 3,
    f: "ASAS flag · SPARTAN item",
    h: "HLA-B27 never ordered",
  },
  {
    k: "crp",
    l: "Raised CRP or ESR",
    pts: 2,
    f: "ASAS flag · SPARTAN item",
    h: "CRP and ESR never ordered",
  },
  {
    k: "uve",
    l: "Uveitis (H20.0x)",
    pts: 2,
    f: "ASAS flag · SPARTAN item",
    h: "No eye records or claims reachable",
  },
  {
    k: "pso",
    l: "Psoriasis (L40.x)",
    pts: 1,
    f: "ASAS flag · SPARTAN item",
    h: "No skin records or claims reachable",
  },
  {
    k: "ibd",
    l: "Inflammatory bowel disease (K50.x, K51.x)",
    pts: 1,
    f: "ASAS flag · SPARTAN item",
    h: "No gastroenterology records or claims reachable",
  },
  {
    k: "per",
    l: "Peripheral signs: enthesitis (M76.6x, M72.2, M25.5x)",
    pts: 1,
    f: "ASAS flag · SPARTAN item",
    h: "No musculoskeletal records or claims reachable",
  },
  {
    k: "img",
    l: "Sacroiliitis on imaging",
    pts: 3,
    f: "ASAS flag · SPARTAN item",
    h: "No SI-joint imaging in reachable history. MRI of the SI joints never done",
  },
];

const T = (id, d, cat, t, tags, raw, x = {}) => ({ id, d, cat, t, tags, raw, ...x });
const Q = (id, d, cat, t, key, q, a, x = {}) =>
  T(
    id,
    d,
    cat,
    t,
    [Y],
    { "Question key": key, "Question asked": q, "Answer given": a, 'Marked "not sure"': "No" },
    x,
  );

const PATIENTS = [
  {
    id: "synth-hero-01",
    name: "Marcus Webb",
    dob: "1989-04-02",
    reach: "2014-06-10",
    simDx: "2025-03-18",
    defAsOf: "2023-03-18",
    model: 0.82,
    ing: 3840,
    cap: null,
    unreach: null,
    tl: [
      T("m1", "2014-06-10", "Back pain", "Low back pain, first visit, primary care", [R, C], {
        Resource: "Encounter",
        "ICD-10": "M54.50",
        Provider: "Lakeside Family Medicine (PCP)",
        "Claim line": "CL-88214-01",
      }),
      T(
        "m1b",
        "2014-11-03",
        "Back pain",
        "Back pain follow-up, labelled mechanical low back pain",
        [R, C],
        {
          Resource: "Encounter",
          "ICD-10": "M54.50",
          "Problem label": "Mechanical low back pain",
          Provider: "Lakeside Family Medicine (PCP)",
        },
      ),
      T("m2", "2015-02-18", "Back pain", "Physiotherapy, 6 sessions for low back pain", [C], {
        "Claim line": "CL-90377-02",
        CPT: "97110",
        "ICD-10": "M54.50",
        Provider: "Northgate Physiotherapy",
      }),
      T("m3a", "2016-02-04", "Medication", "Naproxen 500 mg, first fill", [C], {
        "Claim line": "CL-91520-01",
        "Days supply": "30",
        Pharmacy: "Cedar Street Pharmacy",
      }),
      T(
        "m4",
        "2016-09-12",
        "Imaging",
        "X-ray, lumbar spine",
        [R],
        { Resource: "DiagnosticReport", Modality: "Radiograph" },
        {
          rep: "Lumbar vertebral heights are preserved. Disc spaces are maintained. No acute osseous abnormality.",
        },
      ),
      T("m5", "2018-09-04", "Back pain", "Orthopaedic consult for persistent back pain", [R, C], {
        Resource: "Encounter",
        "ICD-10": "M54.50",
        Provider: "Ridgeway Orthopaedics",
      }),
      T("m5b", "2018-12-10", "Back pain", "Orthopaedics follow-up", [C], {
        "Claim line": "CL-97741-01",
        "ICD-10": "M54.50",
        Provider: "Ridgeway Orthopaedics",
      }),
      T("m3b", "2019-05-21", "Medication", "Naproxen 500 mg, refill", [C], {
        "Claim line": "CL-99012-01",
        "Days supply": "30",
        Pharmacy: "Cedar Street Pharmacy",
      }),
      T("m7", "2020-05-12", "Eye", "Anterior uveitis, left eye", [R, C], {
        Resource: "Condition",
        "ICD-10": "H20.02",
        Provider: "Harbor Eye Associates (ophthalmology)",
      }),
      T("m8", "2021-08-19", "Laboratory", "HLA-B27 antigen: positive", [R], {
        Resource: "Observation",
        Value: "Positive",
        Reference: "Negative",
      }),
      T("m9", "2021-08-19", "Laboratory", "CRP 14 mg/L (reference below 5)", [R], {
        Resource: "Observation",
        LOINC: "1988-5",
        Value: "14 mg/L",
        Reference: "< 5 mg/L",
      }),
      T("m3c", "2022-01-14", "Medication", "Naproxen 500 mg, refill", [C], {
        "Claim line": "CL-04418-01",
        "Days supply": "30",
        Pharmacy: "Cedar Street Pharmacy",
      }),
      Q(
        "m10",
        "2022-11-20",
        "Medication",
        "NSAID response: clearly better within hours",
        "nsaid_response",
        "How quickly does an anti-inflammatory such as naproxen ease your pain?",
        "Within hours, clearly better",
      ),
      T(
        "m11",
        "2024-11-04",
        "Imaging",
        "MRI, sacroiliac joints",
        [R],
        { Resource: "DiagnosticReport", Modality: "MRI" },
        {
          rep: "Bone marrow edema is seen on the sacral side of the left sacroiliac joint. No erosions are identified. Lumbar spine alignment is normal.",
        },
      ),
    ],
    ev: [
      {
        id: "e1",
        pol: "for",
        label: "Back-pain visit pattern before age 30",
        detail:
          "5 visits across primary care, physiotherapy and orthopaedics; earliest 10 Jun 2014",
        d: "2014-06-10",
        w: 22,
        refs: ["m1", "m1b", "m2", "m5", "m5b"],
      },
      {
        id: "e2",
        pol: "for",
        label: "Repeat NSAID fills",
        detail: "Naproxen 500 mg, repeat fills from 2016",
        d: "2019-05-21",
        w: 14,
        refs: ["m3a", "m3b", "m3c"],
      },
      {
        id: "e3",
        pol: "for",
        label: "Anterior uveitis, left eye (H20.02)",
        detail: "Ophthalmology, one episode",
        d: "2020-05-12",
        w: 16,
        refs: ["m7"],
      },
      {
        id: "e4",
        pol: "for",
        label: "Care-seeking pattern",
        detail: "7 visits across 5 provider types, 2014 to 2020",
        d: "2020-05-12",
        w: 10,
        refs: ["m1", "m1b", "m2", "m4", "m5", "m5b", "m7"],
      },
      {
        id: "e5",
        pol: "for",
        label: "HLA-B27 positive",
        detail: "Observation, reference: negative",
        d: "2021-08-19",
        w: 18,
        refs: ["m8"],
      },
      {
        id: "e6",
        pol: "for",
        label: "CRP 14 mg/L, above reference",
        detail: "LOINC 1988-5, reference below 5 mg/L",
        d: "2021-08-19",
        w: 8,
        refs: ["m9"],
      },
      {
        id: "e7",
        pol: "for",
        label: 'NSAID response, rated "clearly better within hours"',
        detail: "Cites the fill history and the patient rating",
        d: "2022-11-20",
        w: 8,
        refs: ["m10", "m3a", "m3b", "m3c"],
      },
      {
        id: "e8",
        pol: "for",
        label: "MRI: bone marrow edema, left sacroiliac joint",
        detail: "Quoted from the report",
        d: "2024-11-04",
        w: 20,
        refs: ["m11"],
        hl: "bone marrow edema",
      },
    ],
    c: {
      entry: [
        "met",
        "Back pain M54.50 across 3 provider types from 10 Jun 2014, before age 30",
        "2014-06-10",
        "m1",
      ],
      nsaid: [
        "met",
        'Repeat naproxen fills; rated "clearly better within hours"',
        "2022-11-20",
        "m10",
      ],
      hla: ["met", "HLA-B27 positive", "2021-08-19", "m8"],
      crp: ["met", "CRP 14 mg/L, reference below 5", "2021-08-19", "m9"],
      uve: ["met", "Anterior uveitis, left eye", "2020-05-12", "m7"],
      pso: ["notmet", "No L40.x codes in records or claims"],
      ibd: ["notmet", "No K50.x or K51.x codes in records or claims"],
      per: ["notmet", "No enthesitis-type codes in records or claims"],
      img: ["met", "MRI: bone marrow edema, left sacroiliac joint", "2024-11-04", "m11"],
    },
    conf: [
      {
        label: "Mechanical low back pain",
        d: "2014-11-03",
        ref: "m1b",
        note: "Problem-list label from primary care that attributes the pain to mechanical causes",
      },
    ],
    confNote: "",
    alt: [],
    w: [
      [
        "HLA-B27",
        'Resolves the "HLA-B27 positive" flag, worth 3 SPARTAN points.',
        "m8",
        "Positive",
      ],
      [
        "CRP",
        'Resolves the "raised CRP or ESR" flag, worth 2 SPARTAN points.',
        "m9",
        "14 mg/L, reference below 5",
      ],
      ["ESR", "Never ordered. Pairs with CRP for the same criterion.", null, ""],
      [
        "MRI of the sacroiliac joints",
        'No SI-joint MRI in reachable history. Would resolve "sacroiliitis on imaging", worth 3 SPARTAN points.',
        "m11",
        "Bone marrow edema, left SI joint",
      ],
      [
        "Rheumatology referral",
        "ASAS entry criterion is met, with HLA-B27 positive and a prior uveitis episode.",
        null,
        "",
      ],
    ],
  },
  {
    id: "synth-hero-02",
    name: "Priya Raman",
    dob: "1985-09-14",
    reach: "2017-03-22",
    simDx: null,
    defAsOf: TODAY,
    model: 0.6,
    ing: 4120,
    cap: null,
    unreach: null,
    tl: [
      T("p1", "2017-03-22", "Back pain", "Low back and buttock pain, primary care", [R, C], {
        Resource: "Encounter",
        "ICD-10": "M54.50",
        Provider: "Eastside Primary Care (PCP)",
        "Claim line": "CL-31107-01",
      }),
      T("p2", "2018-10-03", "Other", "Anxiety disorder added to the problem list", [R], {
        Resource: "Condition",
        "ICD-10": "F41.1",
        Provider: "Eastside Primary Care (PCP)",
      }),
      T("p3", "2019-02-11", "Other", "Fibromyalgia added to the problem list", [R], {
        Resource: "Condition",
        "ICD-10": "M79.7",
        Provider: "Eastside Primary Care (PCP)",
      }),
      T("p5", "2020-08-27", "Other", "Heel pain, plantar fasciitis, podiatry", [R, C], {
        Resource: "Encounter",
        "ICD-10": "M72.2",
        Provider: "Fairview Podiatry",
        "Claim line": "CL-35520-01",
      }),
      T("p6a", "2021-04-09", "Medication", "Ibuprofen 600 mg, first fill", [C], {
        "Claim line": "CL-36871-01",
        "Days supply": "30",
      }),
      T("p6b", "2021-09-14", "Medication", "Ibuprofen 600 mg, refill", [C], {
        "Claim line": "CL-37240-01",
        "Days supply": "30",
      }),
      T("p6c", "2022-03-02", "Medication", "Ibuprofen 600 mg, refill", [C], {
        "Claim line": "CL-37902-01",
        "Days supply": "30",
      }),
      T("p7", "2022-05-16", "Back pain", "Chiropractic visit for back pain", [C], {
        "Claim line": "CL-38115-01",
        "ICD-10": "M54.50",
        Provider: "Spine & Motion Chiropractic",
      }),
      T("p8", "2023-02-07", "Laboratory", "HLA-B27 antigen: negative", [R], {
        Resource: "Observation",
        Value: "Negative",
        Reference: "Negative",
      }),
      T("p9", "2023-02-07", "Laboratory", "CRP 2 mg/L (reference below 5)", [R], {
        Resource: "Observation",
        LOINC: "1988-5",
        Value: "2 mg/L",
        Reference: "< 5 mg/L",
      }),
      T(
        "p10",
        "2024-06-18",
        "Imaging",
        "X-ray, pelvis and sacroiliac joints",
        [R],
        { Resource: "DiagnosticReport", Modality: "Radiograph" },
        {
          rep: "Sacroiliac joints are symmetric with preserved joint spaces. No acute osseous abnormality.",
        },
      ),
      Q(
        "p11",
        "2025-11-18",
        "Back pain",
        "Morning stiffness: about 45 minutes",
        "morning_stiffness",
        "How long does your back feel stiff after you wake up?",
        "About 45 minutes",
      ),
      Q(
        "p12",
        "2025-11-18",
        "Back pain",
        "Pain alternates between the left and right buttock",
        "alternating_buttock_pain",
        "Does the pain switch sides in your buttocks?",
        "Yes",
      ),
      Q(
        "p13",
        "2025-11-18",
        "Medication",
        "NSAID response: good",
        "nsaid_response",
        "How well does an anti-inflammatory such as ibuprofen ease your pain?",
        "Good",
      ),
    ],
    ev: [
      {
        id: "e1",
        pol: "for",
        label: "Back-pain visit pattern before age 45",
        detail: "2 providers (primary care, chiropractic claim); earliest 22 Mar 2017",
        d: "2017-03-22",
        w: 20,
        refs: ["p1", "p7"],
      },
      {
        id: "e2",
        pol: "for",
        label: "Heel enthesitis-type code (M72.2)",
        detail: "Plantar fasciitis, podiatry, Aug 2020",
        d: "2020-08-27",
        w: 12,
        refs: ["p5"],
      },
      {
        id: "e3",
        pol: "for",
        label: "Repeat NSAID fills",
        detail: "Ibuprofen 600 mg, 3 fills",
        d: "2021-09-14",
        w: 10,
        refs: ["p6a", "p6b", "p6c"],
      },
      {
        id: "e4",
        pol: "for",
        label: "Care-seeking pattern",
        detail: "6 visits across 4 provider types, 2017 to 2024",
        d: "2024-06-18",
        w: 8,
        refs: ["p1", "p2", "p3", "p5", "p7", "p10"],
      },
      {
        id: "e5",
        pol: "for",
        label: "Morning stiffness of about 45 minutes",
        detail: "Patient-reported",
        d: "2025-11-18",
        w: 8,
        refs: ["p11"],
      },
      {
        id: "e6",
        pol: "for",
        label: "Alternating buttock pain",
        detail: "Patient-reported",
        d: "2025-11-18",
        w: 8,
        refs: ["p12"],
      },
      {
        id: "e7",
        pol: "for",
        label: 'NSAID response, rated "good"',
        detail: "Cites the fill history and the patient rating",
        d: "2025-11-18",
        w: 8,
        refs: ["p13", "p6a", "p6b", "p6c"],
      },
      {
        id: "a1",
        pol: "against",
        label: "HLA-B27 negative",
        detail: "Does not rule out axSpA",
        d: "2023-02-07",
        w: 6,
        refs: ["p8"],
        rule: "LAB-HLA-NEG",
      },
      {
        id: "a2",
        pol: "against",
        label: "CRP normal, 2 mg/L",
        detail: "Does not rule out axSpA",
        d: "2023-02-07",
        w: 6,
        refs: ["p9"],
        rule: "LAB-CRP-NORMAL",
      },
    ],
    c: {
      entry: ["met", "Back pain M54.50 from 22 Mar 2017 across 2 providers", "2017-03-22", "p1"],
      ibp: [
        "met",
        "Morning stiffness about 45 minutes; alternating buttock pain",
        "2025-11-18",
        "p11",
      ],
      nsaid: ["met", 'Repeat ibuprofen fills; rated "good"', "2025-11-18", "p13"],
      hla: ["notmet", "HLA-B27 negative", "2023-02-07", "p8"],
      crp: ["notmet", "CRP 2 mg/L, within reference", "2023-02-07", "p9"],
      uve: ["notmet", "No H20.0x codes in records or claims"],
      pso: ["notmet", "No L40.x codes in records or claims"],
      ibd: ["notmet", "No K50.x or K51.x codes in records or claims"],
      per: ["met", "Plantar fasciitis (M72.2), podiatry", "2020-08-27", "p5"],
    },
    conf: [
      {
        label: "Fibromyalgia (M79.7)",
        d: "2019-02-11",
        ref: "p3",
        note: "Problem-list label from primary care",
      },
      {
        label: "Anxiety disorder (F41.1)",
        d: "2018-10-03",
        ref: "p2",
        note: "Problem-list label from primary care",
      },
    ],
    confNote:
      "A negative HLA-B27 and a normal CRP do not rule out axSpA. Her heel pain and her response to NSAIDs fit fibromyalgia poorly.",
    alt: [
      {
        name: "Fibromyalgia (existing label), a poor fit for this picture",
        from: "2019-02-11",
        support: [
          ["Heel pain with an enthesitis-type code is not a fibromyalgia feature", "p5"],
          ["Pain eases clearly on NSAIDs, which fits fibromyalgia poorly", "p13"],
          ["Morning stiffness of about 45 minutes with alternating buttock pain", "p11"],
        ],
        next: "Review the fibromyalgia label against the criteria below. This is a pattern to consider, not a diagnosis.",
      },
    ],
    w: [
      [
        "HLA-B27",
        "Already tested once; a negative result does not rule out axSpA.",
        "p8",
        "Negative",
      ],
      ["CRP", "A normal CRP does not rule out axSpA.", "p9", "2 mg/L, within reference"],
      [
        "MRI of the sacroiliac joints",
        'Only a radiograph is on file (18 Jun 2024). MRI would resolve "sacroiliitis on imaging", worth 3 SPARTAN points.',
        null,
        "",
      ],
      [
        "Rheumatology referral",
        "Inflammatory back-pain features and heel enthesitis are present, and the fibromyalgia label fits them poorly.",
        null,
        "",
      ],
    ],
  },
  {
    id: "synth-hero-03",
    name: "Hannah Kowalski",
    dob: "1992-07-22",
    reach: "2019-06-03",
    simDx: null,
    defAsOf: TODAY,
    model: 0.61,
    ing: 3570,
    cap: { tier: "Moderate", rule: "LOOKALIKE-OCI-CEILING", from: "2025-02-20" },
    unreach: null,
    tl: [
      T("h0", "2019-06-03", "Other", "Routine primary care visit, no back complaint", [R], {
        Resource: "Encounter",
        Provider: "Maplewood Family Practice (PCP)",
      }),
      T("h1", "2024-03-14", "Other", "Delivery of first child, obstetrics", [R, C], {
        Resource: "Encounter",
        "ICD-10": "Z37.0",
        Provider: "St. Brigid Women's Hospital",
      }),
      T("h2", "2024-08-20", "Back pain", "Low back and buttock pain begins, primary care", [R, C], {
        Resource: "Encounter",
        "ICD-10": "M54.50",
        Provider: "Maplewood Family Practice (PCP)",
        "Claim line": "CL-52210-01",
      }),
      T("h3", "2024-10-02", "Back pain", "Physiotherapy, 8 sessions", [C], {
        "Claim line": "CL-53004-01",
        "ICD-10": "M54.50",
        Provider: "Riverbend Physical Therapy",
      }),
      T("h4", "2025-01-10", "Laboratory", "HLA-B27 antigen: positive", [R], {
        Resource: "Observation",
        Value: "Positive",
        Reference: "Negative",
      }),
      T("h5", "2025-01-10", "Laboratory", "CRP 3 mg/L (reference below 5)", [R], {
        Resource: "Observation",
        LOINC: "1988-5",
        Value: "3 mg/L",
        Reference: "< 5 mg/L",
      }),
      T(
        "h6",
        "2025-02-20",
        "Imaging",
        "MRI, sacroiliac joints",
        [R],
        { Resource: "DiagnosticReport", Modality: "MRI" },
        {
          rep: "Subchondral sclerosis on the iliac side only of both sacroiliac joints, bilaterally symmetric. No erosions are seen. Joint spaces are preserved.",
        },
      ),
      T("h7a", "2025-05-05", "Medication", "Naproxen 500 mg, first fill", [C], {
        "Claim line": "CL-55873-01",
        "Days supply": "30",
      }),
      T("h7b", "2025-08-12", "Medication", "Naproxen 500 mg, refill", [C], {
        "Claim line": "CL-57190-01",
        "Days supply": "30",
      }),
      Q(
        "h8",
        "2026-11-14",
        "Other",
        "Family history: mother has psoriasis",
        "family_history",
        "Has anyone in your family had axial spondyloarthritis, uveitis, psoriasis or IBD?",
        "Yes, my mother has psoriasis",
      ),
      Q(
        "h9",
        "2026-11-14",
        "Back pain",
        "Pain is worse with standing, eases lying down",
        "pain_pattern",
        "What makes your back pain better or worse?",
        "Worse standing, better lying down",
      ),
    ],
    ev: [
      {
        id: "e1",
        pol: "for",
        label: "Back-pain visit pattern before age 45",
        detail: "2 providers (primary care, physiotherapy); earliest 20 Aug 2024",
        d: "2024-08-20",
        w: 20,
        refs: ["h2", "h3"],
      },
      {
        id: "e2",
        pol: "for",
        label: "HLA-B27 positive",
        detail: "Observation, reference: negative",
        d: "2025-01-10",
        w: 18,
        refs: ["h4"],
      },
      {
        id: "e3",
        pol: "for",
        label: "Subchondral sclerosis at the sacroiliac joints",
        detail: "Quoted from the MRI report",
        d: "2025-02-20",
        w: 14,
        refs: ["h6"],
        hl: "subchondral sclerosis",
      },
      {
        id: "e4",
        pol: "for",
        label: "Repeat NSAID fills, partial relief",
        detail: "Naproxen 500 mg, 2 fills",
        d: "2025-08-12",
        w: 8,
        refs: ["h7a", "h7b"],
      },
      {
        id: "e5",
        pol: "for",
        label: "Family history of psoriasis",
        detail: "Patient-reported: mother",
        d: "2026-11-14",
        w: 6,
        refs: ["h8"],
      },
      {
        id: "a1",
        pol: "against",
        label: "Onset five months after delivery",
        detail: "Delivery 14 Mar 2024; back pain begins 20 Aug 2024",
        d: "2024-08-20",
        w: 8,
        refs: ["h1", "h2"],
        rule: "OCI-POSTPARTUM-ONSET",
      },
      {
        id: "a2",
        pol: "against",
        label: "Sclerosis on the iliac side only",
        detail: "Quoted from the MRI report",
        d: "2025-02-20",
        w: 8,
        refs: ["h6"],
        hl: "iliac side only",
        rule: "OCI-ILIAC-ONLY",
      },
      {
        id: "a3",
        pol: "against",
        label: "No erosions",
        detail: "Quoted from the MRI report",
        d: "2025-02-20",
        w: 6,
        refs: ["h6"],
        hl: "no erosions",
        rule: "IMG-NO-EROSIONS",
      },
      {
        id: "a4",
        pol: "against",
        label: "Normal CRP, 3 mg/L",
        detail: "Reference below 5 mg/L",
        d: "2025-01-10",
        w: 6,
        refs: ["h5"],
        rule: "LAB-CRP-NORMAL",
      },
      {
        id: "a5",
        pol: "against",
        label: "Pain worse with standing",
        detail: "Patient-reported; mechanical pattern",
        d: "2026-11-14",
        w: 6,
        refs: ["h9"],
        rule: "MECH-LOAD-PAIN",
      },
    ],
    c: {
      entry: [
        "met",
        "Back pain M54.50 from 20 Aug 2024, over 3 months, across 2 providers",
        "2024-11-20",
        "h2",
      ],
      nsaid: ["notmet", "Partial relief on naproxen", "2025-08-12", "h7b"],
      fh: ["met", "Mother has psoriasis (patient-reported)", "2026-11-14", "h8"],
      hla: ["met", "HLA-B27 positive", "2025-01-10", "h4"],
      crp: ["notmet", "CRP 3 mg/L, within reference", "2025-01-10", "h5"],
      uve: ["notmet", "No H20.0x codes in records or claims"],
      pso: ["notmet", "No L40.x codes in records or claims"],
      ibd: ["notmet", "No K50.x or K51.x codes in records or claims"],
      per: ["notmet", "No enthesitis-type codes in records or claims"],
      img: [
        "notmet",
        "Sclerosis on the iliac side only; no erosions or edema reported",
        "2025-02-20",
        "h6",
      ],
    },
    conf: [],
    confNote: "",
    alt: [
      {
        name: "Pattern consistent with osteitis condensans ilii",
        from: "2025-02-20",
        support: [
          ["Onset five months after delivery", "h1"],
          ["Sclerosis on the iliac side only", "h6"],
          ["No erosions", "h6"],
          ["Pain worse with standing", "h9"],
        ],
        next: "Rheumatology review of the SI-joint imaging. No treatment change.",
      },
    ],
    w: [
      ["HLA-B27", "Positive result already on file.", "h4", "Positive"],
      [
        "CRP",
        "Already done; a normal value is counted as evidence against.",
        "h5",
        "3 mg/L, within reference",
      ],
      [
        "MRI of the sacroiliac joints",
        "Already done; the report quotes iliac-side-only sclerosis and no erosions.",
        "h6",
        "Sclerosis, iliac side only; no erosions",
      ],
      [
        "ESR",
        "Never ordered. Would complete the CRP/ESR criterion alongside a normal CRP.",
        null,
        "",
      ],
      [
        "Rheumatology review of the imaging",
        "Separates osteitis condensans ilii from axSpA, which the imaging wording leaves open. No treatment change.",
        null,
        "",
      ],
    ],
  },
  {
    id: "synth-hero-04",
    name: "Maya Okafor",
    dob: "1997-02-09",
    reach: "2021-09-08",
    simDx: null,
    defAsOf: TODAY,
    model: 0.3,
    ing: 3290,
    cap: null,
    unreach: null,
    tl: [
      T("y1", "2021-09-08", "Eye", "Anterior uveitis, right eye", [R, C], {
        Resource: "Condition",
        "ICD-10": "H20.01",
        Provider: "Clearwater Eye Institute (ophthalmology)",
      }),
      T("y2", "2022-02-15", "Eye", "Anterior uveitis recurrence, right eye", [R], {
        Resource: "Condition",
        "ICD-10": "H20.01",
        Provider: "Clearwater Eye Institute (ophthalmology)",
      }),
      Q(
        "y3",
        "2022-03-01",
        "Back pain",
        "Chiropractor, about 20 visits through Aug 2024, paid in cash",
        "other_care",
        "Have you had back-pain care that is not in your insurance claims, for example care you paid for yourself?",
        "Chiropractor, about 20 visits, March 2022 to August 2024, paid in cash",
        { av: "2026-11-02", nir: true },
      ),
      T("y4", "2023-06-20", "Back pain", "Low back pain, primary care", [R, C], {
        Resource: "Encounter",
        "ICD-10": "M54.50",
        Provider: "Northline Health (PCP)",
        "Claim line": "CL-66120-01",
      }),
      T("y5a", "2024-01-23", "Medication", "Ibuprofen 600 mg, first fill", [C], {
        "Claim line": "CL-68402-01",
        "Days supply": "30",
      }),
      T("y5b", "2024-05-07", "Medication", "Ibuprofen 600 mg, refill", [C], {
        "Claim line": "CL-69877-01",
        "Days supply": "30",
      }),
      Q(
        "y6",
        "2026-11-02",
        "Back pain",
        "Morning stiffness: more than 60 minutes",
        "morning_stiffness",
        "How long does your back feel stiff after you wake up?",
        "More than 60 minutes",
      ),
      Q(
        "y7",
        "2026-11-02",
        "Back pain",
        "Night pain: wakes in the second half of the night",
        "night_pain",
        "Does back pain wake you at night?",
        "Yes, in the second half of the night",
      ),
      Q(
        "y8",
        "2026-11-02",
        "Back pain",
        "Pain is better with exercise, not with rest",
        "exercise_response",
        "Does exercise or rest change your back pain?",
        "Better with exercise, not with rest",
      ),
      Q(
        "y9",
        "2026-11-02",
        "Medication",
        "NSAID response: clearly better within hours",
        "nsaid_response",
        "How well does an anti-inflammatory such as ibuprofen ease your pain?",
        "Within hours, clearly better",
      ),
    ],
    ev: [
      {
        id: "e1",
        pol: "for",
        label: "Back pain code before age 45",
        detail: "M54.50, primary care, 20 Jun 2023",
        d: "2023-06-20",
        w: 14,
        refs: ["y4"],
      },
      {
        id: "e2",
        pol: "for",
        label: "Uveitis (H20.0x), two episodes",
        detail: "Right eye, ophthalmology, 2021 and 2022",
        d: "2021-09-08",
        w: 16,
        refs: ["y1", "y2"],
      },
      {
        id: "e3",
        pol: "for",
        label: "Repeat NSAID fills",
        detail: "Ibuprofen 600 mg, 2 fills",
        d: "2024-05-07",
        w: 4,
        refs: ["y5a", "y5b"],
      },
      {
        id: "e4",
        pol: "for",
        label: "Care-seeking pattern across 3 provider types",
        detail:
          "Ophthalmology, primary care, and cash-pay chiropractic that appears in no record or claim",
        d: "2026-11-02",
        w: 10,
        refs: ["y3", "y1", "y4"],
      },
      {
        id: "e5",
        pol: "for",
        label: "Morning stiffness of more than 60 minutes",
        detail: "Patient-reported",
        d: "2026-11-02",
        w: 8,
        refs: ["y6"],
      },
      {
        id: "e6",
        pol: "for",
        label: "Night pain in the second half of the night",
        detail: "Patient-reported",
        d: "2026-11-02",
        w: 8,
        refs: ["y7"],
      },
      {
        id: "e7",
        pol: "for",
        label: "Pain better with exercise, not rest",
        detail: "Patient-reported",
        d: "2026-11-02",
        w: 8,
        refs: ["y8"],
      },
      {
        id: "e8",
        pol: "for",
        label: 'NSAID response, rated "clearly better within hours"',
        detail: "Cites the fill history and the patient rating",
        d: "2026-11-02",
        w: 8,
        refs: ["y9", "y5a", "y5b"],
      },
    ],
    c: {
      entry: [
        "met",
        "Back pain since Mar 2022 (reported) and M54.50 on 20 Jun 2023",
        "2026-11-02",
        "y3",
      ],
      ibp: [
        "met",
        "Morning stiffness over 60 minutes; night pain; better with exercise",
        "2026-11-02",
        "y6",
      ],
      nsaid: [
        "met",
        'Repeat ibuprofen fills; rated "clearly better within hours"',
        "2026-11-02",
        "y9",
      ],
      uve: ["met", "Anterior uveitis, right eye, two episodes", "2021-09-08", "y1"],
      pso: ["notmet", "No L40.x codes in records or claims"],
      ibd: ["notmet", "No K50.x or K51.x codes in records or claims"],
      per: ["notmet", "No enthesitis-type codes in records or claims"],
    },
    conf: [],
    confNote: "",
    alt: [],
    w: [
      [
        "HLA-B27",
        "Never ordered. Would resolve a 3-point SPARTAN item and sharpen the picture either way.",
        null,
        "",
      ],
      ["CRP and ESR", 'Never ordered. Resolves the "raised CRP or ESR" flag.', null, ""],
      [
        "MRI of the sacroiliac joints",
        'No SI-joint imaging in reachable history. Would resolve "sacroiliitis on imaging".',
        null,
        "",
      ],
      [
        "Rheumatology referral",
        "Two uveitis episodes plus inflammatory back-pain features from her own intake answers.",
        null,
        "",
      ],
    ],
  },
  {
    id: "synth-hero-05",
    name: "Luis Herrera",
    dob: "1988-10-30",
    reach: "2026-02-03",
    simDx: null,
    defAsOf: TODAY,
    model: null,
    ing: 2640,
    cap: null,
    unreach: {
      end: "2026-02-03",
      note: "Job and insurer change. Earlier records sit with a previous insurer and an employer clinic.",
    },
    tl: [
      T("l1", "2026-02-03", "Back pain", "Low back pain, new patient visit, primary care", [R, C], {
        Resource: "Encounter",
        "ICD-10": "M54.50",
        Provider: "Bayview Medical Group (PCP)",
        "Claim line": "CL-77012-01",
      }),
      T("l2", "2026-04-21", "Back pain", "Physiotherapy for low back pain", [C], {
        "Claim line": "CL-77945-01",
        "ICD-10": "M54.50",
        Provider: "Harborside Physical Therapy",
      }),
      T("l3", "2026-07-09", "Medication", "Ibuprofen 800 mg, 1 fill", [C], {
        "Claim line": "CL-78630-01",
        "Days supply": "14",
      }),
    ],
    ev: [
      {
        id: "e1",
        pol: "for",
        label: "Back-pain visits in reachable history",
        detail: "2 visits, primary care and physiotherapy, since 3 Feb 2026",
        d: "2026-02-03",
        w: 14,
        refs: ["l1", "l2"],
      },
      {
        id: "e2",
        pol: "for",
        label: "Single NSAID fill",
        detail: "Ibuprofen 800 mg; not a repeat pattern",
        d: "2026-07-09",
        w: 4,
        refs: ["l3"],
      },
    ],
    c: {},
    conf: [],
    confNote: "",
    alt: [],
    w: [],
  },
  {
    id: "synth-hero-06",
    name: "Dana Whitfield",
    dob: "1982-05-19",
    reach: "2019-10-14",
    simDx: null,
    defAsOf: TODAY,
    model: 0.72,
    ing: 3980,
    cap: { tier: "Moderate", rule: "FM-LOOKALIKE-CEILING", from: null },
    unreach: null,
    tl: [
      T(
        "n1",
        "2019-10-14",
        "Back pain",
        "Low back pain with widespread aching, primary care",
        [R, C],
        {
          Resource: "Encounter",
          "ICD-10": "M54.50",
          Provider: "Oakmont Internal Medicine (PCP)",
          "Claim line": "CL-40118-01",
        },
      ),
      T("n2", "2020-03-02", "Other", "Poor sleep and fatigue, insomnia", [R], {
        Resource: "Condition",
        "ICD-10": "G47.00",
        Provider: "Oakmont Internal Medicine (PCP)",
      }),
      T("n3", "2020-09-15", "Back pain", "Chiropractic care for back pain", [C], {
        "Claim line": "CL-41377-01",
        "ICD-10": "M54.50",
        Provider: "Lakeshore Chiropractic",
      }),
      T("n4", "2021-06-08", "Other", "Neck, shoulder and hip pain, pain clinic", [R, C], {
        Resource: "Encounter",
        "ICD-10": "M79.1",
        Provider: "Summit Pain Clinic",
      }),
      T("n5", "2022-01-20", "Laboratory", "CRP 1 mg/L (reference below 5)", [R], {
        Resource: "Observation",
        LOINC: "1988-5",
        Value: "1 mg/L",
        Reference: "< 5 mg/L",
      }),
      T("n5b", "2022-01-20", "Laboratory", "ESR 8 mm/h (reference below 20)", [R], {
        Resource: "Observation",
        LOINC: "4537-7",
        Value: "8 mm/h",
        Reference: "< 20 mm/h",
      }),
      T("n7a", "2022-08-11", "Medication", "Naproxen 500 mg, first fill", [C], {
        "Claim line": "CL-43309-01",
        "Days supply": "30",
      }),
      T("n7b", "2022-08-30", "Medication", "Naproxen 500 mg, refill", [C], {
        "Claim line": "CL-43490-01",
        "Days supply": "30",
      }),
      T(
        "n8",
        "2023-05-04",
        "Imaging",
        "X-ray, lumbar spine and pelvis",
        [R],
        { Resource: "DiagnosticReport", Modality: "Radiograph" },
        { rep: "Mild degenerative change at L4-L5. Sacroiliac joints are unremarkable." },
      ),
      T("n9", "2025-02-19", "Other", "Fibromyalgia diagnosed, rheumatology", [R, C], {
        Resource: "Condition",
        "ICD-10": "M79.7",
        Provider: "Summit Rheumatology",
        "Claim line": "CL-49902-01",
      }),
      Q(
        "n10",
        "2026-10-27",
        "Back pain",
        "Morning stiffness: 30 to 60 minutes",
        "morning_stiffness",
        "How long does your back feel stiff after you wake up?",
        "30 to 60 minutes",
      ),
      Q(
        "n11",
        "2026-10-27",
        "Medication",
        "NSAID response: little or no change",
        "nsaid_response",
        "How well does an anti-inflammatory such as naproxen ease your pain?",
        "Little or no change",
      ),
      Q(
        "n12",
        "2026-10-27",
        "Other",
        "Pain is widespread: both sides, upper and lower body",
        "body_map",
        "Mark the areas where you have pain.",
        "Neck, shoulders, back, hips, both sides",
      ),
    ],
    ev: [
      {
        id: "e1",
        pol: "for",
        label: "Back-pain visit pattern before age 45",
        detail: "2 providers (primary care, chiropractic); earliest 14 Oct 2019",
        d: "2019-10-14",
        w: 20,
        refs: ["n1", "n3"],
      },
      {
        id: "e2",
        pol: "for",
        label: "Care-seeking pattern",
        detail: "5 visits across 4 provider types, 2019 to 2023",
        d: "2023-05-04",
        w: 10,
        refs: ["n1", "n2", "n3", "n4", "n8"],
      },
      {
        id: "e3",
        pol: "for",
        label: "Repeat NSAID fills",
        detail: "Naproxen 500 mg, 2 fills",
        d: "2022-08-30",
        w: 6,
        refs: ["n7a", "n7b"],
      },
      {
        id: "e4",
        pol: "for",
        label: "Morning stiffness of 30 to 60 minutes",
        detail: "Patient-reported",
        d: "2026-10-27",
        w: 8,
        refs: ["n10"],
      },
      {
        id: "a1",
        pol: "against",
        label: "Normal CRP and ESR",
        detail: "CRP 1 mg/L, ESR 8 mm/h",
        d: "2022-01-20",
        w: 8,
        refs: ["n5", "n5b"],
        rule: "LAB-NORMAL-INFLAMMATORY",
      },
      {
        id: "a2",
        pol: "against",
        label: "Poor NSAID response",
        detail: "Patient-reported: little or no change",
        d: "2026-10-27",
        w: 8,
        refs: ["n11"],
        rule: "NSAID-POOR-RESPONSE",
      },
      {
        id: "a3",
        pol: "against",
        label: "Widespread non-axial pain",
        detail: "Body map: both sides, upper and lower body",
        d: "2026-10-27",
        w: 8,
        refs: ["n12", "n4"],
        rule: "PAIN-WIDESPREAD",
      },
    ],
    c: {
      entry: ["met", "Back pain M54.50 from 14 Oct 2019 across 2 providers", "2019-10-14", "n1"],
      nsaid: ["notmet", "Little or no change on NSAIDs", "2026-10-27", "n11"],
      crp: ["notmet", "CRP 1 mg/L and ESR 8 mm/h, within reference", "2022-01-20", "n5"],
      uve: ["notmet", "No H20.0x codes in records or claims"],
      pso: ["notmet", "No L40.x codes in records or claims"],
      ibd: ["notmet", "No K50.x or K51.x codes in records or claims"],
      per: ["notmet", "No enthesitis-type codes in records or claims"],
    },
    conf: [
      {
        label: "Fibromyalgia (M79.7)",
        d: "2025-02-19",
        ref: "n9",
        note: "Diagnosed by rheumatology",
      },
    ],
    confNote: "",
    alt: [
      {
        name: "Fibromyalgia, the better-fitting pattern",
        from: "2025-02-19",
        support: [
          ["Widespread pain on both sides, upper and lower body", "n12"],
          ["Poor sleep and fatigue", "n2"],
          ["Normal CRP and ESR", "n5"],
          ["Little or no change on NSAIDs", "n11"],
          ["Existing fibromyalgia label from rheumatology", "n9"],
        ],
        next: "Weigh the better-fitting pattern first. This is a pattern to consider, not a diagnosis.",
      },
    ],
    w: [
      [
        "CRP",
        "Already done. A normal value is counted as evidence against.",
        "n5",
        "1 mg/L, within reference",
      ],
      [
        "ESR",
        "Already done. A normal value is counted as evidence against.",
        "n5b",
        "8 mm/h, within reference",
      ],
      ["HLA-B27", "Never ordered. Would resolve the HLA-B27 flag, either way.", null, ""],
      [
        "Review of the axial pattern",
        "Checks whether any axial pattern remains alongside the fibromyalgia label.",
        null,
        "",
      ],
    ],
  },
];

const fmt = (d) => {
  if (!d) return "";
  const [y, m, dd] = d.split("-");
  return `${+dd} ${MONTHS[+m - 1]} ${y}`;
};
const mDiff = (a, b) => {
  const [ya, ma, da] = a.split("-").map(Number);
  const [yb, mb, db] = b.split("-").map(Number);
  return (yb - ya) * 12 + (mb - ma) - (db < da ? 1 : 0);
};
const addM = (d, n) => {
  const [y, m, dd] = d.split("-").map(Number);
  const t = y * 12 + (m - 1) + n;
  return `${Math.floor(t / 12)}-${String((t % 12) + 1).padStart(2, "0")}-${String(dd).padStart(2, "0")}`;
};
const durS = (n) => {
  const y = Math.floor(n / 12),
    m = n % 12;
  return [y ? `${y} y` : "", m ? `${m} m` : ""].filter(Boolean).join(" ") || "under 1 m";
};
const durL = (n) => {
  const y = Math.floor(n / 12),
    m = n % 12;
  return (
    [y ? `${y} year${y > 1 ? "s" : ""}` : "", m ? `${m} month${m > 1 ? "s" : ""}` : ""]
      .filter(Boolean)
      .join(" ") || "under 1 month"
  );
};
const byId = (p, id) => p.tl.find((x) => x.id === id);
const nowStamp = () => `${fmt(TODAY)}, ${new Date().toTimeString().slice(0, 5)}`;

const scoreAt = (p, asOf) => {
  const ok = (e) => (e.av || e.d) <= asOf;
  const forEv = p.ev.filter((e) => e.pol === "for" && ok(e)).sort((a, b) => b.w - a.w);
  const agEv = p.ev.filter((e) => e.pol === "against" && ok(e));
  const plus = forEv.reduce((s, e) => s + e.w, 0),
    minus = agEv.reduce((s, e) => s + e.w, 0);
  const rules = Math.max(0, Math.min(100, plus - minus));
  const hasM = p.model != null;
  const final = hasM ? Math.round(PACK.wRules * rules + PACK.wModel * p.model * 100) : rules;
  const span = mDiff(p.reach, asOf);
  const raw = final >= PACK.high ? "High" : final >= PACK.moderate ? "Moderate" : "Low";
  const capOn = !!p.cap && (!p.cap.from || p.cap.from <= asOf);
  const capped = capOn && raw === "High";
  const insufficient = span < PACK.sufficiency;
  const tier = insufficient ? "Insufficient history" : capped ? p.cap.tier : raw;
  return {
    forEv,
    agEv,
    plus,
    minus,
    rules,
    final,
    span,
    raw,
    capOn,
    capped,
    insufficient,
    tier,
    hasM,
  };
};

const replay = (p) => {
  const ds = [...new Set([...p.ev.map((e) => e.av || e.d), addM(p.reach, PACK.sufficiency)])]
    .filter((d) => d >= p.reach)
    .sort();
  let mod = null,
    high = null;
  for (const d of ds) {
    const r = scoreAt(p, d);
    if (!mod && (r.tier === "Moderate" || r.tier === "High")) mod = { d, n: r.forEv.length };
    if (!high && r.tier === "High") high = { d, n: r.forEv.length };
  }
  return { mod, high };
};

const splitSentences = (t) =>
  t
    .match(/[^.]+\.?/g)
    .map((s) => s.trim())
    .filter(Boolean);

const extractFindings = (p, asOf) => {
  const out = [];
  p.tl
    .filter((x) => x.rep && (x.av || x.d) <= asOf)
    .forEach((x) => {
      splitSentences(x.rep).forEach((s) => {
        PACK.phrases.forEach((ph) => {
          if (s.toLowerCase().includes(ph))
            out.push({ id: x.id, d: x.d, modality: x.raw.Modality, phrase: ph, sentence: s });
        });
      });
    });
  return out;
};

const CSS = `
.dx{color:var(--brand-fg);font-size:15px;line-height:1.5;max-width:1440px;margin:0 auto;padding:24px 16px 40px}
@media(min-width:1024px){.dx{padding:40px}}
.dx *{box-sizing:border-box}
.dx h1,.dx h2,.dx h3,.dx p,.dx ul,.dx ol,.dx dl,.dx dd{margin:0;padding:0}
.dx ul,.dx ol{list-style:none}
.dx-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px;align-items:start;margin-bottom:24px}
.dx-s2{grid-column:span 2}
@media(max-width:1023px){.dx-grid{grid-template-columns:minmax(0,1fr)}.dx-s2{grid-column:auto}}
.dx-card{border:1px solid ${HAIR};border-radius:40px;padding:24px}
.dx-h2{font-size:24px;line-height:1.25;font-weight:600;letter-spacing:-0.01em;margin-bottom:8px}
.dx-lab{font-size:13px;color:${MUTED}}
.dx-num{font-variant-numeric:tabular-nums}
.dx button,.dx select,.dx input,.dx textarea{font:inherit;color:inherit}
.dx :focus-visible{outline:2px solid var(--brand-fg);outline-offset:2px}
.dx .dx-btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:44px;padding:12px 24px;border-radius:999px;border:1px solid var(--brand-fg);background:var(--brand-fg);color:var(--dx-ink);font-size:15px;font-weight:600;cursor:pointer;transition:background-color 180ms,color 180ms,opacity 180ms}
.dx .dx-btn:hover:not(:disabled){background:transparent;color:var(--brand-fg)}
.dx .dx-btn:disabled{opacity:.5;cursor:not-allowed}
.dx .dx-btn2{display:inline-flex;align-items:center;gap:8px;min-height:36px;padding:8px 16px;border-radius:999px;border:1px solid ${STRONG};background:transparent;font-size:13px;cursor:pointer;white-space:nowrap;transition:background-color 180ms,color 180ms,border-color 180ms}
.dx .dx-btn2:hover:not(:disabled){background:var(--brand-fg);color:var(--dx-ink);border-color:var(--brand-fg)}
.dx .dx-btn2:disabled{opacity:.5;cursor:not-allowed}
.dx .dx-btn2[aria-pressed=true]{background:var(--brand-fg);color:var(--dx-ink);border-color:var(--brand-fg)}
@media(pointer:coarse){.dx-btn2{min-height:44px}}
.dx-link{display:inline-flex;align-items:center;gap:8px;background:none;border:0;padding:8px 0;font-size:13px;color:${MUTED};cursor:pointer;transition:color 180ms}
.dx-link:hover{color:var(--brand-fg);text-decoration:underline}
.dx-in{width:100%;min-height:44px;padding:12px 20px;border-radius:40px;border:1px solid ${STRONG};color-scheme:dark;transition:border-color 180ms}
.dx-in:hover{border-color:var(--brand-fg)}
.dx-in[aria-invalid=true]{border-width:2px;border-style:dashed}
textarea.dx-in{padding:16px 24px;resize:vertical;line-height:1.5}
.dx-row{display:flex;flex-wrap:wrap;gap:16px;justify-content:space-between;align-items:flex-start;padding:16px 0;border-top:1px solid ${HAIR}}
.dx-row:first-child{border-top:0}
.dx-radio{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:8px 20px;border-radius:999px;border:1px solid ${STRONG};cursor:pointer;transition:background-color 180ms,color 180ms}
.dx-radio:hover{border-color:var(--brand-fg)}
.dx-radio:focus-within{outline:2px solid var(--brand-fg);outline-offset:2px}
.dx-radio input{accent-color:var(--dx-ink);margin:0}
.dx-radio[data-on=true]{background:var(--brand-fg);color:var(--dx-ink);border-color:var(--brand-fg)}
.dx table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
.dx th{font-size:13px;font-weight:400;color:${MUTED};text-align:left;padding:8px 16px 8px 0;border-bottom:1px solid ${HAIR}}
.dx td{padding:16px 16px 16px 0;vertical-align:top;border-bottom:1px solid ${HAIR}}
.dx-in-anim{animation:dx-in 300ms ease-out both}
.dx-slide{animation:dx-slide 300ms ease-out both}
.dx-fade{animation:dx-fade 180ms ease-out both}
.dx-skel{border-radius:40px;background:${HAIR};animation:dx-pulse 500ms ease-in-out infinite alternate}
@keyframes dx-in{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
@keyframes dx-slide{from{transform:translateX(40px);opacity:0}to{transform:none;opacity:1}}
@keyframes dx-fade{from{opacity:0}to{opacity:1}}
@keyframes dx-pulse{from{opacity:.4}to{opacity:1}}
.dx-hatch{background-image:repeating-linear-gradient(135deg,${HAIR} 0 1px,transparent 1px 8px)}
.dx-mark{background:var(--brand-fg);color:var(--dx-ink);padding:0 4px;border-radius:8px}
@media(prefers-reduced-motion:reduce){.dx *,.dx-panel *{animation:none!important;transition:none!important}}
`;

const Ic = ({ n, s = 16 }) => {
  const I = Icons && Icons[n];
  return I ? <I aria-hidden="true" style={{ width: s, height: s, flex: "none" }} /> : null;
};

const Pill = ({ children, v = "outline", icon, big }) => {
  const st = {
    display: "inline-flex",
    alignItems: "center",
    gap: 8,
    padding: big ? "12px 24px" : "0 12px",
    lineHeight: big ? 1.25 : "28px",
    borderRadius: 999,
    fontSize: big ? 28 : 13,
    fontWeight: big ? 600 : 500,
    whiteSpace: "nowrap",
    border: `1px ${v === "dashed" ? "dashed" : "solid"} ${v === "fill" ? HAIR : v === "solid" ? "var(--brand-fg)" : STRONG}`,
    background:
      v === "solid" ? "var(--brand-fg)" : v === "fill" ? brand.accentColor : "transparent",
    color: v === "solid" ? "var(--dx-ink)" : "var(--brand-fg)",
  };
  return (
    <span style={st}>
      {icon && <Ic n={icon} s={big ? 24 : 16} />}
      {children}
    </span>
  );
};

const TierPill = ({ tier, big }) => {
  const m = {
    High: ["solid", "AlertCircle"],
    Moderate: ["outline", "AlertCircle"],
    Low: ["fill", "Check"],
    "Insufficient history": ["dashed", "Clock"],
  }[tier];
  return (
    <Pill v={m[0]} icon={m[1]} big={big}>
      {tier}
    </Pill>
  );
};
const TagPill = ({ t }) => (
  <Pill
    v={t === R ? "outline" : t === C ? "fill" : "dashed"}
    icon={t === R ? "FileText" : t === C ? "Package" : "User"}
  >
    {t}
  </Pill>
);
const StatusPill = ({ s }) =>
  s === "met" ? (
    <Pill v="solid" icon="Check">
      Met
    </Pill>
  ) : s === "notmet" ? (
    <Pill v="outline" icon="X">
      Not met
    </Pill>
  ) : (
    <Pill v="dashed" icon="AlertCircle">
      Unknown
    </Pill>
  );

const SrcBtn = ({ onClick, label }) => (
  <button
    type="button"
    className="dx-btn2"
    onClick={onClick}
    aria-label={`View source for ${label}`}
  >
    View source <Ic n="ChevronRight" s={16} />
  </button>
);

const Section = ({ id, title, children, span2, pad, sub }) => (
  <section
    aria-labelledby={id}
    className={`dx-card${span2 ? " dx-s2" : ""}`}
    style={{ background: brand.primaryColor, padding: pad || 24 }}
  >
    <h2 id={id} className="dx-h2">
      {title}
    </h2>
    {sub && (
      <p className="dx-lab" style={{ marginBottom: 16 }}>
        {sub}
      </p>
    )}
    {children}
  </section>
);

const EvList = ({ items, p, open, against, empty }) =>
  items.length === 0 ? (
    empty
  ) : (
    <ul>
      {items.map((e) => {
        const tags = [...new Set(e.refs.flatMap((r) => (byId(p, r) ? byId(p, r).tags : [])))];
        return (
          <li key={e.id} className="dx-row dx-in-anim">
            <div style={{ flex: "1 1 220px", minWidth: 0 }}>
              <div style={{ fontWeight: 600 }}>{e.label}</div>
              {e.detail && <div className="dx-lab">{e.detail}</div>}
              <div
                style={{
                  display: "flex",
                  flexWrap: "wrap",
                  gap: 8,
                  marginTop: 8,
                  alignItems: "center",
                }}
              >
                <span className="dx-lab dx-num">{fmt(e.d)}</span>
                {tags.map((t) => (
                  <TagPill key={t} t={t} />
                ))}
              </div>
              {against && (
                <div className="dx-lab" style={{ marginTop: 8 }}>
                  Rule fired: <span className="dx-num">{e.rule}</span> · adjustment{" "}
                  <span className="dx-num">−{e.w}</span> rules points
                </div>
              )}
            </div>
            <SrcBtn label={e.label} onClick={(ev) => open(e.refs, e.hl, null, ev)} />
          </li>
        );
      })}
    </ul>
  );

const srcHref = (t, r) => `/api/sources/${t}/${r}`;

const ApiItems = ({ items, testId, openApi }) => (
  <ul data-api-list={testId}>
    {items.map((it, i) => {
      const text = it.name || it.label;
      const ref =
        it.source_type && it.source_ref_id
          ? it
          : it.source_links && it.source_links[0]
            ? it.source_links[0]
            : null;
      const href = ref ? srcHref(ref.source_type, ref.source_ref_id) : null;
      return (
        <li key={`${text}-${i}`} className="dx-row">
          <div style={{ flex: "1 1 200px" }}>
            <div style={{ fontWeight: 600 }}>
              {href ? (
                <a href={href} onClick={openApi(ref.source_type, ref.source_ref_id)}>
                  {text}
                </a>
              ) : (
                text
              )}
            </div>
            {it.statement && <div className="dx-lab">{it.statement}</div>}
            {it.date && <div className="dx-lab dx-num">{it.date}</div>}
          </div>
        </li>
      );
    })}
  </ul>
);

const Note = ({ title, children }) => (
  <div style={{ border: `1px dashed ${STRONG}`, borderRadius: 40, padding: 20 }}>
    <p style={{ fontWeight: 600 }}>{title}</p>
    <p className="dx-lab" style={{ marginTop: 8 }}>
      {children}
    </p>
  </div>
);

export default function Screen() {
  const navigate = useNavigate();
  const [role, setRole] = React.useState("clinician");
  const routeParams = useParams();
  const [pid, setPid] = React.useState(
    PATIENTS.some((x) => x.id === routeParams.patientId) ? routeParams.patientId : "synth-hero-01",
  );
  const p = PATIENTS.find((x) => x.id === pid);
  const [loading, setLoading] = React.useState(true);
  const [asOf, setAsOf] = React.useState(p.defAsOf);
  const [asOfIn, setAsOfIn] = React.useState(p.defAsOf);
  const [asOfErr, setAsOfErr] = React.useState("");
  const [rescoring, setRescoring] = React.useState(false);
  const [cats, setCats] = React.useState(CATS);
  const [apiTl, setApiTl] = React.useState(null);
  const [activePack, setActivePack] = React.useState(null);
  const [signals, setSignals] = React.useState([]);
  const [scoredAsOf, setScoredAsOf] = React.useState("");
  const [criteria, setCriteria] = React.useState(null);
  const [adjust, setAdjust] = React.useState({ counter: [], alikes: [], before: "", alts: [] });
  const [cs, setCs] = React.useState(null);
  const apiAg = cs && Array.isArray(cs.evidence_against_items) ? cs.evidence_against_items : [];
  const apiConf = cs && Array.isArray(cs.conflicting_label_items) ? cs.conflicting_label_items : [];
  const apiAlt = cs && Array.isArray(cs.alternatives) ? cs.alternatives : [];
  const apiWork = cs && Array.isArray(cs.workup_items) ? cs.workup_items : [];
  const apiNeed = cs && Array.isArray(cs.what_we_need) ? cs.what_we_need : [];
  const apiPlain = cs && Array.isArray(cs.plain_statements) ? cs.plain_statements : [];
  const [order, setOrder] = React.useState("asc");
  const [panel, setPanel] = React.useState(null);
  const [apiSrc, setApiSrc] = React.useState(null);
  const [decisions, setDecisions] = React.useState({
    "synth-hero-02": [
      {
        id: 1,
        decision: "Need more info",
        reason:
          "Want the intake family-history answers and an SI-joint MRI before deciding on referral.",
        author: "Dr. Anita Patel",
        at: "24 Nov 2026, 09:12",
        tier: "Moderate",
        pack: "0.3.0",
      },
    ],
  });
  const [outcomes, setOutcomes] = React.useState({});
  const [dChoice, setDChoice] = React.useState("");
  const [dReason, setDReason] = React.useState("");
  const [dErr, setDErr] = React.useState("");
  const [dOk, setDOk] = React.useState("");
  const [pktErr, setPktErr] = React.useState("");
  const [pktOk, setPktOk] = React.useState("");
  const exportPacket = () => {
    setPacket("building");
    setPktErr("");
    setPktOk("");
    Promise.resolve()
      .then(() =>
        api.POST("/api/patients/{patient_id}/referral-packet", {
          params: { path: { patient_id: pid } },
        }),
      )
      .then((res) => {
        const d = res && res.data;
        if ((res && res.error) || !d || !d.url) {
          setPktErr("The referral packet could not be created. Try again.");
          setPacket("idle");
          return;
        }
        setPacket("ready");
        setPktOk(
          `Referral packet ready (condition pack v${d.packVersion}, generated ${d.generatedAt}). ${d.label || ""}`.trim(),
        );
        window.open(d.url, "_blank", "noopener");
      })
      .catch(() => {
        setPktErr("The referral packet could not be created. Try again.");
        setPacket("idle");
      });
  };
  const [oRes, setORes] = React.useState({
    "HLA-B27": "Not done",
    CRP: "Not done",
    "MRI of the SI joints": "Not done",
  });
  const [oNote, setONote] = React.useState("");
  const [oErr, setOErr] = React.useState("");
  const [oOk, setOOk] = React.useState("");
  const [packet, setPacket] = React.useState("idle");
  const closeRef = React.useRef(null);
  const trigRef = React.useRef(null);
  const panelRef = React.useRef(null);

  React.useEffect(() => {
    let live = true;
    api
      .GET("/api/patients/{patient_id}/timeline", {
        params: {
          path: { patient_id: pid },
          query: cats.length === CATS.length ? {} : { categories: cats },
        },
      })
      .then(({ data }) => {
        if (live) setApiTl(data && Array.isArray(data.items) ? data : null);
      })
      .catch(() => {
        if (live) setApiTl(null);
      });
    return () => {
      live = false;
    };
  }, [pid, cats]);
  React.useEffect(() => {
    let live = true;
    Promise.resolve()
      .then(() =>
        api.GET("/api/patients/{patient_id}/case-summary", {
          params: { path: { patient_id: pid }, query: { asOf } },
        }),
      )
      .then((res) => {
        if (live) setCs((res && res.data) || null);
      })
      .catch(() => {
        if (live) setCs(null);
      });
    return () => {
      live = false;
    };
  }, [pid, asOf]);
  React.useEffect(() => {
    let live = true;
    Promise.resolve()
      .then(() =>
        api.POST("/api/patients/{patient_id}/score", {
          params: { path: { patient_id: pid } },
          body: { asOfDate: asOf },
        }),
      )
      .then((res) => {
        const d = res && res.data;
        if (live) setScoredAsOf((d && (d.asOfDate || d.as_of_date)) || "");
        if (live) setSignals(d && Array.isArray(d.detectedSignals) ? d.detectedSignals : []);
        if (live) setCriteria((d && (d.criteriaResults || d.criteria_results)) || null);
        if (live)
          setAdjust({
            counter: (d && (d.counterEvidence || d.counter_evidence)) || [],
            alikes: (d && (d.lookAlikes || d.look_alikes)) || [],
            before: (d && (d.tierBeforeCounterEvidence || d.tier_before_counter_evidence)) || "",
            alts: (d && (d.namedAlternatives || d.named_alternatives)) || [],
          });
      })
      .catch(() => {
        if (live) setAdjust({ counter: [], alikes: [], before: "", alts: [] });
        if (live) setSignals([]);
        if (live) setCriteria(null);
      });
    return () => {
      live = false;
    };
  }, [pid, asOf]);
  React.useEffect(() => {
    if (rescoring) return undefined;
    let live = true;
    api
      .GET("/api/condition-pack/active")
      .then(({ data }) => {
        if (live && data && typeof data.name === "string" && typeof data.version === "string") {
          setActivePack({ name: data.name, version: data.version });
        }
      })
      .catch(() => {});
    return () => {
      live = false;
    };
  }, [pid, rescoring]);
  React.useEffect(() => {
    if (!loading) return undefined;
    const t = setTimeout(() => setLoading(false), 500);
    return () => clearTimeout(t);
  }, [loading, pid]);
  React.useEffect(() => {
    if (loading || role !== "clinician") return;
    if (typeof performance !== "undefined" && typeof performance.mark === "function") {
      performance.mark("case-summary-rendered", { detail: { patientId: pid } });
    }
  }, [loading, role, pid]);
  React.useEffect(() => {
    if (!rescoring) return undefined;
    const t = setTimeout(() => {
      setAsOf(asOfIn);
      setRescoring(false);
    }, 500);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [rescoring]);
  React.useEffect(() => {
    if (panel) {
      if (closeRef.current) closeRef.current.focus();
    } else if (trigRef.current && trigRef.current.focus) {
      trigRef.current.focus();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [panel === null]);

  const pickPatient = (id) => {
    const np = PATIENTS.find((x) => x.id === id);
    setPid(id);
    setAsOf(np.defAsOf);
    setAsOfIn(np.defAsOf);
    setAsOfErr("");
    setRescoring(false);
    setCats(CATS);
    setPanel(null);
    setDChoice("");
    setDReason("");
    setDErr("");
    setDOk("");
    setOErr("");
    setOOk("");
    setONote("");
    setORes({ "HLA-B27": "Not done", CRP: "Not done", "MRI of the SI joints": "Not done" });
    setPacket("idle");
    setLoading(true);
  };

  const openSrc = (ids, hl, sent, ev) => {
    trigRef.current = ev && ev.currentTarget ? ev.currentTarget : document.activeElement;
    setPanel({ ids, i: 0, hl: hl || null, sent: sent || null });
    if (sent) {
      Promise.resolve()
        .then(() =>
          api.GET("/api/sources/{source_type}/{source_ref_id}", {
            params: { path: { source_type: "record", source_ref_id: ids[0] } },
          }),
        )
        .then((res) => {
          const d = res && res.data;
          if (d && typeof d.text === "string" && Array.isArray(d.quote_offsets)) {
            setPanel((cur) =>
              cur && cur.sent === sent ? { ...cur, srcText: d.text, offs: d.quote_offsets } : cur,
            );
          }
        })
        .catch(() => {});
    }
  };
  const closePanel = () => setPanel(null);
  const openApi = (type, ref) => (ev) => {
    ev.preventDefault();
    const trigger = ev.currentTarget;
    setApiSrc({ type, ref, y: window.scrollY, trigger, state: "loading", data: null });
    Promise.resolve()
      .then(() =>
        api.GET("/api/sources/{source_type}/{source_ref_id}", {
          params: { path: { source_type: type, source_ref_id: ref } },
        }),
      )
      .then((res) => {
        const d = res && res.data;
        setApiSrc((cur) =>
          cur && cur.ref === ref ? { ...cur, state: d ? "ready" : "error", data: d || null } : cur,
        );
      })
      .catch(() => {
        setApiSrc((cur) => (cur && cur.ref === ref ? { ...cur, state: "error" } : cur));
      });
  };
  const closeApi = () => {
    const cur = apiSrc;
    setApiSrc(null);
    if (cur) {
      window.scrollTo(0, cur.y);
      if (cur.trigger && cur.trigger.focus) cur.trigger.focus({ preventScroll: true });
    }
  };
  const onPanelKey = (e) => {
    if (e.key === "Escape") {
      e.stopPropagation();
      closePanel();
      return;
    }
    if (e.key === "Tab" && panelRef.current) {
      const f = panelRef.current.querySelectorAll(
        'button,[href],input,select,textarea,[tabindex]:not([tabindex="-1"])',
      );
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

  const submitAsOf = (e) => {
    e.preventDefault();
    if (!/^\d{4}-\d{2}-\d{2}$/.test(asOfIn)) {
      setAsOfErr("Enter a full as-of date. Your last scored date is still showing.");
      return;
    }
    if (asOfIn > TODAY) {
      setAsOfErr(
        `The as-of date cannot be after today (${fmt(TODAY)}). Your entry is kept so you can correct it.`,
      );
      return;
    }
    setAsOfErr("");
    setRescoring(true);
  };
  const jumpTo = (d) => {
    setAsOfIn(d);
    setAsOfErr("");
    setRescoring(true);
  };

  const res = scoreAt(p, asOf);
  const outs = outcomes[pid] || [];
  const lastOut = outs[0];
  const outActive = !!lastOut && asOf >= lastOut.asOf && res.tier !== "Insufficient history";
  const tier = outActive ? lastOut.newTier : res.tier;
  const rp = replay(p);
  const decs = decisions[pid] || [];
  const age = Math.floor(mDiff(p.dob, TODAY) / 12);
  const ageAsOf = Math.floor(mDiff(p.dob, asOf) / 12);

  const shown = p.tl
    .filter((x) => (x.av || x.d) <= asOf)
    .sort((a, b) => (a.d < b.d ? -1 : a.d > b.d ? 1 : 0));
  const later = p.tl.length - shown.length;
  let hiddenCat = shown.filter((x) => !cats.includes(x.cat)).length;
  let totalCount = shown.length;
  let rows = [];
  if (apiTl) {
    const SRC = { record: R, claim: C, intake: Y };
    const merged = [
      ...apiTl.items.map((x) => ({
        at: x.date,
        r: {
          kind: "item",
          key: x.id,
          x: {
            id: x.id,
            d: x.date,
            cat: x.category,
            t: x.description,
            tags: x.sources.map((s) => SRC[s] || s),
            links: (x.source_links || x.sourceLinks || []).map((l) => ({
              tag: l.tag,
              href: `/api/sources/${l.source_type || l.sourceType}/${l.source_ref_id || l.sourceRefId}`,
            })),
            nir: !!x.annotation || (x.sources.includes("intake") && x.sources.length === 1),
          },
        },
      })),
      ...apiTl.gaps.map((g) => ({
        at: g.start_date,
        r:
          g.kind === "unreachable_history"
            ? { kind: "band", key: "band" + g.start_date, end: g.end_date, note: "" }
            : { kind: "gap", key: "g" + g.start_date, a: g.start_date, b: g.end_date, n: g.months },
      })),
    ].sort((a, b) => (a.at < b.at ? -1 : a.at > b.at ? 1 : 0));
    rows = merged.map((m) => m.r);
    hiddenCat = apiTl.hidden_count;
    totalCount = apiTl.items.length + apiTl.hidden_count;
  } else if (p.unreach && asOf >= p.unreach.end) rows.push({ kind: "band", key: "band" });
  if (!apiTl)
    shown.forEach((x, i) => {
      if (i > 0 && mDiff(shown[i - 1].d, x.d) >= 12)
        rows.push({
          kind: "gap",
          key: "g" + x.id,
          a: shown[i - 1].d,
          b: x.d,
          n: mDiff(shown[i - 1].d, x.d),
        });
      if (cats.includes(x.cat)) rows.push({ kind: "item", key: x.id, x });
    });
  if (order === "desc") rows = rows.slice().reverse();
  const hasSrc = (t) =>
    apiTl
      ? (apiTl.header?.sources_present || []).includes(
          t === R ? "record" : t === C ? "claim" : "intake",
        )
      : shown.some((x) => x.tags.includes(t));
  const reachFrom = apiTl ? apiTl.header?.earliest_reachable_date : p.reach;
  const reachSpan = apiTl ? apiTl.header?.span : durL(Math.max(res.span, 0));

  const findings = extractFindings(p, asOf);
  const reports = shown.filter((x) => x.rep);

  const crit = CRIT.map((c) => {
    const v = p.c[c.k];
    let r;
    if (v && (!v[2] || v[2] <= asOf)) r = { status: v[0], note: v[1], ref: v[3], d: v[2] };
    else if (v) r = { status: "unknown", note: `Not available as of ${fmt(asOf)}. ${c.h}` };
    else r = { status: "unknown", note: c.h };
    if (c.k === "entry" && p.unreach && r.status === "unknown")
      r.note = `${c.h}. History is not reachable before ${fmt(p.unreach.end)}`;
    return { ...c, ...r, earned: r.status === "met" ? c.pts : 0 };
  });
  const sTotal = crit.reduce((s, c) => s + c.earned, 0);
  const sMax = CRIT.reduce((s, c) => s + c.pts, 0);
  const flags = crit.filter((c) => c.k !== "entry");
  const cnt = (s) => flags.filter((c) => c.status === s).length;
  const spartanOk = ageAsOf <= 45;

  const needs = [];
  if (res.span < PACK.sufficiency)
    needs.push(
      `Reachable history of ${PACK.sufficiency} months or more. ${Math.max(res.span, 0)} months are reachable as of ${fmt(asOf)}.`,
    );
  if (p.unreach)
    needs.push(
      `Records from before ${fmt(p.unreach.end)}, to date the onset of back pain. ${p.unreach.note}`,
    );
  if (!shown.some((x) => x.tags.includes(Y)))
    needs.push(
      "A completed symptom intake: morning stiffness, night pain, response to exercise and NSAIDs, family history.",
    );
  if (!shown.some((x) => x.cat === "Laboratory"))
    needs.push("A CRP or HLA-B27 result. None is in the reachable history.");

  const wk = p.w.map((w) => {
    const it = w[2] ? byId(p, w[2]) : null;
    const done = it && (it.av || it.d) <= asOf;
    return { name: w[0], why: w[1], done: !!done, d: it ? it.d : null, result: w[3], ref: w[2] };
  });
  const suppAlt = p.alt.filter((a) => asOf >= a.from);

  const saveDecision = (e) => {
    e.preventDefault();
    setDOk("");
    if (!dChoice) {
      setDErr("Choose agree, disagree or need more info before saving.");
      return;
    }
    if (dChoice !== "Agree" && !dReason.trim()) {
      setDErr(
        "A reason is required when you disagree or need more information. Your choice is kept.",
      );
      return;
    }
    setDErr("");
    const choice = dChoice;
    const reason = dReason.trim();
    Promise.resolve()
      .then(() =>
        api.POST("/api/patients/{patient_id}/decisions", {
          params: { path: { patient_id: pid } },
          body: { decision: choice.toLowerCase().replace(/ /g, "_"), reason: reason || null },
        }),
      )
      .then((res) => {
        const d = res && res.data;
        if (res && res.error) {
          setDErr("The decision could not be saved. Your choice is kept.");
          return;
        }
        const entry = {
          id: (d && d.id) || Date.now(),
          decision: choice,
          reason,
          author: (d && (d.authorEmail || d.authorId)) || CLIN.name,
          at: d && d.recordedAt ? new Date(d.recordedAt).toLocaleString() : nowStamp(),
          tier: (d && d.tierShown) || tier,
          pack: (d && d.packVersion) || PACK.version,
        };
        setDecisions((prev) => ({ ...prev, [pid]: [entry, ...(prev[pid] || [])] }));
        setDOk(`Decision saved: ${choice}. Earlier decisions are kept below.`);
        setDChoice("");
        setDReason("");
      })
      .catch(() => {
        setDErr("The decision could not be saved. Your choice is kept.");
      });
  };

  const saveOutcome = (e) => {
    e.preventDefault();
    setOOk("");
    const vals = Object.values(oRes);
    if (vals.every((v) => v === "Not done")) {
      setOErr("Enter at least one result. Select the result for each test that was done.");
      return;
    }
    setOErr("");
    const snap = { ...oRes };
    const wire = (v) => (v === "Not done" ? null : v.toLowerCase());
    const noteText = oNote.trim();
    Promise.resolve()
      .then(() =>
        api.POST("/api/patients/{patient_id}/outcomes", {
          params: { path: { patient_id: pid } },
          body: {
            hla_b27_result: wire(snap["HLA-B27"]),
            crp_result: wire(snap.CRP),
            si_joint_mri_result: wire(snap["MRI of the SI joints"]),
          },
        }),
      )
      .then((res) => {
        const d = res && res.data;
        if (!d || res.error) {
          setOErr("The outcome could not be saved. Your results are kept.");
          return;
        }
        const negative = d.outcome === "negative";
        const verdict = negative
          ? "Workup negative"
          : d.outcome.charAt(0).toUpperCase() + d.outcome.slice(1);
        const note =
          d.tier !== d.previous_tier
            ? `Tier lowered from ${d.previous_tier} to ${d.tier}${
                d.applied_rule ? ` by rule ${d.applied_rule}` : ""
              }. Reason: ${d.reason}.`
            : d.applied_rule
              ? `Tier stays ${d.tier}. Rule ${d.applied_rule} applied.`
              : `Tier stays ${d.tier}. The pack defines no adjustment rule for this result.`;
        const entry = {
          id: d.id,
          tests: snap,
          verdict,
          prev: d.previous_tier,
          newTier: d.tier,
          rule: d.applied_rule || null,
          reason: d.reason,
          note: noteText,
          at: d.recorded_at ? new Date(d.recorded_at).toLocaleString() : nowStamp(),
          asOf,
          pack: PACK.version,
          msg: note,
        };
        setOutcomes((prev) => ({ ...prev, [pid]: [entry, ...(prev[pid] || [])] }));
        setOOk(note);
        setONote("");
        setORes({ "HLA-B27": "Not done", CRP: "Not done", "MRI of the SI joints": "Not done" });
      })
      .catch(() => {
        setOErr("The outcome could not be saved. Your results are kept.");
      });
  };

  const descr = {
    High: "Consider axSpA. The reasons are listed here, each linked to its source record.",
    Moderate:
      "Consider axSpA. The evidence points both ways. Read the evidence against before deciding.",
    Low: "No flag raised. The absence of a flag is not a negative finding.",
    "Insufficient history":
      "Too little reachable history to score. This is not reassurance. It means we cannot tell yet.",
  }[tier];

  const pItem = panel ? byId(p, panel.ids[panel.i]) : null;
  const toggleCat = (c) => setCats(cats.includes(c) ? cats.filter((x) => x !== c) : [...cats, c]);

  const meterPct = Math.max(0, Math.min(100, res.final));

  return (
    <div
      className="dx"
      style={{
        background: "var(--brand-bg)",
        fontFamily: brand.fontBody,
        minHeight: "100%",
        "--dx-ink": brand.backgroundColor,
      }}
    >
      <style>{CSS}</style>

      <header
        style={{
          display: "flex",
          flexWrap: "wrap",
          gap: 24,
          justifyContent: "space-between",
          alignItems: "flex-end",
          marginBottom: 24,
        }}
      >
        <div style={{ minWidth: 0 }}>
          <button type="button" className="dx-link" onClick={() => navigate("worklist")}>
            <Ic n="ArrowLeft" /> Back to worklist
          </button>
          <h1
            style={{
              fontSize: 28,
              lineHeight: 1.2,
              fontWeight: 700,
              letterSpacing: "-0.01em",
              margin: "8px 0",
            }}
          >
            {p.name}
          </h1>
          <p className="dx-lab dx-num">
            {p.id} · age {age} · born {fmt(p.dob)} · opened from the worklist
          </p>
          <div style={{ marginTop: 12 }}>
            <Pill v="dashed" icon="FileText">
              Synthetic demonstration data, not a clinical document
            </Pill>
          </div>
          <p className="dx-lab" style={{ marginTop: 8 }}>
            No energy-sector rule (NERC CIP, IEC 62443, meter data handling) has been applied. The
            discovery intake tagged this project Energy &amp; Utilities, but the product is digital
            health. Assumption awaiting the human to confirm or correct.
          </p>
        </div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: 16 }}>
          <div style={{ minWidth: 220 }}>
            <label
              htmlFor="sel-case"
              className="dx-lab"
              style={{ display: "block", marginBottom: 8 }}
            >
              Case
            </label>
            <select
              id="sel-case"
              className="dx-in"
              style={{ background: brand.accentColor }}
              value={pid}
              onChange={(e) => pickPatient(e.target.value)}
            >
              {PATIENTS.map((x) => (
                <option key={x.id} value={x.id}>
                  {x.name} · {x.id}
                </option>
              ))}
            </select>
          </div>
          <div style={{ minWidth: 220 }}>
            <label
              htmlFor="sel-role"
              className="dx-lab"
              style={{ display: "block", marginBottom: 8 }}
            >
              Viewing as
            </label>
            <select
              id="sel-role"
              className="dx-in"
              style={{ background: brand.accentColor }}
              value={role}
              onChange={(e) => setRole(e.target.value)}
            >
              <option value="clinician">Clinician · {CLIN.name}</option>
              <option value="viewer">Demo viewer</option>
            </select>
          </div>
        </div>
      </header>

      {role === "viewer" && (
        <section
          aria-labelledby="h-denied"
          className="dx-card dx-fade"
          style={{ background: brand.primaryColor, padding: 40, maxWidth: 720 }}
        >
          <Pill v="dashed" icon="AlertCircle">
            Access refused
          </Pill>
          <h2 id="h-denied" className="dx-h2" style={{ marginTop: 16 }}>
            Case summaries are for clinicians
          </h2>
          <p style={{ color: MUTED, marginBottom: 24 }}>
            Your demo-viewer account can open the odyssey replay. It cannot open case summaries, the
            worklist, decisions or the evaluation view. To get clinician access, ask the team that
            provisioned your account.
          </p>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 16 }}>
            <button type="button" className="dx-btn" onClick={() => navigate("odyssey-replay")}>
              Open the odyssey replay <Ic n="ArrowRight" />
            </button>
            <button type="button" className="dx-btn2" onClick={() => setRole("clinician")}>
              Switch back to clinician
            </button>
          </div>
        </section>
      )}

      {role === "clinician" && loading && (
        <div role="status" aria-live="polite" aria-busy="true">
          <p className="dx-lab" style={{ marginBottom: 16 }}>
            Loading the case for {p.name}: merging records, claims and intake answers, then scoring.
          </p>
          <div className="dx-grid">
            <div className="dx-skel dx-s2" style={{ height: 360 }} />
            <div className="dx-skel" style={{ height: 360 }} />
            <div className="dx-skel" style={{ height: 200 }} />
            <div className="dx-skel" style={{ height: 200 }} />
            <div className="dx-skel" style={{ height: 200 }} />
          </div>
        </div>
      )}

      {role === "clinician" && !loading && (
        <main>
          {/* Row A: tier + scoring */}
          <div className="dx-grid">
            <section
              aria-labelledby="h-tier"
              className="dx-card dx-s2 dx-fade"
              style={{ background: brand.primaryColor, padding: 40 }}
            >
              <p className="dx-lab dx-num">
                Scored as of {fmt(scoredAsOf || asOf)} · {PACK.name} v{PACK.version} · scored on{" "}
                {fmt(TODAY)}
              </p>
              <h2 id="h-tier" className="dx-h2" style={{ marginTop: 8 }}>
                Where this case stands
              </h2>
              <div
                style={{
                  display: "flex",
                  flexWrap: "wrap",
                  alignItems: "center",
                  gap: 16,
                  margin: "16px 0",
                }}
              >
                <span aria-live="polite">
                  <TierPill tier={tier} big />
                </span>
                {tier !== "Insufficient history" && (
                  <span className="dx-lab dx-num">
                    Final score {outActive ? "adjusted by workup outcome" : res.final}
                  </span>
                )}
              </div>
              <p>{descr}</p>
              {tier === "Low" && outActive && (
                <p style={{ marginTop: 8 }}>
                  Workup came back negative, so the flag is closed for now. Symptoms that change
                  should prompt a fresh look.
                </p>
              )}
              {outActive && lastOut.newTier !== lastOut.prev && (
                <div className="dx-in-anim" style={{ marginTop: 16 }}>
                  <Note
                    title={`Workup negative: tier lowered from ${lastOut.prev} to ${lastOut.newTier}`}
                  >
                    Rule {lastOut.rule} from pack v{lastOut.pack}. The previous tier stays in the
                    outcome history below.
                  </Note>
                </div>
              )}
              {tier !== "Insufficient history" && res.capped && (
                <p className="dx-lab" style={{ marginTop: 8 }}>
                  Tier held at {p.cap.tier} by ceiling rule {p.cap.rule}; the raw score reached
                  High.
                </p>
              )}
              <p className="dx-lab" style={{ marginTop: 16 }}>
                This is a consideration, not a diagnosis. DiagnosAI does not recommend treatment and
                has no way to order, schedule or bill.
              </p>

              <h3 style={{ fontSize: 15, fontWeight: 600, margin: "24px 0 8px" }}>
                {tier === "Insufficient history"
                  ? "Signals in the reachable history (not scored)"
                  : "Top evidence for"}
              </h3>
              <EvList
                items={res.forEv.slice(0, 5)}
                p={p}
                open={openSrc}
                empty={
                  <Note title="No signals detected as of this date">
                    Nothing in the data available on or before {fmt(asOf)} matches the pack's signal
                    map. That is not a negative finding.
                  </Note>
                }
              />
              {res.forEv.length > 5 && (
                <p className="dx-lab" style={{ marginTop: 8 }}>
                  {res.forEv.length - 5} further signal{res.forEv.length - 5 > 1 ? "s" : ""} counted
                  in the score; the five heaviest are shown.
                </p>
              )}
            </section>

            <Section
              id="h-score"
              title="Scoring"
              sub="Point-in-time: only data dated on or before the chosen date is used."
            >
              <form onSubmit={submitAsOf} noValidate>
                <label
                  htmlFor="in-asof"
                  className="dx-lab"
                  style={{ display: "block", marginBottom: 8 }}
                >
                  Score as of
                </label>
                <input
                  id="in-asof"
                  type="date"
                  className="dx-in"
                  style={{ background: brand.accentColor }}
                  value={asOfIn}
                  max={TODAY}
                  onChange={(e) => setAsOfIn(e.target.value)}
                  aria-invalid={!!asOfErr}
                  aria-describedby={asOfErr ? "err-asof" : undefined}
                />
                {asOfErr && (
                  <p id="err-asof" role="alert" style={{ marginTop: 8, fontSize: 13 }}>
                    <Ic n="AlertCircle" /> {asOfErr}
                  </p>
                )}
                <div style={{ marginTop: 12 }}>
                  <button
                    type="submit"
                    className="dx-btn"
                    disabled={rescoring}
                    aria-busy={rescoring}
                  >
                    {rescoring ? "Re-scoring…" : "Re-score as of this date"}
                  </button>
                </div>
              </form>

              <div style={{ margin: "24px 0 8px" }}>
                {res.insufficient ? (
                  <p className="dx-lab">
                    Not scored: {Math.max(res.span, 0)} months reachable as of {fmt(asOf)}; the pack
                    needs {PACK.sufficiency}.
                  </p>
                ) : (
                  <>
                    <div
                      role="img"
                      aria-label={`Final score ${res.final} of 100. Moderate from ${PACK.moderate}, High from ${PACK.high}.`}
                      style={{
                        position: "relative",
                        height: 16,
                        borderRadius: 999,
                        background: brand.accentColor,
                        border: `1px solid ${HAIR}`,
                      }}
                    >
                      <div
                        style={{
                          width: `${meterPct}%`,
                          height: "100%",
                          borderRadius: 999,
                          background: "var(--brand-fg)",
                          transition: "width 500ms ease-out",
                        }}
                      />
                      {[PACK.moderate, PACK.high].map((t) => (
                        <span
                          key={t}
                          style={{
                            position: "absolute",
                            left: `${t}%`,
                            top: -8,
                            bottom: -8,
                            width: 1,
                            background: STRONG,
                          }}
                        />
                      ))}
                    </div>
                    <div
                      className="dx-lab dx-num"
                      style={{ position: "relative", height: 20, marginTop: 8 }}
                    >
                      <span style={{ position: "absolute", left: 0 }}>0</span>
                      <span
                        style={{
                          position: "absolute",
                          left: `${PACK.moderate}%`,
                          transform: "translateX(-50%)",
                        }}
                      >
                        {PACK.moderate}
                      </span>
                      <span
                        style={{
                          position: "absolute",
                          left: `${PACK.high}%`,
                          transform: "translateX(-50%)",
                        }}
                      >
                        {PACK.high}
                      </span>
                      <span style={{ position: "absolute", right: 0 }}>100</span>
                    </div>
                  </>
                )}
              </div>

              <dl
                className="dx-num"
                style={{
                  display: "grid",
                  gridTemplateColumns: "auto 1fr",
                  gap: "8px 16px",
                  fontSize: 13,
                }}
              >
                <dt style={{ color: MUTED }}>Rules contribution</dt>
                <dd style={{ textAlign: "right" }}>
                  {res.insufficient ? "not scored" : `${res.rules} (+${res.plus} − ${res.minus})`}
                </dd>
                <dt style={{ color: MUTED }}>Imported model score</dt>
                <dd style={{ textAlign: "right" }}>
                  {p.model != null ? `${p.model.toFixed(2)} · ${PACK.model}` : "none supplied"}
                </dd>
                <dt style={{ color: MUTED }}>Reachable history</dt>
                <dd style={{ textAlign: "right" }}>{Math.max(res.span, 0)} months</dd>
                <dt style={{ color: MUTED }}>Condition pack</dt>
                <dd style={{ textAlign: "right" }}>
                  {activePack ? `${activePack.name} v${activePack.version}` : `v${PACK.version}`}
                </dd>
              </dl>
              <p className="dx-lab" style={{ marginTop: 12 }}>
                {p.model != null
                  ? `Combination rule: final = ${PACK.wRules} × rules + ${PACK.wModel} × model (0 to 100). Moderate from ${PACK.moderate}, High from ${PACK.high}.`
                  : "No model score was supplied for this patient, so the tier is produced from the rules alone."}
              </p>
              {p.cap && (
                <p className="dx-lab" style={{ marginTop: 8 }}>
                  Ceiling rule {p.cap.rule}:{" "}
                  {res.capped
                    ? `applied, tier held at ${p.cap.tier}`
                    : res.capOn
                      ? "in force, not binding at this score"
                      : "not yet in force on this date"}
                  .
                </p>
              )}

              <Pill v="outline" icon="Clock">
                Replay across history
              </Pill>
              <div style={{ margin: "12px 0 0" }}>
                {[
                  ["Moderate or higher", rp.mod],
                  ["High", rp.high],
                ].map(([l, r]) => (
                  <div
                    key={l}
                    className="dx-row"
                    style={{ padding: "12px 0", alignItems: "center" }}
                  >
                    <div>
                      <div style={{ fontSize: 13, color: MUTED }}>First reached {l}</div>
                      <div className="dx-num" style={{ fontWeight: 600 }}>
                        {r ? fmt(r.d) : "Not reached"}
                      </div>
                      {r && <div className="dx-lab dx-num">{r.n} signals present then</div>}
                    </div>
                    {r && (
                      <button
                        type="button"
                        className="dx-btn2"
                        onClick={() => jumpTo(r.d)}
                        aria-label={`Re-score as of ${fmt(r.d)}`}
                      >
                        Score then
                      </button>
                    )}
                  </div>
                ))}
                <p className="dx-lab dx-num" style={{ marginTop: 8 }}>
                  {p.simDx
                    ? rp.high
                      ? `Lead time to the simulated diagnosis (${fmt(p.simDx)}): ${durL(mDiff(rp.high.d, p.simDx))} from the first High.`
                      : `Simulated diagnosis ${fmt(p.simDx)}; High never reached.`
                    : "No simulated diagnosis date in this dataset, so no lead time is reported."}
                </p>
              </div>
            </Section>
          </div>

          {/* Row B: against, conflicting labels, alternatives */}
          <div className="dx-grid">
            <Section
              id="h-against"
              title="Evidence against"
              sub="Counter-evidence rules from the pack that pull the tier down."
            >
              <EvList
                items={res.agEv}
                p={p}
                open={openSrc}
                against
                empty={
                  apiAg.length > 0 ? null : (
                    <Note title="No counter-evidence was found">
                      {cs && typeof cs.evidence_against_statement === "string"
                        ? cs.evidence_against_statement
                        : `No counter-evidence rule fired on data available as of ${fmt(asOf)}. This section stays visible so its absence is clear.`}
                    </Note>
                  )
                }
              />
              {apiAg.length > 0 && <ApiItems items={apiAg} testId="against" openApi={openApi} />}
              {apiPlain.map((s) => (
                <p key={s} style={{ marginTop: 8 }}>
                  {s}
                </p>
              ))}
              {res.agEv.length > 0 && (
                <p className="dx-lab dx-num" style={{ marginTop: 8 }}>
                  Total adjustment: −{res.minus} rules points.
                </p>
              )}
            </Section>

            <Section
              id="h-conf"
              title="Conflicting labels"
              sub="Labels already in the record that point away from axSpA."
            >
              {apiConf.length > 0 && (
                <ApiItems items={apiConf} testId="conflicting" openApi={openApi} />
              )}
              {apiConf.length > 0 ? null : p.conf.filter((c) => c.d <= asOf).length === 0 ? (
                <Note title="No conflicting labels in the record">
                  Nothing on the problem list or in the claims contradicts the flag as of{" "}
                  {fmt(asOf)}.
                </Note>
              ) : (
                <ul>
                  {p.conf
                    .filter((c) => c.d <= asOf)
                    .map((c) => (
                      <li key={c.ref} className="dx-row">
                        <div style={{ flex: "1 1 200px" }}>
                          <div style={{ fontWeight: 600 }}>{c.label}</div>
                          <div className="dx-lab">{c.note}</div>
                          <div className="dx-lab dx-num" style={{ marginTop: 8 }}>
                            {fmt(c.d)}
                          </div>
                        </div>
                        <SrcBtn
                          label={c.label}
                          onClick={(ev) => openSrc([c.ref], null, null, ev)}
                        />
                      </li>
                    ))}
                </ul>
              )}
              {p.confNote && p.conf.length > 0 && <p style={{ marginTop: 16 }}>{p.confNote}</p>}
            </Section>

            <Section
              id="h-alt"
              title="Named alternatives"
              sub="Patterns to consider. None is a diagnosis."
            >
              {apiAlt.length > 0 ? (
                apiAlt.map((a) => (
                  <div key={a.id || a.name} data-api-alternative={a.id}>
                    <h3 style={{ fontSize: 15, fontWeight: 600 }}>{a.name}</h3>
                    <p className="dx-lab">{a.statement}</p>
                    <ul style={{ marginTop: 8 }}>
                      {(a.supporting_items || []).map((s, i) => (
                        <li
                          key={`${s.description}-${i}`}
                          className="dx-row"
                          style={{ padding: 12 }}
                        >
                          <div style={{ flex: "1 1 160px" }}>
                            <div>
                              {s.source_type && s.source_ref_id ? (
                                <a
                                  href={srcHref(s.source_type, s.source_ref_id)}
                                  onClick={openApi(s.source_type, s.source_ref_id)}
                                >
                                  {s.description}
                                </a>
                              ) : (
                                s.description
                              )}
                            </div>
                            {s.date && <div className="dx-lab dx-num">{s.date}</div>}
                          </div>
                        </li>
                      ))}
                    </ul>
                    {a.suggested_next_step && (
                      <p style={{ marginTop: 12 }}>
                        <strong>Suggested next step:</strong> {a.suggested_next_step}
                      </p>
                    )}
                  </div>
                ))
              ) : suppAlt.length === 0 ? (
                <Note title="No look-alike rule fired">
                  No configured look-alike pattern matches the data as of {fmt(asOf)}. DiagnosAI
                  names only axSpA and its configured look-alikes.
                </Note>
              ) : (
                suppAlt.map((a) => (
                  <div key={a.name} className="dx-in-anim">
                    <h3 style={{ fontSize: 15, fontWeight: 600 }}>{a.name}</h3>
                    <ul style={{ marginTop: 8 }}>
                      {a.support
                        .filter((s) => {
                          const it = byId(p, s[1]);
                          return it && (it.av || it.d) <= asOf;
                        })
                        .map((s) => (
                          <li key={s[0]} className="dx-row" style={{ padding: 12 }}>
                            <div style={{ flex: "1 1 160px" }}>
                              <div>{s[0]}</div>
                              <div className="dx-lab dx-num">{fmt(byId(p, s[1]).d)}</div>
                            </div>
                            <SrcBtn
                              label={s[0]}
                              onClick={(ev) => openSrc([s[1]], null, null, ev)}
                            />
                          </li>
                        ))}
                    </ul>
                    <p style={{ marginTop: 12 }}>
                      <strong>Suggested next step:</strong> {a.next}
                    </p>
                  </div>
                ))
              )}
            </Section>
          </div>

          {/* Row C: criteria + workup */}
          <div className="dx-grid">
            <Section
              id="h-crit"
              title="ASAS and SPARTAN criteria"
              span2
              sub="Each criterion is met, not met or unknown. Unknown is never counted as not met."
            >
              <div style={{ overflowX: "auto" }}>
                <table>
                  <thead>
                    <tr>
                      <th scope="col">Criterion</th>
                      <th scope="col">Status</th>
                      <th scope="col">SPARTAN points</th>
                      <th scope="col">Evidence, or what would resolve it</th>
                    </tr>
                  </thead>
                  <tbody>
                    {crit.map((c) => (
                      <tr key={c.k}>
                        <td style={{ minWidth: 220 }}>
                          <div style={{ fontWeight: 600 }}>{c.l}</div>
                          <div className="dx-lab">{c.f}</div>
                        </td>
                        <td style={{ whiteSpace: "nowrap" }}>
                          <StatusPill s={c.status} />
                          {c.status === "unknown" && (
                            <div className="dx-lab" style={{ marginTop: 8 }}>
                              Data not available
                            </div>
                          )}
                        </td>
                        <td className="dx-num" style={{ whiteSpace: "nowrap" }}>
                          {c.earned} of {c.pts}
                        </td>
                        <td style={{ minWidth: 220 }}>
                          <div>
                            {c.status === "unknown" ? (
                              <>
                                <span className="dx-lab">Would resolve it: </span>
                                {c.note}
                              </>
                            ) : (
                              c.note
                            )}
                          </div>
                          {c.ref && (
                            <div
                              style={{
                                marginTop: 8,
                                display: "flex",
                                gap: 8,
                                alignItems: "center",
                                flexWrap: "wrap",
                              }}
                            >
                              {c.d && <span className="dx-lab dx-num">{fmt(c.d)}</span>}
                              <SrcBtn
                                label={c.l}
                                onClick={(ev) => openSrc([c.ref], null, null, ev)}
                              />
                            </div>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <div
                style={{ display: "flex", flexWrap: "wrap", gap: 24, marginTop: 24 }}
                className="dx-num"
              >
                <div style={{ flex: "1 1 240px" }}>
                  <h3 style={{ fontSize: 15, fontWeight: 600 }}>ASAS referral</h3>
                  <p>
                    Entry criterion:{" "}
                    <strong>
                      {crit[0].status === "met"
                        ? "met"
                        : crit[0].status === "notmet"
                          ? "not met"
                          : "unknown, data not available"}
                    </strong>
                    .
                  </p>
                  <p className="dx-lab">
                    Additional flags: {cnt("met")} met, {cnt("notmet")} not met, {cnt("unknown")}{" "}
                    unknown.
                  </p>
                </div>
                <div style={{ flex: "1 1 240px" }}>
                  <h3 style={{ fontSize: 15, fontWeight: 600 }}>SPARTAN total</h3>
                  {spartanOk ? (
                    <>
                      <p>
                        <strong>
                          {sTotal} of {sMax} points.
                        </strong>{" "}
                        Configured referral threshold: {PACK.spartan}.
                      </p>
                      <p className="dx-lab">
                        Threshold{" "}
                        {sTotal >= PACK.spartan
                          ? "reached"
                          : `not reached, ${PACK.spartan - sTotal} point${PACK.spartan - sTotal > 1 ? "s" : ""} short`}
                        .{" "}
                        {cnt("unknown") + (crit[0].status === "unknown" ? 1 : 0) > 0
                          ? "Unknown items could still add points."
                          : ""}
                      </p>
                    </>
                  ) : (
                    <p className="dx-lab">
                      SPARTAN applies to adults aged 45 or under; this patient is {ageAsOf} as of{" "}
                      {fmt(asOf)}.
                    </p>
                  )}
                </div>
              </div>
              <p className="dx-lab" style={{ marginTop: 16 }}>
                Points and the threshold come from the pack and still need a clinical
                informaticist's review.
              </p>
            </Section>

            <Section
              id="h-work"
              title={tier === "Insufficient history" ? "What we need" : "Suggested workup"}
              sub={
                tier === "Insufficient history"
                  ? "Shown in place of a scored workup."
                  : "Suggestions only, each with its reason."
              }
            >
              {tier === "Insufficient history" ? (
                <ol className="dx-num">
                  {(apiNeed.length > 0 ? apiNeed : needs).map((n, i) => (
                    <li key={i} className="dx-row" style={{ flexWrap: "nowrap", gap: 12 }}>
                      <Pill v="dashed">{i + 1}</Pill>
                      <span>{n}</span>
                    </li>
                  ))}
                </ol>
              ) : tier === "Low" ? (
                <Note title="No workup suggested at this tier">
                  Low means no flag was raised from the data on hand. The absence of a flag is not a
                  negative finding. Complete any missing intake or labs to sharpen it.
                </Note>
              ) : apiWork.length > 0 ? (
                <ul data-api-list="workup">
                  {apiWork.map((w, i) => (
                    <li
                      key={`${w.name}-${i}`}
                      className="dx-row"
                      style={{ flexDirection: "column", gap: 8 }}
                    >
                      <div
                        style={{ display: "flex", flexWrap: "wrap", gap: 8, alignItems: "center" }}
                      >
                        <span style={{ fontWeight: 600 }}>{w.name}</span>
                        {w.status === "done" ? (
                          <Pill v="solid" icon="CheckCircle">
                            Already done
                          </Pill>
                        ) : (
                          <Pill v="outline">Suggested</Pill>
                        )}
                      </div>
                      <p>{w.reason}</p>
                      {w.status === "done" && (
                        <p className="dx-lab dx-num">
                          {w.done_date} · {w.done_result}
                        </p>
                      )}
                    </li>
                  ))}
                </ul>
              ) : (
                <ul>
                  {wk.map((w) => (
                    <li key={w.name} className="dx-row" style={{ flexDirection: "column", gap: 8 }}>
                      <div
                        style={{ display: "flex", flexWrap: "wrap", gap: 8, alignItems: "center" }}
                      >
                        <span style={{ fontWeight: 600 }}>{w.name}</span>
                        {w.done ? (
                          <Pill v="solid" icon="CheckCircle">
                            Already done
                          </Pill>
                        ) : (
                          <Pill v="outline">Suggested</Pill>
                        )}
                      </div>
                      <p>{w.why}</p>
                      {w.done && (
                        <p className="dx-lab dx-num">
                          {fmt(w.d)} · {w.result}
                        </p>
                      )}
                      {w.done && (
                        <SrcBtn
                          label={`${w.name} result`}
                          onClick={(ev) => openSrc([w.ref], null, null, ev)}
                        />
                      )}
                    </li>
                  ))}
                </ul>
              )}
              <p className="dx-lab" style={{ marginTop: 16 }}>
                This page cannot order a test, prescribe, schedule or bill.
              </p>
            </Section>
          </div>

          {signals.length > 0 && (
            <div className="dx-grid">
              <Section id="h-sig" title="Detected signals" span2>
                <ul style={{ listStyle: "none", padding: 0, margin: 0 }}>
                  {signals.map((s) => {
                    const details = [];
                    if (s.value != null)
                      details.push(
                        `Value ${s.value}${s.units ? " " + s.units : ""}` +
                          (s.referenceRange ? ` (reference ${s.referenceRange})` : ""),
                      );
                    if (s.resultDate) details.push(`Result date ${s.resultDate}`);
                    if (s.visitCount != null)
                      details.push(
                        `${s.visitCount} visits, ${s.providerTypeCount} provider types, ${s.periodStart} to ${s.periodEnd}`,
                      );
                    if (s.question) details.push(`${s.question}: ${s.answer}`);
                    return (
                      <li key={s.key} data-signal={s.key} style={{ marginBottom: 12 }}>
                        <strong>{s.name}</strong> <span>{s.tag}</span>
                        {s.date && <span> · {s.date}</span>}
                        {details.map((d) => (
                          <div key={d} className="dx-lab">
                            {d}
                          </div>
                        ))}
                        {s.items.map((it) => (
                          <div key={it.sourceType + it.sourceRefId} className="dx-lab">
                            {it.date ? it.date + " · " : ""}
                            <a
                              href={`/api/sources/${it.sourceType}/${it.sourceRefId}`}
                              onClick={openApi(it.sourceType, it.sourceRefId)}
                            >
                              {it.description}
                            </a>
                          </div>
                        ))}
                        {s.sourceLinks.map((l) => (
                          <a
                            key={l.sourceType + l.sourceRefId}
                            href={`/api/sources/${l.sourceType}/${l.sourceRefId}`}
                            onClick={openApi(l.sourceType, l.sourceRefId)}
                            style={{ marginRight: 8 }}
                          >
                            {l.tag}
                          </a>
                        ))}
                      </li>
                    );
                  })}
                </ul>
              </Section>
            </div>
          )}

          {criteria && (
            <div className="dx-grid">
              <Section id="h-crit" title="Referral criteria" span2>
                <ul style={{ listStyle: "none", padding: 0, margin: 0 }}>
                  {[criteria.asasEntry || criteria.asas_entry]
                    .concat(criteria.asasFlags || criteria.asas_flags || [])
                    .filter(Boolean)
                    .map((c) => (
                      <li key={c.key} data-criterion={c.key} style={{ marginBottom: 12 }}>
                        <strong>{c.name}</strong>{" "}
                        <span>
                          {c.status === "met"
                            ? "Met"
                            : c.status === "not_met"
                              ? "Not met"
                              : "unknown — data not available"}
                        </span>
                        {(c.dates || []).length > 0 && (
                          <div className="dx-lab">Dates: {c.dates.join(", ")}</div>
                        )}
                        {(c.items || []).map((it) => (
                          <div key={it.sourceType + it.sourceRefId} className="dx-lab">
                            {it.date ? it.date + " · " : ""}
                            {it.sourceType && it.sourceRefId ? (
                              <a
                                href={srcHref(it.sourceType, it.sourceRefId)}
                                onClick={openApi(it.sourceType, it.sourceRefId)}
                              >
                                {it.description}
                              </a>
                            ) : (
                              it.description
                            )}
                          </div>
                        ))}
                        {c.reason && c.status !== "met" && <div className="dx-lab">{c.reason}</div>}
                        {c.status === "unknown" && c.resolution && (
                          <div className="dx-lab">To resolve: {c.resolution}</div>
                        )}
                      </li>
                    ))}
                </ul>
                {criteria.spartan && (
                  <div data-spartan="true">
                    <p>
                      <strong>SPARTAN points</strong>
                    </p>
                    <ul style={{ listStyle: "none", padding: 0, margin: 0 }}>
                      {criteria.spartan.items.map((i) => (
                        <li key={i.key} className="dx-lab">
                          {i.name}:{" "}
                          {i.status === "unknown"
                            ? "unknown — data not available"
                            : `${i.points} points`}
                          {i.reason && i.status !== "met" && <div>{i.reason}</div>}
                          {i.status === "unknown" && i.resolution && (
                            <div>To resolve: {i.resolution}</div>
                          )}
                          {(i.items || []).map((it) => (
                            <div key={it.sourceType + it.sourceRefId}>
                              {it.date ? it.date + " · " : ""}
                              {it.sourceType && it.sourceRefId ? (
                                <a
                                  href={srcHref(it.sourceType, it.sourceRefId)}
                                  onClick={openApi(it.sourceType, it.sourceRefId)}
                                >
                                  {it.description}
                                </a>
                              ) : (
                                it.description
                              )}
                            </div>
                          ))}
                        </li>
                      ))}
                    </ul>
                    <p>Total: {criteria.spartan.total} points</p>
                    <p>Configured referral threshold: {criteria.spartan.threshold} points.</p>
                    <p>{criteria.spartan.statement}</p>
                  </div>
                )}
              </Section>
            </div>
          )}

          {(adjust.counter.length > 0 || adjust.alikes.length > 0) && (
            <div className="dx-grid">
              <Section id="h-counter" title="Counter-evidence and alternatives" span2>
                {adjust.before && <p>Tier before counter-evidence: {adjust.before}</p>}
                <ul style={{ listStyle: "none", padding: 0, margin: 0 }}>
                  {adjust.counter.map((c) => (
                    <li key={c.id} data-counter-rule={c.id} style={{ marginBottom: 12 }}>
                      <strong>{c.name}</strong> fired
                      <div className="dx-lab">
                        Tier adjustment: {c.tierAdjustment || c.tier_adjustment}
                      </div>
                      {(c.evidence || []).map((e, i) => (
                        <div key={i} className="dx-lab">
                          Evidence: {e.date ? e.date + " · " : ""}
                          {e.description || e.code || e.source}
                        </div>
                      ))}
                    </li>
                  ))}
                  {adjust.alikes.map((a) => (
                    <li key={a.id} data-look-alike={a.id} style={{ marginBottom: 12 }}>
                      <strong>{a.name}</strong>: {a.alternative}
                      {(a.tierAdjustment || a.tier_adjustment) && (
                        <div className="dx-lab">
                          Tier adjustment: {a.tierAdjustment || a.tier_adjustment}
                        </div>
                      )}
                      {(a.evidence || []).map((e, i) => (
                        <div key={i} className="dx-lab">
                          Evidence: {e.date ? e.date + " · " : ""}
                          {e.description || e.code || e.source}
                        </div>
                      ))}
                    </li>
                  ))}
                </ul>
                {adjust.alts.map((s) => (
                  <p key={s}>{s}</p>
                ))}
              </Section>
            </div>
          )}

          {/* Row D: timeline + imaging */}
          <div className="dx-grid">
            <Section id="h-tl" title="Merged timeline" span2>
              <div
                style={{
                  border: `1px solid ${HAIR}`,
                  borderRadius: 40,
                  padding: 20,
                  marginBottom: 16,
                  background: brand.accentColor,
                }}
              >
                <p className="dx-num">
                  <strong>Reachable history:</strong> from {reachFrom ? fmt(reachFrom) : "n/a"},{" "}
                  {reachSpan}
                  {apiTl ? "." : ` as of ${fmt(asOf)}.`}
                </p>
                <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginTop: 8 }}>
                  <Pill v={hasSrc(R) ? "outline" : "dashed"} icon={hasSrc(R) ? "Check" : "X"}>
                    Records {hasSrc(R) ? "present" : "absent"}
                  </Pill>
                  <Pill v={hasSrc(C) ? "outline" : "dashed"} icon={hasSrc(C) ? "Check" : "X"}>
                    Claims {hasSrc(C) ? "present" : "absent"}
                  </Pill>
                  <Pill v={hasSrc(Y) ? "outline" : "dashed"} icon={hasSrc(Y) ? "Check" : "X"}>
                    Intake {hasSrc(Y) ? "present" : "absent"}
                  </Pill>
                </div>
              </div>

              <fieldset style={{ border: 0, padding: 0, margin: 0 }}>
                <legend className="dx-lab" style={{ marginBottom: 8, padding: 0 }}>
                  Filter by category
                </legend>
                <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
                  {CATS.map((c) => (
                    <button
                      key={c}
                      type="button"
                      className="dx-btn2"
                      aria-pressed={cats.includes(c)}
                      onClick={() => toggleCat(c)}
                    >
                      {c}
                    </button>
                  ))}
                  <button
                    type="button"
                    className="dx-btn2"
                    onClick={() => setCats(CATS)}
                    disabled={cats.length === CATS.length}
                  >
                    Show all
                  </button>
                </div>
              </fieldset>
              <div
                style={{
                  display: "flex",
                  flexWrap: "wrap",
                  gap: 16,
                  alignItems: "flex-end",
                  justifyContent: "space-between",
                  margin: "16px 0",
                }}
              >
                <p className="dx-lab dx-num" role="status">
                  Showing {totalCount - hiddenCat} of {totalCount} items · {hiddenCat} hidden by the
                  category filter
                  {later > 0
                    ? ` · ${later} later item${later > 1 ? "s" : ""} fall after the as-of date`
                    : ""}
                </p>
                <div style={{ width: 200 }}>
                  <label
                    htmlFor="sel-order"
                    className="dx-lab"
                    style={{ display: "block", marginBottom: 8 }}
                  >
                    Order
                  </label>
                  <select
                    id="sel-order"
                    className="dx-in"
                    style={{ background: brand.accentColor }}
                    value={order}
                    onChange={(e) => setOrder(e.target.value)}
                  >
                    <option value="asc">Oldest first</option>
                    <option value="desc">Newest first</option>
                  </select>
                </div>
              </div>

              {rows.length === 0 ? (
                <Note title="No timeline items match">
                  Every category is switched off, or nothing is dated on or before {fmt(asOf)}. Use
                  Show all to bring the items back.
                </Note>
              ) : (
                <ol>
                  {rows.map((r) => {
                    if (r.kind === "band")
                      return (
                        <li
                          key={r.key}
                          className="dx-hatch dx-in-anim"
                          style={{
                            border: `1px dashed ${STRONG}`,
                            borderRadius: 40,
                            padding: 20,
                            margin: "8px 0",
                          }}
                        >
                          <p style={{ fontWeight: 600 }}>
                            <Ic n="Clock" /> History not reachable before{" "}
                            {fmt(r.end || p.unreach.end)}
                          </p>
                          <p className="dx-lab">
                            {r.end ? "" : p.unreach.note} This is missing history, not an absence of
                            symptoms.
                          </p>
                        </li>
                      );
                    if (r.kind === "gap")
                      return (
                        <li
                          key={r.key}
                          className="dx-in-anim"
                          style={{
                            border: `1px dashed ${STRONG}`,
                            borderRadius: 40,
                            padding: "12px 20px",
                            margin: "8px 0",
                          }}
                        >
                          <p className="dx-num" style={{ fontSize: 13 }}>
                            <strong>No reachable items for {durS(r.n)}</strong> · {fmt(r.a)} to{" "}
                            {fmt(r.b)}. Not evidence of no symptoms.
                          </p>
                        </li>
                      );
                    const x = r.x;
                    return (
                      <li key={r.key} className="dx-row dx-in-anim">
                        <div style={{ flex: "0 0 96px" }} className="dx-num">
                          <div style={{ fontWeight: 600, fontSize: 13 }}>{fmt(x.d)}</div>
                          <div className="dx-lab">{x.cat}</div>
                        </div>
                        <div style={{ flex: "1 1 220px", minWidth: 0 }}>
                          <div>{x.t}</div>
                          <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginTop: 8 }}>
                            {x.tags.map((t) => {
                              const lk = (x.links || []).find((l) => l.tag === t);
                              return lk ? (
                                <a key={t} href={lk.href} aria-label={`${t} source detail`}>
                                  <TagPill t={t} />
                                </a>
                              ) : (
                                <TagPill key={t} t={t} />
                              );
                            })}
                            {x.nir && (
                              <Pill v="dashed" icon="AlertCircle">
                                Not in records or claims
                              </Pill>
                            )}
                            {x.rep && !findings.some((f) => f.id === x.id) && (
                              <Pill v="outline">No extracted findings</Pill>
                            )}
                          </div>
                        </div>
                        <SrcBtn label={x.t} onClick={(ev) => openSrc([x.id], null, null, ev)} />
                      </li>
                    );
                  })}
                </ol>
              )}
            </Section>

            <Section
              id="h-img"
              title="Imaging findings"
              sub="Phrase matching on report text, not a trained model. The same report always gives the same findings."
            >
              {reports.length === 0 ? (
                <Note title="No imaging reports reachable">
                  Nothing in the reachable history is a radiology report as of {fmt(asOf)}.
                </Note>
              ) : (
                <ul>
                  {reports.map((rep) => {
                    const fs = findings.filter((f) => f.id === rep.id);
                    return (
                      <li
                        key={rep.id}
                        style={{ padding: "16px 0", borderTop: `1px solid ${HAIR}` }}
                      >
                        <p style={{ fontWeight: 600 }}>{rep.t}</p>
                        <p className="dx-lab dx-num">
                          {fmt(rep.d)} · {rep.raw.Modality}
                        </p>
                        {fs.length === 0 ? (
                          <p style={{ margin: "8px 0" }}>
                            No configured phrase matched. No findings were extracted.
                          </p>
                        ) : (
                          fs.map((f, i) => (
                            <div key={i} style={{ margin: "12px 0" }}>
                              <Pill v="solid">{f.phrase}</Pill>
                              <blockquote
                                style={{
                                  margin: "8px 0 0",
                                  paddingLeft: 16,
                                  borderLeft: `1px solid ${STRONG}`,
                                }}
                              >
                                “{f.sentence}”
                              </blockquote>
                              <div style={{ marginTop: 8 }}>
                                <button
                                  type="button"
                                  className="dx-btn2"
                                  onClick={(ev) => openSrc([rep.id], null, f.sentence, ev)}
                                  aria-label={`Open the full report with the sentence for ${f.phrase} highlighted`}
                                >
                                  Open report <Ic n="ChevronRight" />
                                </button>
                              </div>
                            </div>
                          ))
                        )}
                        {fs.length === 0 && (
                          <button
                            type="button"
                            className="dx-btn2"
                            onClick={(ev) => openSrc([rep.id], null, null, ev)}
                            aria-label={`Open report: ${rep.t}`}
                          >
                            Open report <Ic n="ChevronRight" />
                          </button>
                        )}
                      </li>
                    );
                  })}
                </ul>
              )}
            </Section>
          </div>

          {/* Row E: decision, outcome, packet */}
          <div className="dx-grid">
            <Section
              id="h-dec"
              title="Your decision"
              sub={`Recorded as ${CLIN.name} with the tier shown (${tier}) and pack v${PACK.version}.`}
            >
              <form onSubmit={saveDecision} noValidate>
                <fieldset style={{ border: 0, padding: 0, margin: 0 }}>
                  <legend className="dx-lab" style={{ padding: 0, marginBottom: 8 }}>
                    Decision
                  </legend>
                  <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
                    {["Agree", "Disagree", "Need more info"].map((o) => (
                      <label key={o} className="dx-radio" data-on={dChoice === o}>
                        <input
                          type="radio"
                          name="decision"
                          value={o}
                          checked={dChoice === o}
                          onChange={() => {
                            setDChoice(o);
                            setDErr("");
                          }}
                        />
                        {o}
                      </label>
                    ))}
                  </div>
                </fieldset>
                <label
                  htmlFor="in-reason"
                  className="dx-lab"
                  style={{ display: "block", margin: "16px 0 8px" }}
                >
                  Reason{" "}
                  {dChoice && dChoice !== "Agree" ? "(required)" : "(optional when you agree)"}
                </label>
                <textarea
                  id="in-reason"
                  className="dx-in"
                  style={{ background: brand.accentColor }}
                  rows={4}
                  value={dReason}
                  onChange={(e) => setDReason(e.target.value)}
                  aria-required={!!dChoice && dChoice !== "Agree"}
                  aria-invalid={!!dErr}
                  aria-describedby={dErr ? "err-dec" : undefined}
                />
                {dErr && (
                  <p id="err-dec" role="alert" style={{ marginTop: 8, fontSize: 13 }}>
                    <Ic n="AlertCircle" /> {dErr}
                  </p>
                )}
                <div style={{ marginTop: 16 }}>
                  <button type="submit" className="dx-btn">
                    Save decision
                  </button>
                </div>
                {dOk && (
                  <p role="status" className="dx-in-anim" style={{ marginTop: 12, fontSize: 13 }}>
                    <Ic n="CheckCircle" /> {dOk}
                  </p>
                )}
              </form>
              <h3 style={{ fontSize: 15, fontWeight: 600, margin: "24px 0 8px" }}>
                Decision history
              </h3>
              {decs.length === 0 ? (
                <p className="dx-lab">No decision recorded for this case yet.</p>
              ) : (
                <ul>
                  {decs.map((d) => (
                    <li
                      key={d.id}
                      className="dx-row dx-in-anim"
                      style={{ flexDirection: "column", gap: 8 }}
                    >
                      <div
                        style={{ display: "flex", flexWrap: "wrap", gap: 8, alignItems: "center" }}
                      >
                        <Pill v={d.decision === "Agree" ? "solid" : "outline"}>{d.decision}</Pill>
                        <span className="dx-lab dx-num">{d.at}</span>
                      </div>
                      {d.reason && <p>{d.reason}</p>}
                      <p className="dx-lab dx-num">
                        {d.author} · tier shown {d.tier} · pack v{d.pack}
                      </p>
                    </li>
                  ))}
                </ul>
              )}
            </Section>

            <Section
              id="h-out"
              title="Workup outcome"
              sub="Record results from tests ordered outside DiagnosAI."
            >
              {tier === "Insufficient history" || tier === "Low" ? (
                <Note title="Outcome capture applies to flagged cases">
                  {tier === "Low" && outs.length > 0
                    ? "The tier is already Low after the last recorded outcome."
                    : `This case is at ${tier}. Outcomes can be recorded once it reaches Moderate or High.`}
                </Note>
              ) : (
                <form onSubmit={saveOutcome} noValidate>
                  {Object.keys(oRes).map((k) => (
                    <div key={k} style={{ marginBottom: 12 }}>
                      <label
                        htmlFor={`o-${k}`}
                        className="dx-lab"
                        style={{ display: "block", marginBottom: 8 }}
                      >
                        {k}
                      </label>
                      <select
                        id={`o-${k}`}
                        className="dx-in"
                        style={{ background: brand.accentColor }}
                        value={oRes[k]}
                        onChange={(e) => {
                          setORes({ ...oRes, [k]: e.target.value });
                          setOErr("");
                        }}
                      >
                        {["Not done", "Negative", "Equivocal", "Positive"].map((o) => (
                          <option key={o}>{o}</option>
                        ))}
                      </select>
                    </div>
                  ))}
                  <label
                    htmlFor="in-onote"
                    className="dx-lab"
                    style={{ display: "block", margin: "16px 0 8px" }}
                  >
                    Note (optional)
                  </label>
                  <textarea
                    id="in-onote"
                    className="dx-in"
                    style={{ background: brand.accentColor }}
                    rows={3}
                    value={oNote}
                    onChange={(e) => setONote(e.target.value)}
                  />
                  {oErr && (
                    <p role="alert" style={{ marginTop: 8, fontSize: 13 }}>
                      <Ic n="AlertCircle" /> {oErr}
                    </p>
                  )}
                  <div style={{ marginTop: 16 }}>
                    <button type="submit" className="dx-btn">
                      Record outcome
                    </button>
                  </div>
                </form>
              )}
              {oOk && (
                <p role="status" className="dx-in-anim" style={{ marginTop: 12, fontSize: 13 }}>
                  <Ic n="CheckCircle" /> {oOk}
                </p>
              )}
              <h3 style={{ fontSize: 15, fontWeight: 600, margin: "24px 0 8px" }}>
                Outcome history
              </h3>
              {outs.length === 0 ? (
                <p className="dx-lab">No outcome recorded for this case.</p>
              ) : (
                <ul>
                  {outs.map((o) => (
                    <li
                      key={o.id}
                      className="dx-row dx-in-anim"
                      style={{ flexDirection: "column", gap: 8 }}
                    >
                      <div
                        style={{ display: "flex", flexWrap: "wrap", gap: 8, alignItems: "center" }}
                      >
                        <Pill v={o.verdict === "Workup negative" ? "solid" : "outline"}>
                          {o.verdict}
                        </Pill>
                        <span className="dx-lab dx-num">{o.at}</span>
                      </div>
                      <p className="dx-lab">
                        {Object.entries(o.tests)
                          .filter(([, v]) => v !== "Not done")
                          .map(([k, v]) => `${k}: ${v}`)
                          .join(" · ")}
                      </p>
                      <p className="dx-num">
                        Tier {o.prev} → {o.newTier}
                        {o.rule ? ` · rule ${o.rule}` : " · no pack rule applied"}
                      </p>
                      {o.reason && <p className="dx-lab">Reason: {o.reason}</p>}
                      {o.note && <p>{o.note}</p>}
                    </li>
                  ))}
                </ul>
              )}
            </Section>

            <Section
              id="h-pkt"
              title="Referral packet"
              sub="A self-contained PDF so the specialist starts from the evidence."
            >
              <button
                type="button"
                className="dx-btn"
                onClick={exportPacket}
                disabled={packet === "building"}
                aria-busy={packet === "building"}
              >
                <Ic n="Download" />
                {packet === "building"
                  ? "Building the packet…"
                  : packet === "ready"
                    ? "Export again"
                    : "Export referral packet"}
              </button>
              {pktErr && (
                <p role="alert" style={{ marginTop: 8, fontSize: 13 }}>
                  <Ic n="AlertCircle" /> {pktErr}
                </p>
              )}
              {packet === "ready" && (
                <div className="dx-in-anim" role="status" style={{ marginTop: 16 }}>
                  <p>
                    <Ic n="CheckCircle" /> <strong>Packet ready</strong>
                  </p>
                  {pktOk && <p className="dx-lab dx-num">{pktOk}</p>}
                  <p className="dx-lab dx-num" style={{ wordBreak: "break-all" }}>
                    referral-packet-{p.id}-{TODAY}.pdf
                  </p>
                  <p className="dx-lab dx-num">
                    Generated {fmt(TODAY)} · {PACK.name} v{PACK.version} · tier {tier} as of{" "}
                    {fmt(asOf)}
                  </p>
                  <ul style={{ marginTop: 12 }}>
                    {[
                      "Tier and as-of date",
                      "Evidence for and against, each with date and source tag",
                      "Conflicting labels",
                      "ASAS and SPARTAN criteria, met and missing",
                      "Named alternatives",
                      "Suggested workup with reasoning",
                      "Relevant timeline, labs and imaging findings",
                      decs.length
                        ? `Recorded decision (${decs[0].decision})`
                        : "Recorded decision (none yet)",
                    ].map((s) => (
                      <li
                        key={s}
                        style={{
                          display: "flex",
                          gap: 8,
                          padding: "8px 0",
                          borderTop: `1px solid ${HAIR}`,
                          fontSize: 13,
                        }}
                      >
                        <Ic n="Check" />
                        {s}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
              <div style={{ marginTop: 16 }}>
                <Pill v="dashed" icon="FileText">
                  Printed with a synthetic proof-of-concept marker
                </Pill>
              </div>
            </Section>
          </div>

          <footer
            className="dx-lab dx-num"
            style={{
              borderTop: `1px solid ${HAIR}`,
              paddingTop: 16,
              display: "flex",
              flexWrap: "wrap",
              gap: 24,
              justifyContent: "space-between",
            }}
          >
            <span>
              Ingest to rendered summary: {(p.ing / 1000).toFixed(1)} s (target under 60 s),
              recorded in the load log.
            </span>
            <span>
              Synthetic demonstration data · dataset v0.1 test split · {PACK.name} v{PACK.version}
            </span>
          </footer>
        </main>
      )}

      {apiSrc && (
        <div
          className="dx-panel"
          style={{ position: "fixed", inset: 0, zIndex: 60 }}
          onKeyDown={(e) => {
            if (e.key === "Escape") closeApi();
          }}
        >
          <div
            onClick={closeApi}
            style={{ position: "absolute", inset: 0, background: "var(--brand-bg)", opacity: 0.7 }}
            aria-hidden="true"
          />
          <div
            role="dialog"
            aria-modal="true"
            aria-label="Source detail"
            style={{
              position: "absolute",
              top: 0,
              right: 0,
              bottom: 0,
              width: "min(560px,100%)",
              overflowY: "auto",
              background: brand.primaryColor,
              borderLeft: `1px solid ${STRONG}`,
              padding: 40,
              color: "var(--brand-fg)",
            }}
          >
            <button type="button" className="dx-btn2" onClick={closeApi} autoFocus>
              Close
            </button>
            {apiSrc.state === "loading" && <p role="status">Loading source…</p>}
            {apiSrc.state === "error" && <p role="alert">This source could not be opened.</p>}
            {apiSrc.state === "ready" && apiSrc.data && (
              <div style={{ marginTop: 16 }}>
                <h2 className="dx-h2">{apiSrc.data.source_tag}</h2>
                {apiSrc.data.date && <p className="dx-num">{apiSrc.data.date}</p>}
                {apiSrc.data.question && <p>{apiSrc.data.question}</p>}
                {apiSrc.data.answer && <p>{apiSrc.data.answer}</p>}
                <h3 style={{ fontSize: 15, fontWeight: 600, margin: "16px 0 8px" }}>Raw values</h3>
                <dl className="dx-num" style={{ fontSize: 13 }}>
                  {Object.entries(apiSrc.data.raw_values || {}).map(([k, v]) => (
                    <React.Fragment key={k}>
                      <dt style={{ color: MUTED }}>{k}</dt>
                      <dd style={{ margin: 0, wordBreak: "break-word" }}>
                        {typeof v === "string" ? v : JSON.stringify(v)}
                      </dd>
                    </React.Fragment>
                  ))}
                </dl>
                {typeof apiSrc.data.text === "string" && (
                  <div style={{ marginTop: 24 }}>
                    <h3 style={{ fontSize: 15, fontWeight: 600, marginBottom: 8 }}>Report text</h3>
                    <p style={{ lineHeight: 1.7 }}>
                      {(() => {
                        const text = apiSrc.data.text;
                        const parts = [];
                        let at = 0;
                        [...(apiSrc.data.quote_offsets || [])]
                          .sort((a, b) => a.start - b.start)
                          .forEach((o, i) => {
                            if (o.start < at) return;
                            if (o.start > at) parts.push(text.slice(at, o.start));
                            parts.push(
                              <mark key={i} className="dx-mark">
                                {text.slice(o.start, o.end)}
                              </mark>,
                            );
                            at = o.end;
                          });
                        parts.push(text.slice(at));
                        return parts;
                      })()}
                    </p>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      )}

      {panel && pItem && (
        <div
          className="dx-panel"
          style={{ position: "fixed", inset: 0, zIndex: 50 }}
          onKeyDown={onPanelKey}
        >
          <div
            className="dx-fade"
            onClick={closePanel}
            style={{ position: "absolute", inset: 0, background: "var(--brand-bg)", opacity: 0.7 }}
            aria-hidden="true"
          />
          <div
            ref={panelRef}
            role="dialog"
            aria-modal="true"
            aria-labelledby="h-src"
            className="dx-slide"
            style={{
              position: "absolute",
              top: 0,
              right: 0,
              bottom: 0,
              width: "min(560px,100%)",
              overflowY: "auto",
              background: brand.primaryColor,
              borderLeft: `1px solid ${STRONG}`,
              borderRadius: "40px 0 0 40px",
              padding: 40,
              color: "var(--brand-fg)",
            }}
          >
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                gap: 16,
                alignItems: "flex-start",
              }}
            >
              <p className="dx-lab">Source record · {p.id}</p>
              <button type="button" ref={closeRef} className="dx-btn2" onClick={closePanel}>
                <Ic n="X" /> Close
              </button>
            </div>
            <h2 id="h-src" className="dx-h2" style={{ marginTop: 16 }}>
              {pItem.t}
            </h2>
            <p className="dx-num" style={{ fontWeight: 600 }}>
              {fmt(pItem.d)}
            </p>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 8, margin: "12px 0 24px" }}>
              {pItem.tags.map((t) => (
                <TagPill key={t} t={t} />
              ))}
              {pItem.nir && (
                <Pill v="dashed" icon="AlertCircle">
                  Not in records or claims
                </Pill>
              )}
            </div>
            <h3 style={{ fontSize: 15, fontWeight: 600, marginBottom: 8 }}>
              {pItem.tags.includes(Y) ? "Intake question and answer" : "Raw values"}
            </h3>
            <dl
              style={{
                display: "grid",
                gridTemplateColumns: "minmax(120px,auto) 1fr",
                gap: 12,
                fontSize: 13,
              }}
              className="dx-num"
            >
              {Object.entries(pItem.raw).map(([k, v]) => (
                <React.Fragment key={k}>
                  <dt style={{ color: MUTED }}>{k}</dt>
                  <dd style={{ margin: 0, wordBreak: "break-word" }}>{v}</dd>
                </React.Fragment>
              ))}
              <dt style={{ color: MUTED }}>Category</dt>
              <dd style={{ margin: 0 }}>{pItem.cat}</dd>
            </dl>
            {pItem.rep && (
              <div style={{ marginTop: 24 }}>
                <h3 style={{ fontSize: 15, fontWeight: 600, marginBottom: 8 }}>Report text</h3>
                <p style={{ lineHeight: 1.7 }}>
                  {panel.srcText &&
                  panel.offs &&
                  panel.offs.some((o) => panel.srcText.slice(o.start, o.end).trim() === panel.sent)
                    ? (() => {
                        const parts = [];
                        let at = 0;
                        panel.offs
                          .filter((o) => panel.srcText.slice(o.start, o.end).trim() === panel.sent)
                          .sort((a, b) => a.start - b.start)
                          .forEach((o, i) => {
                            if (o.start < at) return;
                            if (o.start > at) parts.push(panel.srcText.slice(at, o.start));
                            parts.push(
                              <mark key={i} className="dx-mark">
                                {panel.srcText.slice(o.start, o.end)}
                              </mark>,
                            );
                            at = o.end;
                          });
                        parts.push(panel.srcText.slice(at));
                        return parts;
                      })()
                    : splitSentences(pItem.rep).map((s, i) => {
                        const on =
                          (panel.sent && s === panel.sent) ||
                          (panel.hl && s.toLowerCase().includes(panel.hl.toLowerCase()));
                        return (
                          <React.Fragment key={i}>
                            {on ? <mark className="dx-mark">{s}</mark> : s}{" "}
                          </React.Fragment>
                        );
                      })}
                </p>
                {(panel.sent || panel.hl) && (
                  <p className="dx-lab" style={{ marginTop: 8 }}>
                    The sentence containing the matched phrase is highlighted.
                  </p>
                )}
              </div>
            )}
            {panel.ids.length > 1 && (
              <div style={{ marginTop: 24 }}>
                <h3 style={{ fontSize: 15, fontWeight: 600, marginBottom: 8 }}>
                  Items counted for this flag ({panel.ids.length})
                </h3>
                <ul>
                  {panel.ids.map((id, i) => {
                    const it = byId(p, id);
                    return (
                      <li key={id + i} style={{ borderTop: `1px solid ${HAIR}`, padding: "8px 0" }}>
                        <button
                          type="button"
                          className="dx-link"
                          style={{
                            textAlign: "left",
                            color: i === panel.i ? "var(--brand-fg)" : MUTED,
                            fontWeight: i === panel.i ? 600 : 400,
                          }}
                          aria-current={i === panel.i ? "true" : undefined}
                          onClick={() => setPanel({ ...panel, i })}
                        >
                          <span className="dx-num">{fmt(it.d)}</span> · {it.t}
                        </button>
                      </li>
                    );
                  })}
                </ul>
              </div>
            )}
            <p className="dx-lab" style={{ marginTop: 24 }}>
              Synthetic demonstration data. Closing this panel returns you to the same place on the
              summary.
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
