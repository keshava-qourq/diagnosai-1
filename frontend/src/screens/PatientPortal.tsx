// @ts-nocheck -- generated from the approved design under its JS runtime contract; not hand-written TypeScript.
/* eslint-disable @typescript-eslint/no-unused-vars */
import React from "react";
import { useParams } from "react-router-dom";

import { api } from "@/api/client";

import * as UI from "@/lib/ui";
import { Icons } from "@/lib/icons";
import { brand } from "@/lib/brand";
import { useNavigate } from "@/lib/navigate";

const { Select } = UI;

const { X, User, FileText, Package, Filter, ArrowLeft, ArrowRight } = Icons;

const TODAY = "2026-12-03";
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
function fmt(d) {
  const p = d.split("-");
  return +p[2] + " " + MONTHS[+p[1] - 1] + " " + p[0];
}
function spanLabel(from) {
  const p = from.split("-").map(Number);
  let months = (2026 - p[0]) * 12 + (12 - p[1]);
  if (3 < p[2]) months -= 1;
  const y = Math.floor(months / 12),
    m = months % 12;
  const parts = [];
  if (y) parts.push(y + (y === 1 ? " year" : " years"));
  if (m) parts.push(m + (m === 1 ? " month" : " months"));
  return parts.join(" ");
}
let _id = 0;
function it(date, tags, cat, provider, desc, notInRecords) {
  _id += 1;
  return {
    type: "item",
    id: "i" + _id,
    date: date,
    tags: tags,
    cat: cat,
    provider: provider,
    desc: desc,
    notInRecords: !!notInRecords,
  };
}
function gp(start, end, months) {
  return { type: "gap", id: "g" + start, date: start, start: start, end: end, months: months };
}
const R = "Record",
  C = "Insurance claim",
  Y = "You told us";

const PERSONAS = [
  {
    key: "synth-hero-01",
    name: "Marcus Webb",
    first: "Marcus",
    earliest: "2014-05-06",
    records: true,
    claims: true,
    intakeDate: "2026-10-14",
    answered: 7,
    entries: [
      it(
        "2014-05-06",
        [R],
        "Back pain",
        "Eastgate Family Practice",
        "You saw your GP for lower back pain that had lasted several weeks.",
      ),
      it(
        "2015-02-17",
        [C],
        "Back pain",
        "Riverside Physio",
        "Physiotherapy visit for lower back pain.",
      ),
      it(
        "2016-09-12",
        [R, C],
        "Eye",
        "Northfield Eye Centre",
        "Eye clinic visit for a red, painful right eye.",
      ),
      it(
        "2017-03-30",
        [C],
        "Medication",
        "Corner Pharmacy",
        "Pharmacy fill: naproxen 500 mg, 60 tablets.",
      ),
      it(
        "2018-01-22",
        [R],
        "Back pain",
        "St. Anne's Hospital",
        "Emergency department visit for severe back and buttock pain.",
      ),
      it(
        "2018-11-08",
        [C],
        "Medication",
        "Corner Pharmacy",
        "Pharmacy fill: naproxen 500 mg, 60 tablets.",
      ),
      it(
        "2019-06-14",
        [R],
        "Lab",
        "Eastgate Family Practice",
        "Blood tests: HLA-B27 marker found; CRP above the usual range.",
      ),
      it(
        "2020-04-09",
        [R],
        "Back pain",
        "Calder Orthopaedics",
        "Orthopaedic clinic visit for ongoing back pain.",
      ),
      gp("2020-04-09", "2022-08-30", 28),
      it("2022-08-30", [C], "Back pain", "Harbour Pain Clinic", "Pain clinic visit for back pain."),
    ],
    prep: {
      account:
        "Your back pain started in 2014, when you were in your twenties, and has taken you to a GP, a physiotherapist, an emergency department, an orthopaedic clinic and a pain clinic. You had a painful red eye in 2016. Naproxen was filled more than once, and a 2019 blood test found the HLA-B27 marker. Each team saw only its own slice of this.",
      patterns: [
        {
          t: "Back pain that began young and was seen by five different services",
          dates: ["2014-05-06", "2015-02-17", "2018-01-22", "2020-04-09", "2022-08-30"],
        },
        { t: "One painful red-eye episode", dates: ["2016-09-12"] },
        {
          t: "Anti-inflammatory tablets filled again and again",
          dates: ["2017-03-30", "2018-11-08"],
        },
        { t: "A blood test that found the HLA-B27 marker", dates: ["2019-06-14"] },
      ],
      questions: [
        "Could this be inflammatory back pain?",
        "Now that my HLA-B27 result is in, what else should be looked at?",
        "Could my eye episode and my back pain be connected?",
        "Would a specialist reviewing my whole history help?",
      ],
    },
  },
  {
    key: "synth-hero-02",
    name: "Priya Raman",
    first: "Priya",
    earliest: "2016-04-19",
    records: true,
    claims: true,
    intakeDate: "2026-09-21",
    answered: 7,
    entries: [
      it(
        "2016-04-19",
        [R],
        "Back pain",
        "Greenfield Medical",
        "GP visit for lower back and hip pain.",
      ),
      it(
        "2017-10-03",
        [R],
        "Other",
        "Greenfield Medical",
        "Visit about low mood and worry; anxiety added to your record.",
      ),
      it(
        "2018-07-24",
        [C],
        "Other",
        "Stride Podiatry",
        "Podiatry visit for heel pain in both feet.",
      ),
      it(
        "2019-02-11",
        [R],
        "Other",
        "Greenfield Medical",
        "Fibromyalgia added to your list of conditions.",
      ),
      it(
        "2019-11-05",
        [C],
        "Medication",
        "Elm Street Pharmacy",
        "Pharmacy fill: ibuprofen 600 mg, 40 tablets.",
      ),
      it(
        "2021-03-16",
        [R],
        "Lab",
        "Greenfield Medical",
        "Blood tests: HLA-B27 marker not found; CRP in the usual range.",
      ),
      it(
        "2022-09-27",
        [C],
        "Back pain",
        "Riverside Physio",
        "Physiotherapy visit for lower back pain.",
      ),
      it(
        "2023-06-13",
        [R],
        "Back pain",
        "Harbour Pain Clinic",
        "Pain clinic visit for back and hip pain.",
      ),
      gp("2023-06-13", "2025-08-21", 26),
      it(
        "2025-08-21",
        [C],
        "Medication",
        "Elm Street Pharmacy",
        "Pharmacy fill: ibuprofen 600 mg, 40 tablets.",
      ),
    ],
    prep: {
      account:
        "You have had lower back and hip pain since 2016, plus heel pain in both feet. Your record carries fibromyalgia and anxiety, and a 2021 blood test was in the usual range. Ibuprofen has been filled more than once, and you told us how well it worked for you.",
      patterns: [
        {
          t: "Lower back and hip pain over several years, across three kinds of care",
          dates: ["2016-04-19", "2022-09-27", "2023-06-13"],
        },
        { t: "Heel pain in both feet", dates: ["2018-07-24"] },
        {
          t: "Labels on your record that may not tell the whole story",
          dates: ["2017-10-03", "2019-02-11"],
        },
        { t: "Ibuprofen filled more than once", dates: ["2019-11-05", "2025-08-21"] },
      ],
      questions: [
        "Could this be inflammatory back pain?",
        "Does a normal blood test mean we can stop looking?",
        "Should my heel pain be looked at separately?",
        "How should my earlier labels be weighed against how my pain behaves?",
      ],
    },
  },
  {
    key: "synth-hero-03",
    name: "Hannah Boyle",
    first: "Hannah",
    earliest: "2020-10-08",
    records: true,
    claims: true,
    intakeDate: "2026-10-30",
    answered: 7,
    entries: [
      it("2020-10-08", [R], "Other", "Lakeside Health", "Routine check-up with your GP."),
      gp("2020-10-08", "2022-12-02", 26),
      it("2022-12-02", [R], "Other", "Lakeside Maternity", "Birth of your baby recorded."),
      it(
        "2023-05-15",
        [R],
        "Back pain",
        "Lakeside Health",
        "GP visit for low back and buttock pain that began after the birth.",
      ),
      it(
        "2023-08-28",
        [C],
        "Back pain",
        "Riverside Physio",
        "Physiotherapy visit for low back pain.",
      ),
      it(
        "2023-11-14",
        [R],
        "Imaging",
        "Lakeside Imaging",
        "X-ray of the pelvis. The report describes bone hardening on one side of the joint only, with no wearing away of the bone.",
      ),
      it(
        "2024-02-06",
        [R],
        "Lab",
        "Lakeside Health",
        "Blood tests: HLA-B27 marker found; CRP in the usual range.",
      ),
      it(
        "2024-09-19",
        [Y],
        "Back pain",
        "You told us",
        "You said your pain is worse after standing for long periods.",
        true,
      ),
      it(
        "2025-05-12",
        [C],
        "Back pain",
        "Pelvic Health Physio",
        "Pelvic-floor physiotherapy visit for back and buttock pain.",
      ),
    ],
    prep: {
      account:
        "Your low back and buttock pain began about five months after your baby was born. An X-ray in 2023 described a change on one side only, your CRP was in the usual range, and the HLA-B27 marker was found. You also told us pain is worse after standing for long periods.",
      patterns: [
        { t: "Pain that began after the birth of your baby", dates: ["2022-12-02", "2023-05-15"] },
        { t: "An X-ray report describing a change on one side only", dates: ["2023-11-14"] },
        { t: "Blood tests with mixed results", dates: ["2024-02-06"] },
        { t: "Pain that is worse after standing", dates: ["2024-09-19"] },
      ],
      questions: [
        "Could this be inflammatory back pain?",
        "What does my HLA-B27 result mean for me?",
        "Could changes after pregnancy explain what the X-ray shows?",
        "Would a specialist look at my X-ray with me?",
      ],
    },
  },
  {
    key: "synth-hero-04",
    name: "Maya Ortiz",
    first: "Maya",
    earliest: "2019-03-12",
    records: true,
    claims: true,
    intakeDate: null,
    answered: 5,
    entries: [
      it(
        "2019-03-12",
        [R],
        "Back pain",
        "Westbrook Primary Care",
        "You saw your GP for lower back pain.",
      ),
      it(
        "2019-09-04",
        [R],
        "Eye",
        "Northfield Eye Centre",
        "Eye clinic visit for a red, painful left eye.",
      ),
      it(
        "2020-02-18",
        [Y],
        "Back pain",
        "Chiropractor (paid in cash)",
        "You told us you saw a chiropractor for back stiffness and paid yourself.",
        true,
      ),
      it(
        "2021-06-30",
        [C],
        "Medication",
        "Elm Street Pharmacy",
        "Pharmacy fill: naproxen 500 mg, 30 tablets.",
      ),
      it(
        "2022-01-14",
        [R, C],
        "Back pain",
        "Riverside Physio",
        "Physiotherapy visit for lower back and buttock pain.",
      ),
      it(
        "2023-05-22",
        [R],
        "Eye",
        "Northfield Eye Centre",
        "Eye clinic visit for a second episode of eye inflammation.",
      ),
      gp("2023-05-22", "2024-08-09", 14),
      it(
        "2024-08-09",
        [C],
        "Medication",
        "Elm Street Pharmacy",
        "Pharmacy fill: naproxen 500 mg, 30 tablets.",
      ),
      it(
        "2025-03-17",
        [R],
        "Imaging",
        "Westbrook Imaging",
        "Lower spine X-ray; the report lists no fracture.",
      ),
    ],
    prep: {
      account:
        "You have had lower back and buttock pain on and off since 2019, and you have looked for help from a GP, a physiotherapist, an eye clinic and a chiropractor. Two bouts of painful red eye sit in a different part of your record. Anti-inflammatory tablets have been filled more than once. Your chiropractor visits were paid in cash, so they appear in no record or claim.",
      patterns: [
        {
          t: "Back pain that keeps coming back across different kinds of care",
          dates: ["2019-03-12", "2020-02-18", "2022-01-14", "2025-03-17"],
        },
        { t: "Two painful red-eye episodes", dates: ["2019-09-04", "2023-05-22"] },
        { t: "Care only you can show: chiropractor visits paid in cash", dates: ["2020-02-18"] },
        {
          t: "Anti-inflammatory tablets filled more than once",
          dates: ["2021-06-30", "2024-08-09"],
        },
      ],
      questions: [
        "Could this be inflammatory back pain?",
        "Should I be tested for HLA-B27?",
        "Could my eye episodes and my back pain be connected?",
        "Can my chiropractor visits be added to my record?",
      ],
    },
  },
  {
    key: "synth-hero-05",
    name: "Luis Herrera",
    first: "Luis",
    earliest: "2026-02-03",
    records: true,
    claims: true,
    intakeDate: null,
    answered: 0,
    unreachableBefore: {
      until: "2026-02-03",
      why: "You changed jobs and insurer, so earlier clinics and claims are held somewhere we cannot reach yet.",
    },
    entries: [
      it(
        "2026-02-03",
        [C],
        "Back pain",
        "Metro Urgent Care",
        "Urgent care visit for lower back pain.",
      ),
      it(
        "2026-03-05",
        [R],
        "Back pain",
        "Cedar Hill Family Medicine",
        "GP visit for lower back pain that had lasted several weeks.",
      ),
      it(
        "2026-05-19",
        [C],
        "Medication",
        "Elm Street Pharmacy",
        "Pharmacy fill: ibuprofen 400 mg, 50 tablets.",
      ),
      it(
        "2026-07-02",
        [C],
        "Back pain",
        "Riverside Physio",
        "Physiotherapy visit for lower back pain.",
      ),
    ],
    prep: {
      account:
        "We can reach about ten months of your history, since you changed jobs and insurer. In that time you have had urgent care, GP and physiotherapy visits for lower back pain, and ibuprofen was filled once. Your answers will add what the records never captured.",
      patterns: [
        {
          t: "Lower back pain seen by three kinds of care in ten months",
          dates: ["2026-02-03", "2026-03-05", "2026-07-02"],
        },
        { t: "Ibuprofen filled", dates: ["2026-05-19"] },
      ],
      questions: [
        "Could this be inflammatory back pain?",
        "How can my older records from before the insurer change be found?",
        "Which blood tests have never been done for me?",
      ],
    },
  },
  {
    key: "synth-hero-06",
    name: "Dana Whitfield",
    first: "Dana",
    earliest: "2021-01-26",
    records: true,
    claims: true,
    intakeDate: "2026-10-05",
    answered: 7,
    update: {
      recordedOn: "2026-11-19",
      tests: [
        { name: "CRP blood test", result: "In the usual range" },
        { name: "ESR blood test", result: "In the usual range" },
        { name: "HLA-B27 blood test", result: "Marker not found" },
        { name: "MRI of the lower spine joints", result: "No changes of concern" },
      ],
    },
    entries: [
      it("2021-01-26", [R], "Other", "Parkside Medical", "GP visit for tiredness and poor sleep."),
      it(
        "2021-09-14",
        [R],
        "Back pain",
        "Parkside Medical",
        "GP visit for pain in the neck, shoulders and back.",
      ),
      it(
        "2022-04-05",
        [C],
        "Medication",
        "Elm Street Pharmacy",
        "Pharmacy fill: ibuprofen 400 mg, 50 tablets.",
      ),
      it(
        "2022-11-22",
        [R],
        "Lab",
        "Parkside Medical",
        "Blood tests: CRP and ESR in the usual range; HLA-B27 marker not found.",
      ),
      it(
        "2023-07-18",
        [C],
        "Back pain",
        "Riverside Physio",
        "Physiotherapy visit for back and shoulder pain.",
      ),
      it(
        "2024-05-29",
        [Y],
        "Medication",
        "You told us",
        "You said anti-inflammatory tablets helped very little.",
        true,
      ),
      it(
        "2025-10-02",
        [R],
        "Back pain",
        "Harbour Pain Clinic",
        "Pain clinic visit for pain in many parts of the body.",
      ),
      it(
        "2026-11-12",
        [R],
        "Imaging",
        "Parkside Imaging",
        "MRI of the lower spine joints. No changes of concern were described.",
      ),
    ],
    prep: {
      account:
        "You have had pain across your neck, shoulders and back since 2021, along with poor sleep. Blood tests in 2022 were in the usual range, and anti-inflammatory tablets helped very little. A recent MRI described no changes of concern.",
      patterns: [
        {
          t: "Pain in many parts of the body, seen by three kinds of care",
          dates: ["2021-09-14", "2023-07-18", "2025-10-02"],
        },
        { t: "Poor sleep alongside the pain", dates: ["2021-01-26"] },
        { t: "Anti-inflammatory tablets that helped little", dates: ["2022-04-05", "2024-05-29"] },
        { t: "Tests that came back in the usual range", dates: ["2022-11-22", "2026-11-12"] },
      ],
      questions: [
        "Could poor sleep be adding to my pain?",
        "What else could help me understand my pain?",
        "Could this be inflammatory back pain?",
        "What should I track between visits?",
      ],
    },
  },
];

const QUESTIONS = [
  {
    id: "stiffness",
    kind: "single",
    text: "How long does your back feel stiff after you wake up?",
    options: ["Under 15 minutes", "15 to 30 minutes", "30 to 60 minutes", "More than an hour"],
    why: "How long stiffness lasts after waking helps your clinician tell different kinds of back pain apart. Records almost never capture it.",
  },
  {
    id: "night",
    kind: "single",
    text: "Does back pain wake you in the second half of the night?",
    options: ["Yes, most nights", "Sometimes", "No"],
    why: "Pain that wakes people at night behaves differently from pain that eases once they lie down.",
  },
  {
    id: "exercise",
    kind: "single",
    text: "What happens to your back pain when you exercise, and when you rest?",
    options: [
      "Exercise makes it better",
      "Rest makes it better",
      "Neither changes it",
      "Exercise makes it worse",
    ],
    why: "Whether movement or rest helps is one of the clearest clues about the cause of back pain.",
  },
  {
    id: "buttock",
    kind: "single",
    text: "Does the pain ever switch from one buttock to the other?",
    options: ["Yes, often", "Sometimes", "No, it stays on one side"],
    why: "Pain that moves between sides is something clinicians specifically ask about, and it rarely appears in notes.",
  },
  {
    id: "nsaid",
    kind: "single",
    text: "How well do anti-inflammatory painkillers, such as ibuprofen or naproxen, work for you?",
    options: ["Quickly and well", "Partly", "Hardly at all", "I have never taken them"],
    why: "A pharmacy fill shows that you collected a tablet, not whether it helped. Your own answer fills that gap.",
  },
  {
    id: "family",
    kind: "multi",
    text: "Has anyone in your close family had spinal arthritis (axial spondyloarthritis), eye inflammation (uveitis), psoriasis or bowel inflammation (IBD)?",
    options: [
      "Spinal arthritis",
      "Eye inflammation (uveitis)",
      "Psoriasis",
      "Bowel inflammation (IBD)",
      "None of these",
    ],
    why: "Some of these conditions run in families. Select every one that applies, or none.",
  },
  {
    id: "body",
    kind: "multi",
    text: "Body map: where do you feel pain or stiffness? Select every area that applies.",
    options: [
      "Lower back",
      "Upper back",
      "Buttocks",
      "Hips",
      "Neck",
      "Chest wall",
      "Heels",
      "Knees or other joints",
    ],
    why: "Where you feel it, including places that seem unrelated, helps your clinician see the whole pattern.",
  },
];
const SAMPLE = {
  stiffness: "30 to 60 minutes",
  night: "Sometimes",
  exercise: "Exercise makes it better",
  buttock: "Sometimes",
  nsaid: "Quickly and well",
  family: ["None of these"],
  body: ["Lower back", "Buttocks"],
};

const TAG_ICON = { Record: "FileText", "Insurance claim": "Package", "You told us": "User" };
const TAG_HELP = {
  Record: "From a clinic or hospital record.",
  "Insurance claim": "From a bill your insurer paid.",
  "You told us": "From your own answers. Dashed means we found no matching record.",
};

function qrCells(seed) {
  const n = 25;
  let h = 0;
  for (let i = 0; i < seed.length; i++) h = (h * 31 + seed.charCodeAt(i)) >>> 0;
  const out = [];
  for (let r = 0; r < n; r++)
    for (let c = 0; c < n; c++) {
      let dark;
      const corner =
        r < 8 && c < 8
          ? [r, c]
          : r < 8 && c >= n - 8
            ? [r, c - (n - 8)]
            : r >= n - 8 && c < 8
              ? [r - (n - 8), c]
              : null;
      if (corner) {
        const a = corner[0],
          b = corner[1];
        if (a === 7 || b === 7) dark = false;
        else
          dark = a === 0 || a === 6 || b === 0 || b === 6 || (a >= 2 && a <= 4 && b >= 2 && b <= 4);
      } else {
        h = (h * 1664525 + 1013904223) >>> 0;
        dark = ((h >>> 16) & 1) === 1;
      }
      if (dark) out.push([r, c]);
    }
  return out;
}

// The patient side opened from an invite link: no sign-in, one patient, small-screen layout.
export function InvitePortal() {
  const { token } = useParams();
  const [state, setState] = React.useState("loading");
  const [story, setStory] = React.useState(null);

  React.useEffect(() => {
    let live = true;
    setState("loading");
    api
      .GET("/api/portal/{token}/health-story", { params: { path: { token: token || "" } } })
      .then(({ data }) => {
        if (!live) return;
        if (data) {
          setStory(data);
          setState("ready");
        } else {
          setStory(null);
          setState("invalid");
        }
      })
      .catch(() => {
        if (live) {
          setStory(null);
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

  const entries = [
    ...story.items.map((i) => ({ kind: "item", date: i.date || "", item: i })),
    ...story.gaps.map((g) => ({ kind: "gap", date: g.startDate, gap: g })),
  ].sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : 0));

  return (
    <div className="mx-auto w-full max-w-xl overflow-x-hidden p-4 break-words">
      <h1 className="text-2xl font-semibold">My health story</h1>
      <p className="mb-4 text-sm">{story.label}</p>
      {entries.length === 0 ? <p className="text-sm">Nothing to show yet.</p> : null}
      <ul className="flex flex-col gap-3">
        {entries.map((e, idx) =>
          e.kind === "gap" ? (
            <li key={"g" + idx} className="rounded border border-dashed p-3 text-sm">
              {e.gap.message}
            </li>
          ) : (
            <li key={e.item.id} className="rounded border p-3">
              <p className="text-xs">{e.item.date ? fmt(e.item.date) : ""}</p>
              <p className="text-sm">{e.item.description}</p>
              <p className="mt-1 flex flex-wrap gap-1 text-xs">
                {e.item.sourceTags.map((t) => (
                  <span key={t} className="rounded border px-2 py-0.5">
                    {t}
                  </span>
                ))}
              </p>
              {e.item.detailLines.length > 0 ? (
                <details className="mt-1 text-sm">
                  <summary>Details</summary>
                  {e.item.detailLines.map((l, k) => (
                    <p key={k}>{l}</p>
                  ))}
                </details>
              ) : null}
            </li>
          ),
        )}
      </ul>
    </div>
  );
}

export default function Screen() {
  const navigate = useNavigate();
  const [pKey, setPKey] = React.useState("synth-hero-04");
  const [tab, setTab] = React.useState("story");
  const [filter, setFilter] = React.useState("All");
  const [open, setOpen] = React.useState({});
  const [answersBy, setAnswersBy] = React.useState(() => {
    const o = {};
    PERSONAS.forEach(function (p) {
      const a = {};
      QUESTIONS.slice(0, p.answered).forEach(function (q) {
        a[q.id] = SAMPLE[q.id];
      });
      o[p.key] = a;
    });
    return o;
  });
  const [step, setStep] = React.useState(null);
  const [whyOpen, setWhyOpen] = React.useState(false);
  const [justFinished, setJustFinished] = React.useState(false);
  const [shareBy, setShareBy] = React.useState({});
  const [confirmRevoke, setConfirmRevoke] = React.useState(false);
  const [copied, setCopied] = React.useState(false);
  const [oldLinkTried, setOldLinkTried] = React.useState(false);
  const [invalidLink, setInvalidLink] = React.useState(false);
  const [inviteShown, setInviteShown] = React.useState(false);

  const persona = PERSONAS.find(function (p) {
    return p.key === pKey;
  });
  const answers = answersBy[pKey];
  const answeredCount = QUESTIONS.filter(function (q) {
    return answers[q.id] != null;
  }).length;
  const complete = answeredCount === QUESTIONS.length;
  const firstUn = QUESTIONS.findIndex(function (q) {
    return answers[q.id] == null;
  });
  const current = step != null ? step : firstUn === -1 ? null : firstUn;
  const shareState = shareBy[pKey] || "none";
  const hasUpdate = !!persona.update;

  const tabs = [
    { key: "story", label: "Health story" },
    {
      key: "intake",
      label: "Symptom questions",
      badge: complete ? "Done" : QUESTIONS.length - answeredCount + " left",
    },
    { key: "prep", label: "Visit prep" },
    { key: "update", label: "Updates", badge: hasUpdate ? "New" : null },
  ];

  function switchPersona(k) {
    setPKey(k);
    setStep(null);
    setWhyOpen(false);
    setJustFinished(false);
    setFilter("All");
    setOpen({});
    setConfirmRevoke(false);
    setCopied(false);
    setOldLinkTried(false);
    setInvalidLink(false);
    setInviteShown(false);
  }
  function setAnswer(q, v) {
    setAnswersBy(function (prev) {
      const next = Object.assign({}, prev);
      next[pKey] = Object.assign({}, prev[pKey]);
      next[pKey][q.id] = v;
      return next;
    });
  }
  function toggleMulti(q, opt) {
    const cur = Array.isArray(answers[q.id]) ? answers[q.id] : [];
    let next;
    if (opt === "None of these") next = cur.includes(opt) ? [] : [opt];
    else {
      next = cur.filter(function (x) {
        return x !== "None of these";
      });
      next = next.includes(opt)
        ? next.filter(function (x) {
            return x !== opt;
          })
        : next.concat([opt]);
    }
    if (next.length === 0) {
      setAnswersBy(function (prev) {
        const n2 = Object.assign({}, prev);
        const a = Object.assign({}, prev[pKey]);
        delete a[q.id];
        n2[pKey] = a;
        return n2;
      });
    } else setAnswer(q, next);
  }
  function goNext() {
    setWhyOpen(false);
    if (current < QUESTIONS.length - 1) setStep(current + 1);
    else {
      setStep(null);
      setJustFinished(true);
    }
  }
  function describe(q) {
    const a = answers[q.id];
    if (a == null) return "Not answered yet";
    if (a === "unsure") return "Not sure (we'll treat this as unknown, not as no)";
    return Array.isArray(a) ? a.join(", ") : a;
  }
  function onTabKey(e, idx) {
    let n = null;
    if (e.key === "ArrowRight") n = (idx + 1) % tabs.length;
    if (e.key === "ArrowLeft") n = (idx + tabs.length - 1) % tabs.length;
    if (n != null) {
      e.preventDefault();
      setTab(tabs[n].key);
      const el = document.getElementById("pp-tab-" + tabs[n].key);
      if (el) el.focus();
    }
  }

  // story
  const story = persona.entries.slice();
  if (complete)
    story.push({
      type: "item",
      id: "intake-done",
      date: persona.intakeDate || TODAY,
      tags: [Y],
      cat: "Other",
      provider: "",
      desc:
        "You finished the symptom questions. " +
        QUESTIONS.length +
        " answers were added to your story.",
      notInRecords: false,
    });
  story.sort(function (a, b) {
    return a.date < b.date
      ? -1
      : a.date > b.date
        ? 1
        : (a.type === "gap" ? 1 : 0) - (b.type === "gap" ? 1 : 0);
  });
  const items = story.filter(function (e) {
    return e.type === "item";
  });
  const shown = story.filter(function (e) {
    return filter === "All" ? true : e.type === "item" && e.tags.includes(filter);
  });
  const shownItems = shown.filter(function (e) {
    return e.type === "item";
  }).length;
  const tagCounts = {};
  ["All", R, C, Y].forEach(function (t) {
    tagCounts[t] =
      t === "All"
        ? items.length
        : items.filter(function (e) {
            return e.tags.includes(t);
          }).length;
  });

  const sumLines = [];
  [
    [
      "Back pain",
      1,
      function (n, p) {
        return (
          n +
          (n === 1 ? " back-pain visit" : " back-pain visits") +
          (p ? " across " + p + (p === 1 ? " provider" : " providers") : "")
        );
      },
    ],
    [
      "Medication",
      2,
      function (n) {
        return n + " pain-relief fills or notes";
      },
    ],
    [
      "Eye",
      2,
      function (n) {
        return n + " eye visits";
      },
    ],
  ].forEach(function (c) {
    const list = items.filter(function (e) {
      return e.cat === c[0];
    });
    if (list.length >= c[1]) {
      const provs = {};
      list.forEach(function (e) {
        if (e.provider && !e.tags.includes(Y)) provs[e.provider] = 1;
      });
      sumLines.push({ key: c[0], label: c[2](list.length, Object.keys(provs).length), list: list });
    }
  });

  const reachRows = [
    { k: "Records", ok: persona.records, text: persona.records ? "Present" : "Not present" },
    { k: "Insurance claims", ok: persona.claims, text: persona.claims ? "Present" : "Not present" },
    {
      k: "Your answers",
      ok: complete,
      text: complete
        ? "Present"
        : answeredCount > 0
          ? "Partly (" + answeredCount + " of " + QUESTIONS.length + ")"
          : "Not present yet",
    },
  ];

  const shareLink = "https://diagnosai.demo/share/<share-token>";
  const inviteLink = "https://diagnosai.demo/invite/<invite-token>";

  function copyLink() {
    try {
      if (navigator.clipboard) navigator.clipboard.writeText(shareLink);
    } catch (e) {
      /* ignore */
    }
    setCopied(true);
  }
  function setShare(v) {
    setShareBy(function (p) {
      const n = Object.assign({}, p);
      n[pKey] = v;
      return n;
    });
    setCopied(false);
    setConfirmRevoke(false);
    setOldLinkTried(false);
  }

  function Tag(props) {
    const t = props.t;
    const Ico = Icons[TAG_ICON[t]];
    return (
      <span className={"pp-tag" + (t === Y ? " pp-tag-dash" : "")}>
        <Ico className="w-4 h-4" aria-hidden="true" />
        {t}
      </span>
    );
  }
  function DateList(props) {
    return <span className="pp-num">{props.dates.map(fmt).join(" · ")}</span>;
  }

  const css = `
  .pp-root{font-family:${brand.fontBody};color:var(--brand-fg);font-size:15px;line-height:1.5;font-variant-numeric:tabular-nums}
  .pp-root *{box-sizing:border-box}
  .pp-root h1,.pp-root h2,.pp-root h3{margin:0;font-family:${brand.fontHeading};letter-spacing:-0.02em}
  .pp-root p{margin:0}
  .pp-root ul,.pp-root ol{margin:0;padding:0;list-style:none}
  .pp-muted{color:color-mix(in srgb,var(--brand-fg) 72%,transparent)}
  .pp-small{font-size:13px}
  .pp-num{font-variant-numeric:tabular-nums}
  .pp-card{background:${brand.primaryColor};border:1px solid ${brand.neutralColor};border-radius:40px;padding:24px}
  .pp-row{background:${brand.primaryColor};border:1px solid ${brand.neutralColor};border-radius:40px;padding:20px 24px;transition:border-color 180ms}
  .pp-row:hover{border-color:var(--brand-fg)}
  .pp-btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:44px;padding:0 24px;border-radius:999px;font:inherit;font-size:15px;font-weight:600;border:1px solid var(--brand-fg);background:var(--brand-fg);color:${brand.backgroundColor};cursor:pointer;transition:opacity 180ms,background-color 180ms,color 180ms,border-color 180ms,transform 180ms}
  .pp-btn:hover{opacity:.88}
  .pp-btn:active{transform:scale(.98)}
  .pp-btn:disabled{opacity:.35;cursor:not-allowed;transform:none}
  .pp-btn-ghost{background:transparent;color:var(--brand-fg);border-color:${brand.neutralColor}}
  .pp-btn-ghost:hover{opacity:1;border-color:var(--brand-fg);background:${brand.primaryColor}}
  .pp-btn-small{min-height:44px;padding:0 20px;font-size:13px}
  .pp-root :focus-visible{outline:2px solid var(--brand-fg);outline-offset:2px}
  .pp-tab{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 20px;border-radius:999px;border:1px solid transparent;background:transparent;color:color-mix(in srgb,var(--brand-fg) 72%,transparent);font:inherit;font-size:15px;font-weight:600;cursor:pointer;transition:background-color 180ms,color 180ms,border-color 180ms;white-space:nowrap}
  .pp-tab:hover{color:var(--brand-fg);border-color:${brand.neutralColor}}
  .pp-tab[aria-selected="true"]{background:var(--brand-fg);color:${brand.backgroundColor}}
  .pp-tab[aria-selected="true"]:hover{color:${brand.backgroundColor}}
  .pp-tab .pp-badge{border-color:currentColor}
  .pp-badge{display:inline-flex;align-items:center;padding:0 8px;border:1px solid ${brand.neutralColor};border-radius:999px;font-size:13px;font-weight:500;line-height:20px}
  .pp-tag{display:inline-flex;align-items:center;gap:8px;padding:0 12px;min-height:24px;border:1px solid var(--brand-fg);border-radius:999px;font-size:13px;font-weight:600;white-space:nowrap}
  .pp-tag-dash{border-style:dashed}
  .pp-chip{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 16px;border-radius:999px;border:1px solid ${brand.neutralColor};background:transparent;color:var(--brand-fg);font:inherit;font-size:13px;font-weight:600;cursor:pointer;transition:background-color 180ms,color 180ms,border-color 180ms}
  .pp-chip:hover{border-color:var(--brand-fg)}
  .pp-chip[aria-pressed="true"]{background:var(--brand-fg);color:${brand.backgroundColor};border-color:var(--brand-fg)}
  .pp-opt{display:flex;align-items:center;gap:12px;min-height:44px;padding:12px 24px;border:1px solid ${brand.neutralColor};border-radius:40px;cursor:pointer;background:${brand.accentColor};transition:border-color 180ms,background-color 180ms}
  .pp-opt:hover{border-color:var(--brand-fg)}
  .pp-opt:focus-within{outline:2px solid var(--brand-fg);outline-offset:2px}
  .pp-opt.is-on{border-color:var(--brand-fg);background:${brand.primaryColor}}
  .pp-opt .pp-mark{width:20px;height:20px;flex:none;border:1px solid var(--brand-fg);border-radius:999px;display:inline-flex;align-items:center;justify-content:center;transition:background-color 180ms}
  .pp-opt.is-multi .pp-mark{border-radius:8px}
  .pp-opt.is-on .pp-mark{background:var(--brand-fg);color:var(--brand-bg)}
  .pp-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
  .pp-input{width:100%;min-height:44px;padding:0 24px;border-radius:40px;border:1px solid ${brand.neutralColor};background:${brand.accentColor};color:var(--brand-fg);font:inherit;font-size:15px}
  select.pp-input{appearance:auto}
  .pp-hatch{width:24px;flex:none;border-radius:999px;border:1px solid ${brand.neutralColor};background:repeating-linear-gradient(135deg,transparent 0 5px,var(--brand-fg) 5px 6px)}
  .pp-band{display:flex;gap:16px;align-items:stretch;padding:12px 24px 12px 12px;border:1px dashed ${brand.neutralColor};border-radius:40px}
  .pp-band-text{flex:1 1 auto;min-width:0;padding-left:16px;position:relative}
  .pp-link{background:none;border:none;color:var(--brand-fg);font:inherit;font-size:13px;text-decoration:underline;text-underline-offset:4px;cursor:pointer;min-height:44px;padding:0 8px}
  .pp-link:hover{opacity:.8}
  .pp-bar{height:8px;border-radius:999px;border:1px solid ${brand.neutralColor};overflow:hidden}
  .pp-bar>div{height:100%;background:var(--brand-fg);transition:width 500ms}
  .pp-in{animation:pp-in 300ms ease both}
  @keyframes pp-in{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
  @media (prefers-reduced-motion:reduce){.pp-root *{animation:none!important;transition:none!important}}
  `;

  const inner = "max-w-[1440px] mx-auto px-6";

  return (
    <div className="pp-root" style={{ backgroundColor: "var(--brand-bg)", minHeight: "100vh" }}>
      <style>{css}</style>

      {/* demo mode bar */}
      <div style={{ borderBottom: "1px solid " + brand.neutralColor }}>
        <div className={inner + " py-4 flex flex-col lg:flex-row lg:items-end gap-4"}>
          <div className="flex flex-col gap-2 lg:w-[320px]">
            <label htmlFor="pp-persona" className="pp-small pp-muted">
              Demo mode: open the invite link for
            </label>
            <select
              id="pp-persona"
              className="pp-input"
              value={pKey}
              onChange={function (e) {
                switchPersona(e.target.value);
              }}
            >
              {PERSONAS.map(function (p) {
                return (
                  <option key={p.key} value={p.key}>
                    {p.name} · {p.key}
                  </option>
                );
              })}
            </select>
          </div>
          <div className="flex flex-wrap gap-2 items-center">
            <button
              type="button"
              className="pp-btn pp-btn-ghost pp-btn-small"
              onClick={function () {
                setInviteShown(true);
                setInvalidLink(false);
              }}
            >
              <Icons.Plus className="w-4 h-4" aria-hidden="true" />
              Issue invite link
            </button>
            <button
              type="button"
              className="pp-btn pp-btn-ghost pp-btn-small"
              aria-pressed={invalidLink}
              onClick={function () {
                setInvalidLink(!invalidLink);
              }}
            >
              {invalidLink ? "Back to a valid link" : "Preview an expired link"}
            </button>
            <button
              type="button"
              className="pp-btn pp-btn-ghost pp-btn-small"
              onClick={function () {
                navigate("demo-console");
              }}
            >
              Demo console
              <Icons.ArrowRight className="w-4 h-4" aria-hidden="true" />
            </button>
          </div>
          <p className="pp-small pp-muted lg:ml-auto lg:max-w-[420px]" role="status">
            {inviteShown ? (
              <span className="pp-in">
                Invite issued for {persona.first}:{" "}
                <span style={{ color: "var(--brand-fg)" }}>{inviteLink}</span>. It opens this
                patient only.
              </span>
            ) : (
              "No sign-in on this side. A patient gets in with an unguessable invite link and sees only their own story."
            )}
          </p>
        </div>
      </div>

      <main className={inner + " pt-10 pb-10 flex flex-col gap-10"}>
        {invalidLink ? (
          <section
            className="pp-card pp-in flex flex-col gap-6 items-start"
            style={{ padding: 40 }}
            aria-labelledby="pp-invalid"
          >
            <span className="pp-badge">
              <Icons.AlertCircle className="w-4 h-4" aria-hidden="true" />
              &nbsp;Link not valid
            </span>
            <h1 id="pp-invalid" style={{ fontSize: 28, fontWeight: 600 }}>
              This link is no longer valid
            </h1>
            <p className="pp-muted max-w-[560px]">
              The link may have been changed, may have expired, or your clinician may have turned it
              off. We have not shown any health information. Nothing about you was lost.
            </p>
            <p className="max-w-[560px]">
              To get back in, ask your clinic for a new invite link. Anyone who sees this page
              learns nothing about the person it was issued to.
            </p>
            <button
              type="button"
              className="pp-btn"
              onClick={function () {
                setInvalidLink(false);
              }}
            >
              Ask my clinic for a new link
            </button>
          </section>
        ) : (
          <React.Fragment>
            {/* header region */}
            <header className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-stretch">
              <div className="lg:col-span-2 flex flex-col justify-between gap-6">
                <div className="flex flex-wrap items-center gap-3">
                  <span className="pp-badge">
                    <Icons.AlertCircle className="w-4 h-4" aria-hidden="true" />
                    &nbsp;Synthetic demonstration data
                  </span>
                  <span className="pp-small pp-muted">
                    Hi {persona.first}, this is your own story. Nobody else can open it.
                  </span>
                </div>
                <div className="flex flex-col gap-4">
                  <h1 style={{ fontSize: 28, fontWeight: 600, lineHeight: 1.2 }}>
                    Your health story
                  </h1>
                  <p className="pp-muted max-w-[620px]">
                    Your records, insurance claims and your own answers, in date order. Each line
                    says where it came from, and the blank stretches are marked as blank instead of
                    left out.
                  </p>
                </div>
              </div>
              <section className="pp-card flex flex-col gap-4" aria-labelledby="pp-reach">
                <h2 id="pp-reach" style={{ fontSize: 15, fontWeight: 600 }}>
                  How much history we can reach
                </h2>
                <p style={{ fontSize: 24, fontWeight: 600, lineHeight: 1.2 }}>
                  {spanLabel(persona.earliest)}
                </p>
                <p className="pp-small pp-muted">
                  Earliest reachable item: {fmt(persona.earliest)}
                </p>
                <ul className="flex flex-col gap-2">
                  {reachRows.map(function (r) {
                    return (
                      <li
                        key={r.k}
                        className="flex items-center justify-between gap-3 pp-small"
                        style={{ borderTop: "1px solid " + brand.neutralColor, paddingTop: 8 }}
                      >
                        <span className="flex items-center gap-2">
                          {r.ok ? (
                            <Icons.CheckCircle className="w-4 h-4" aria-hidden="true" />
                          ) : (
                            <Icons.X className="w-4 h-4" aria-hidden="true" />
                          )}
                          {r.k}
                        </span>
                        <span className={r.ok ? "" : "pp-muted"} style={{ fontWeight: 600 }}>
                          {r.text}
                        </span>
                      </li>
                    );
                  })}
                </ul>
              </section>
            </header>

            {/* tabs */}
            <div
              role="tablist"
              aria-label="Sections of your health story"
              className="flex flex-wrap gap-2"
            >
              {tabs.map(function (t, idx) {
                return (
                  <button
                    key={t.key}
                    id={"pp-tab-" + t.key}
                    type="button"
                    role="tab"
                    className="pp-tab"
                    aria-selected={tab === t.key}
                    aria-controls={"pp-panel-" + t.key}
                    tabIndex={tab === t.key ? 0 : -1}
                    onClick={function () {
                      setTab(t.key);
                    }}
                    onKeyDown={function (e) {
                      onTabKey(e, idx);
                    }}
                  >
                    {t.label}
                    {t.badge ? <span className="pp-badge">{t.badge}</span> : null}
                  </button>
                );
              })}
            </div>

            {/* STORY */}
            {tab === "story" && (
              <div
                id="pp-panel-story"
                role="tabpanel"
                aria-labelledby="pp-tab-story"
                className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-start pp-in"
              >
                <section className="lg:col-span-2 flex flex-col gap-4" aria-labelledby="pp-tl">
                  <div className="flex flex-wrap items-center justify-between gap-4">
                    <h2 id="pp-tl" style={{ fontSize: 24, fontWeight: 600 }}>
                      Timeline
                    </h2>
                    <p className="pp-small pp-muted" role="status">
                      Showing {shownItems} of {items.length} items
                      {filter !== "All" ? ", " + (items.length - shownItems) + " hidden" : ""}
                    </p>
                  </div>
                  <div
                    className="flex flex-wrap gap-2"
                    role="group"
                    aria-label="Filter by where an item came from"
                  >
                    {["All", R, C, Y].map(function (t) {
                      return (
                        <button
                          key={t}
                          type="button"
                          className="pp-chip"
                          aria-pressed={filter === t}
                          onClick={function () {
                            setFilter(t);
                          }}
                        >
                          {t}
                          <span className="pp-num" style={{ opacity: 0.8 }}>
                            {tagCounts[t]}
                          </span>
                        </button>
                      );
                    })}
                  </div>
                  <ol className="flex flex-col gap-4">
                    {persona.unreachableBefore && filter === "All" && (
                      <li className="pp-in">
                        <div className="pp-band">
                          <div className="pp-hatch" aria-hidden="true"></div>
                          <div className="flex flex-col gap-2 py-2">
                            <p style={{ fontWeight: 600 }}>
                              History before {fmt(persona.unreachableBefore.until)} is not reachable
                            </p>
                            <p className="pp-small pp-muted">
                              We could not reach records for this period.{" "}
                              {persona.unreachableBefore.why} This is missing history, not a sign
                              that nothing happened.
                            </p>
                          </div>
                        </div>
                      </li>
                    )}
                    {shown.length === 0 && (
                      <li className="pp-card pp-in flex flex-col gap-3 items-start">
                        <h3 style={{ fontSize: 15, fontWeight: 600 }}>
                          Nothing from this source yet
                        </h3>
                        <p className="pp-muted">
                          No items are tagged "{filter}" in your story. Answering the symptom
                          questions adds items tagged "You told us".
                        </p>
                        <button
                          type="button"
                          className="pp-btn pp-btn-ghost pp-btn-small"
                          onClick={function () {
                            setFilter("All");
                          }}
                        >
                          Show everything
                        </button>
                      </li>
                    )}
                    {shown.map(function (e) {
                      if (e.type === "gap") {
                        return (
                          <li key={e.id} className="pp-in">
                            <div className="pp-band">
                              <div className="pp-hatch" aria-hidden="true"></div>
                              <div className="pp-band-text flex flex-col gap-2 py-2">
                                <p style={{ fontWeight: 600 }}>
                                  We could not reach records for this period
                                </p>
                                <p className="pp-small pp-muted pp-num">
                                  {e.months} months · {fmt(e.start)} to {fmt(e.end)}
                                </p>
                              </div>
                            </div>
                          </li>
                        );
                      }
                      return (
                        <li key={e.id} className="pp-in flex flex-col sm:flex-row gap-2 sm:gap-6">
                          <time
                            dateTime={e.date}
                            className="pp-small pp-muted pp-num sm:w-[112px] shrink-0 sm:pt-5"
                            style={{ paddingLeft: 8 }}
                          >
                            {fmt(e.date)}
                          </time>
                          <div className="pp-row flex-1 flex flex-col gap-3">
                            <p>{e.desc}</p>
                            <div className="flex flex-wrap items-center gap-2">
                              {e.tags.map(function (t) {
                                return <Tag key={t} t={t} />;
                              })}
                              {e.provider && !e.tags.includes(Y) ? (
                                <span className="pp-small pp-muted">{e.provider}</span>
                              ) : null}
                            </div>
                            {e.notInRecords && (
                              <p className="pp-small pp-muted flex items-center gap-2">
                                <Icons.AlertCircle
                                  className="w-4 h-4 shrink-0"
                                  aria-hidden="true"
                                />
                                Not in your records or insurance claims. Only you have told us about
                                this.
                              </p>
                            )}
                          </div>
                        </li>
                      );
                    })}
                  </ol>
                </section>

                <div className="flex flex-col gap-6">
                  <section className="pp-card flex flex-col gap-4" aria-labelledby="pp-pat">
                    <h2 id="pp-pat" style={{ fontSize: 15, fontWeight: 600 }}>
                      What we counted across providers
                    </h2>
                    {sumLines.length === 0 ? (
                      <p className="pp-small pp-muted">Nothing to count yet.</p>
                    ) : (
                      <ul className="flex flex-col gap-2">
                        {sumLines.map(function (s) {
                          const isOpen = !!open[s.key];
                          return (
                            <li
                              key={s.key}
                              style={{
                                borderTop: "1px solid " + brand.neutralColor,
                                paddingTop: 8,
                              }}
                            >
                              <button
                                type="button"
                                className="pp-link"
                                style={{
                                  textDecoration: "none",
                                  display: "flex",
                                  width: "100%",
                                  justifyContent: "space-between",
                                  alignItems: "center",
                                  gap: 8,
                                  textAlign: "left",
                                  fontSize: 15,
                                  fontWeight: 600,
                                  padding: 0,
                                }}
                                aria-expanded={isOpen}
                                aria-controls={"pp-sum-" + s.key}
                                onClick={function () {
                                  const n = Object.assign({}, open);
                                  n[s.key] = !isOpen;
                                  setOpen(n);
                                }}
                              >
                                <span>{s.label}</span>
                                {isOpen ? (
                                  <Icons.ChevronDown
                                    className="w-4 h-4 shrink-0"
                                    aria-hidden="true"
                                  />
                                ) : (
                                  <Icons.ChevronRight
                                    className="w-4 h-4 shrink-0"
                                    aria-hidden="true"
                                  />
                                )}
                              </button>
                              {isOpen && (
                                <ul
                                  id={"pp-sum-" + s.key}
                                  className="pp-in flex flex-col gap-2"
                                  style={{ paddingTop: 12 }}
                                >
                                  {s.list.map(function (e) {
                                    return (
                                      <li key={e.id} className="pp-small flex flex-col gap-2">
                                        <span className="pp-num" style={{ fontWeight: 600 }}>
                                          {fmt(e.date)}
                                        </span>
                                        <span className="pp-muted">{e.desc}</span>
                                      </li>
                                    );
                                  })}
                                </ul>
                              )}
                            </li>
                          );
                        })}
                      </ul>
                    )}
                  </section>
                  <section className="pp-card flex flex-col gap-4" aria-labelledby="pp-key">
                    <h2 id="pp-key" style={{ fontSize: 15, fontWeight: 600 }}>
                      Where each line comes from
                    </h2>
                    <ul className="flex flex-col gap-4">
                      {["Record", "Insurance claim", "You told us"].map(function (t) {
                        return (
                          <li key={t} className="flex flex-col gap-2 items-start">
                            <Tag t={t} />
                            <span className="pp-small pp-muted">{TAG_HELP[t]}</span>
                          </li>
                        );
                      })}
                    </ul>
                  </section>
                </div>
              </div>
            )}

            {/* INTAKE */}
            {tab === "intake" && (
              <div
                id="pp-panel-intake"
                role="tabpanel"
                aria-labelledby="pp-tab-intake"
                className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-start pp-in"
              >
                {current != null ? (
                  <section
                    className="lg:col-span-2 pp-card flex flex-col gap-6"
                    style={{ padding: 40 }}
                    aria-labelledby="pp-q"
                  >
                    <div className="flex flex-col gap-3">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <p className="pp-small pp-muted pp-num" role="status">
                          Question {current + 1} of {QUESTIONS.length} ·{" "}
                          {QUESTIONS.length - current - 1} left
                        </p>
                        <p className="pp-small pp-muted">Saved as you go</p>
                      </div>
                      <div
                        className="pp-bar"
                        role="progressbar"
                        aria-label="Symptom questions progress"
                        aria-valuemin={0}
                        aria-valuemax={QUESTIONS.length}
                        aria-valuenow={current + 1}
                      >
                        <div
                          style={{ width: ((current + 1) / QUESTIONS.length) * 100 + "%" }}
                        ></div>
                      </div>
                    </div>
                    {answeredCount > 0 && current === firstUn && step == null && (
                      <p className="pp-small pp-muted flex items-center gap-2 pp-in">
                        <Icons.CheckCircle className="w-4 h-4 shrink-0" aria-hidden="true" />
                        Welcome back. Your {answeredCount} earlier answers are kept, and we picked
                        up at the next question.
                      </p>
                    )}
                    <fieldset
                      key={QUESTIONS[current].id}
                      className="pp-in flex flex-col gap-4"
                      style={{ border: "none", padding: 0, margin: 0, minWidth: 0 }}
                    >
                      <legend style={{ padding: 0, marginBottom: 16 }}>
                        <h2 id="pp-q" style={{ fontSize: 24, fontWeight: 600, lineHeight: 1.25 }}>
                          {QUESTIONS[current].text}
                        </h2>
                      </legend>
                      <div className="flex flex-col gap-3">
                        {QUESTIONS[current].options.map(function (opt) {
                          const q = QUESTIONS[current];
                          const a = answers[q.id];
                          const multi = q.kind === "multi";
                          const on = multi ? Array.isArray(a) && a.includes(opt) : a === opt;
                          return (
                            <label
                              key={opt}
                              className={
                                "pp-opt" + (on ? " is-on" : "") + (multi ? " is-multi" : "")
                              }
                              style={{ position: "relative" }}
                            >
                              <input
                                type={multi ? "checkbox" : "radio"}
                                className="pp-sr"
                                name={q.id}
                                checked={on}
                                onChange={function () {
                                  if (multi) toggleMulti(q, opt);
                                  else setAnswer(q, opt);
                                }}
                              />
                              <span className="pp-mark" aria-hidden="true">
                                {on ? <Icons.Check className="w-4 h-4" /> : null}
                              </span>
                              <span>{opt}</span>
                            </label>
                          );
                        })}
                      </div>
                    </fieldset>
                    <div>
                      <button
                        type="button"
                        className="pp-link"
                        style={{ paddingLeft: 0 }}
                        aria-expanded={whyOpen}
                        aria-controls="pp-why"
                        onClick={function () {
                          setWhyOpen(!whyOpen);
                        }}
                      >
                        {whyOpen ? "Hide why we ask" : "Why we ask"}
                      </button>
                      {whyOpen && (
                        <p
                          id="pp-why"
                          className="pp-in pp-muted max-w-[560px]"
                          style={{
                            borderLeft: "1px solid " + brand.neutralColor,
                            paddingLeft: 16,
                            marginTop: 8,
                          }}
                        >
                          {QUESTIONS[current].why}
                        </p>
                      )}
                    </div>
                    <div
                      className="flex flex-wrap items-center gap-3"
                      style={{ borderTop: "1px solid " + brand.neutralColor, paddingTop: 24 }}
                    >
                      <button
                        type="button"
                        className="pp-btn pp-btn-ghost"
                        disabled={current === 0}
                        onClick={function () {
                          setWhyOpen(false);
                          setStep(current - 1);
                        }}
                      >
                        <Icons.ArrowLeft className="w-4 h-4" aria-hidden="true" />
                        Back
                      </button>
                      <button
                        type="button"
                        className="pp-btn pp-btn-ghost"
                        onClick={function () {
                          setAnswer(QUESTIONS[current], "unsure");
                          goNext();
                        }}
                      >
                        I'm not sure
                      </button>
                      <button
                        type="button"
                        className="pp-btn sm:ml-auto"
                        disabled={answers[QUESTIONS[current].id] == null}
                        onClick={goNext}
                      >
                        {current === QUESTIONS.length - 1 ? "Finish and save" : "Next question"}
                        <Icons.ArrowRight className="w-4 h-4" aria-hidden="true" />
                      </button>
                    </div>
                    <p className="pp-small pp-muted">
                      Choosing "I'm not sure" is fine. We record it as unknown, never as "no".
                    </p>
                  </section>
                ) : (
                  <section className="lg:col-span-2 flex flex-col gap-6" aria-labelledby="pp-done">
                    {justFinished && (
                      <div className="pp-card pp-in flex flex-col gap-4 items-start" role="status">
                        <span className="pp-badge">
                          <Icons.CheckCircle className="w-4 h-4" aria-hidden="true" />
                          &nbsp;Saved
                        </span>
                        <h2 id="pp-done" style={{ fontSize: 24, fontWeight: 600 }}>
                          Thank you, {persona.first}. Your answers are in your story.
                        </h2>
                        <p className="pp-muted max-w-[560px]">
                          They now appear on your timeline tagged "You told us". Your visit prep is
                          ready to read.
                        </p>
                        <button
                          type="button"
                          className="pp-btn"
                          onClick={function () {
                            setJustFinished(false);
                            setTab("prep");
                          }}
                        >
                          Open my visit prep
                          <Icons.ArrowRight className="w-4 h-4" aria-hidden="true" />
                        </button>
                      </div>
                    )}
                    <div className="pp-card flex flex-col gap-4">
                      {!justFinished && (
                        <h2 id="pp-done" style={{ fontSize: 24, fontWeight: 600 }}>
                          Your answers
                        </h2>
                      )}
                      {justFinished && (
                        <h3 style={{ fontSize: 15, fontWeight: 600 }}>Your answers</h3>
                      )}
                      <ul className="flex flex-col">
                        {QUESTIONS.map(function (q, idx) {
                          return (
                            <li
                              key={q.id}
                              className="flex flex-col sm:flex-row sm:items-center justify-between gap-3"
                              style={{
                                borderTop: "1px solid " + brand.neutralColor,
                                padding: "12px 0",
                              }}
                            >
                              <div className="flex flex-col gap-2">
                                <span className="pp-small pp-muted">
                                  {q.text.split(":")[0].replace(/\?$/, "")}
                                </span>
                                <span style={{ fontWeight: 600 }}>{describe(q)}</span>
                              </div>
                              <button
                                type="button"
                                className="pp-btn pp-btn-ghost pp-btn-small"
                                onClick={function () {
                                  setJustFinished(false);
                                  setStep(idx);
                                }}
                              >
                                <Icons.Edit className="w-4 h-4" aria-hidden="true" />
                                Change<span className="pp-sr"> answer {idx + 1}</span>
                              </button>
                            </li>
                          );
                        })}
                      </ul>
                    </div>
                  </section>
                )}
                <aside className="pp-card flex flex-col gap-4" aria-labelledby="pp-ia">
                  <h2 id="pp-ia" style={{ fontSize: 15, fontWeight: 600 }}>
                    About these questions
                  </h2>
                  <p className="pp-muted">
                    One question at a time, in about 10 minutes. They cover the things records
                    rarely hold: stiffness, night pain, what helps, family history and where you
                    feel it.
                  </p>
                  <ul className="flex flex-col gap-2">
                    {QUESTIONS.map(function (q, idx) {
                      const done = answers[q.id] != null;
                      return (
                        <li
                          key={q.id}
                          className="flex items-center gap-2 pp-small"
                          style={{ color: done ? "var(--brand-fg)" : undefined }}
                        >
                          {done ? (
                            <Icons.CheckCircle className="w-4 h-4 shrink-0" aria-hidden="true" />
                          ) : (
                            <Icons.Clock className="w-4 h-4 shrink-0 pp-muted" aria-hidden="true" />
                          )}
                          <span className={done ? "" : "pp-muted"}>
                            {idx + 1}.{" "}
                            {
                              [
                                "Morning stiffness",
                                "Night pain",
                                "Exercise or rest",
                                "Alternating buttock pain",
                                "Pain tablets",
                                "Family history",
                                "Body map",
                              ][idx]
                            }
                          </span>
                          <span className="pp-sr">{done ? " answered" : " not answered"}</span>
                        </li>
                      );
                    })}
                  </ul>
                </aside>
              </div>
            )}

            {/* VISIT PREP */}
            {tab === "prep" && (
              <div
                id="pp-panel-prep"
                role="tabpanel"
                aria-labelledby="pp-tab-prep"
                className="pp-in"
              >
                {!complete ? (
                  <section
                    className="pp-card flex flex-col gap-4 items-start max-w-[720px]"
                    style={{ padding: 40 }}
                    aria-labelledby="pp-lock"
                  >
                    <span className="pp-badge">
                      <Icons.Clock className="w-4 h-4" aria-hidden="true" />
                      &nbsp;{QUESTIONS.length - answeredCount} questions left
                    </span>
                    <h2 id="pp-lock" style={{ fontSize: 24, fontWeight: 600 }}>
                      Your visit prep opens once the questions are done
                    </h2>
                    <p className="pp-muted">
                      Your answers are what connect the scattered pieces, such as care you paid for
                      yourself or how tablets worked for you.{" "}
                      {answeredCount === 0
                        ? "It takes about 10 minutes, one question per screen."
                        : "You are " +
                          answeredCount +
                          " of " +
                          QUESTIONS.length +
                          " of the way there, and your answers are saved."}
                    </p>
                    <button
                      type="button"
                      className="pp-btn"
                      onClick={function () {
                        setStep(null);
                        setTab("intake");
                      }}
                    >
                      {answeredCount === 0 ? "Start the questions" : "Continue the questions"}
                      <Icons.ArrowRight className="w-4 h-4" aria-hidden="true" />
                    </button>
                  </section>
                ) : (
                  <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-start">
                    <div className="lg:col-span-2 flex flex-col gap-6">
                      <section className="pp-card flex flex-col gap-4" aria-labelledby="pp-acc">
                        <h2 id="pp-acc" style={{ fontSize: 24, fontWeight: 600 }}>
                          Your story in a few lines
                        </h2>
                        <p className="max-w-[640px]">{persona.prep.account}</p>
                        <p className="pp-small pp-muted">
                          Written from your own records and answers. It describes history only. It
                          does not say what is wrong.
                        </p>
                      </section>
                      <section className="pp-card flex flex-col gap-4" aria-labelledby="pp-pats">
                        <h2 id="pp-pats" style={{ fontSize: 24, fontWeight: 600 }}>
                          Patterns worth raising
                        </h2>
                        <ul className="flex flex-col">
                          {persona.prep.patterns.map(function (p, i) {
                            return (
                              <li
                                key={i}
                                className="flex flex-col gap-2"
                                style={{
                                  borderTop: "1px solid " + brand.neutralColor,
                                  padding: "16px 0",
                                }}
                              >
                                <h3 style={{ fontSize: 15, fontWeight: 600 }}>{p.t}</h3>
                                <p className="pp-small pp-muted">
                                  <span className="sr-only">Dates: </span>
                                  <DateList dates={p.dates} />
                                </p>
                              </li>
                            );
                          })}
                        </ul>
                      </section>
                      <section className="pp-card flex flex-col gap-4" aria-labelledby="pp-qs">
                        <h2 id="pp-qs" style={{ fontSize: 24, fontWeight: 600 }}>
                          Questions you could ask
                        </h2>
                        <ol className="flex flex-col gap-3">
                          {persona.prep.questions.map(function (q, i) {
                            return (
                              <li key={i} className="flex items-start gap-3">
                                <span className="pp-badge pp-num" aria-hidden="true">
                                  {i + 1}
                                </span>
                                <span>{q}</span>
                              </li>
                            );
                          })}
                        </ol>
                      </section>
                    </div>

                    <section className="pp-card flex flex-col gap-4" aria-labelledby="pp-share">
                      <h2 id="pp-share" style={{ fontSize: 24, fontWeight: 600 }}>
                        Show your clinician
                      </h2>
                      {shareState === "none" && (
                        <React.Fragment>
                          <p className="pp-muted">
                            Make a link and a QR code for this prep. Your clinician opens it and
                            starts from your evidence.
                          </p>
                          <button
                            type="button"
                            className="pp-btn"
                            onClick={function () {
                              setShare("active");
                            }}
                          >
                            <Icons.Upload className="w-4 h-4" aria-hidden="true" />
                            Create share link
                          </button>
                          <p className="pp-small pp-muted">
                            We do not send any email or text message. Only someone you give the link
                            to can open it.
                          </p>
                        </React.Fragment>
                      )}
                      {shareState === "active" && (
                        <div className="pp-in flex flex-col gap-4">
                          <div className="flex flex-col gap-2">
                            <label htmlFor="pp-link" className="pp-small pp-muted">
                              Share link
                            </label>
                            <input
                              id="pp-link"
                              className="pp-input"
                              readOnly
                              value={shareLink}
                              onFocus={function (e) {
                                e.target.select();
                              }}
                            />
                          </div>
                          <div className="flex flex-wrap gap-2 items-center">
                            <button type="button" className="pp-btn" onClick={copyLink}>
                              {copied ? (
                                <Icons.Check className="w-4 h-4" aria-hidden="true" />
                              ) : null}
                              {copied ? "Link copied" : "Copy link"}
                            </button>
                          </div>
                          <figure style={{ margin: 0 }} className="flex flex-col gap-2 items-start">
                            <svg
                              viewBox="0 0 25 25"
                              width="168"
                              height="168"
                              role="img"
                              aria-label="QR code for the same share link"
                              shapeRendering="crispEdges"
                              style={{ borderRadius: 24, display: "block" }}
                            >
                              <rect width="25" height="25" fill="var(--brand-fg)" />
                              {qrCells(pKey).map(function (c) {
                                return (
                                  <rect
                                    key={c[0] + "-" + c[1]}
                                    x={c[1]}
                                    y={c[0]}
                                    width="1"
                                    height="1"
                                    fill="var(--brand-bg)"
                                  />
                                );
                              })}
                            </svg>
                            <figcaption className="pp-small pp-muted">
                              Same link as above. Link expires on 10 Dec 2026.
                            </figcaption>
                          </figure>
                          <p className="pp-small pp-muted">
                            No email or text message was sent. Synthetic demonstration data.
                          </p>
                          {!confirmRevoke ? (
                            <button
                              type="button"
                              className="pp-btn pp-btn-ghost"
                              onClick={function () {
                                setConfirmRevoke(true);
                              }}
                            >
                              <Icons.Trash className="w-4 h-4" aria-hidden="true" />
                              Revoke link
                            </button>
                          ) : (
                            <div
                              className="pp-in flex flex-col gap-3"
                              role="alertdialog"
                              aria-label="Confirm revoking the share link"
                              style={{
                                border: "1px solid var(--brand-fg)",
                                borderRadius: 24,
                                padding: 16,
                              }}
                            >
                              <p>
                                Turn this link off? Anyone who opens it afterwards sees nothing
                                about you.
                              </p>
                              <div className="flex flex-wrap gap-2">
                                <button
                                  type="button"
                                  className="pp-btn pp-btn-small"
                                  onClick={function () {
                                    setShare("revoked");
                                  }}
                                >
                                  Yes, revoke it
                                </button>
                                <button
                                  type="button"
                                  className="pp-btn pp-btn-ghost pp-btn-small"
                                  onClick={function () {
                                    setConfirmRevoke(false);
                                  }}
                                >
                                  Keep it
                                </button>
                              </div>
                            </div>
                          )}
                        </div>
                      )}
                      {shareState === "revoked" && (
                        <div className="pp-in flex flex-col gap-4">
                          <p role="status" className="flex items-start gap-2">
                            <Icons.CheckCircle
                              className="w-4 h-4 shrink-0"
                              style={{ marginTop: 4 }}
                              aria-hidden="true"
                            />
                            Link revoked. It no longer opens your story.
                          </p>
                          <button
                            type="button"
                            className="pp-btn pp-btn-ghost pp-btn-small"
                            onClick={function () {
                              setOldLinkTried(true);
                            }}
                          >
                            Try the old link
                          </button>
                          {oldLinkTried && (
                            <div className="pp-in pp-band" role="status">
                              <div className="pp-hatch" aria-hidden="true"></div>
                              <div className="flex flex-col gap-2 py-2">
                                <p style={{ fontWeight: 600 }}>This link is no longer valid</p>
                                <p className="pp-small pp-muted">
                                  No health information is shown. Ask for a new link to see it
                                  again.
                                </p>
                              </div>
                            </div>
                          )}
                          <button
                            type="button"
                            className="pp-btn"
                            onClick={function () {
                              setShare("active");
                            }}
                          >
                            Create a new share link
                          </button>
                        </div>
                      )}
                    </section>
                  </div>
                )}
              </div>
            )}

            {/* UPDATES */}
            {tab === "update" && (
              <div
                id="pp-panel-update"
                role="tabpanel"
                aria-labelledby="pp-tab-update"
                className="pp-in"
              >
                {hasUpdate ? (
                  <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-start">
                    <section
                      className="lg:col-span-2 pp-card flex flex-col gap-6"
                      style={{ padding: 40 }}
                      aria-labelledby="pp-upd"
                    >
                      <div className="flex flex-col gap-3 items-start">
                        <span className="pp-badge">
                          New · from your care team · {fmt(persona.update.recordedOn)}
                        </span>
                        <h2 id="pp-upd" style={{ fontSize: 24, fontWeight: 600, lineHeight: 1.25 }}>
                          Your recent tests came back in good order
                        </h2>
                        <p className="pp-muted max-w-[600px]">
                          Your care team looked into your back pain with a few extra tests. This is
                          a short, calm summary of what they found. You do not need to do anything
                          because of it.
                        </p>
                      </div>
                      <div className="flex flex-col gap-3">
                        <h3 style={{ fontSize: 15, fontWeight: 600 }}>Tests that were done</h3>
                        <ul className="flex flex-col">
                          {persona.update.tests.map(function (t) {
                            return (
                              <li
                                key={t.name}
                                className="flex flex-col sm:flex-row sm:justify-between gap-2"
                                style={{
                                  borderTop: "1px solid " + brand.neutralColor,
                                  padding: "12px 0",
                                }}
                              >
                                <span>{t.name}</span>
                                <span
                                  className="flex items-center gap-2"
                                  style={{ fontWeight: 600 }}
                                >
                                  <Icons.CheckCircle className="w-4 h-4" aria-hidden="true" />
                                  {t.result}
                                </span>
                              </li>
                            );
                          })}
                        </ul>
                      </div>
                      <div className="flex flex-col gap-2">
                        <h3 style={{ fontSize: 15, fontWeight: 600 }}>What this ruled out</h3>
                        <p className="max-w-[600px]">
                          These results did not show the signs of inflammation in the spine or the
                          joints at the base of the spine that your care team was checking for.
                        </p>
                      </div>
                      <div className="flex flex-col gap-2">
                        <h3 style={{ fontSize: 15, fontWeight: 600 }}>What happens next</h3>
                        <p className="max-w-[600px]">
                          Your pain is real and still worth looking after. Your clinician will talk
                          with you about it at your next visit, including your sleep.
                        </p>
                      </div>
                    </section>
                    <section className="pp-card flex flex-col gap-4" aria-labelledby="pp-chg">
                      <h2 id="pp-chg" style={{ fontSize: 15, fontWeight: 600 }}>
                        If your symptoms change
                      </h2>
                      <ul className="flex flex-col gap-3">
                        {[
                          "Back pain that wakes you at night or gets worse over a few weeks",
                          "A red, painful or light-sensitive eye",
                          "New swelling or pain in a joint, or in your heels",
                          "Anything that worries you, even if it is not on this list",
                        ].map(function (s) {
                          return (
                            <li key={s} className="flex items-start gap-3">
                              <Icons.ChevronRight
                                className="w-4 h-4 shrink-0"
                                style={{ marginTop: 4 }}
                                aria-hidden="true"
                              />
                              <span>{s}</span>
                            </li>
                          );
                        })}
                      </ul>
                      <p className="pp-small pp-muted">
                        Contact your clinic and mention this update. For anything urgent, use your
                        local emergency number. This page was not sent by email, text or app alert.
                        It appears here only.
                      </p>
                    </section>
                  </div>
                ) : (
                  <section
                    className="pp-card flex flex-col gap-4 items-start max-w-[720px]"
                    style={{ padding: 40 }}
                    aria-labelledby="pp-noupd"
                  >
                    <span className="pp-badge">
                      <Icons.Bell className="w-4 h-4" aria-hidden="true" />
                      &nbsp;Nothing new
                    </span>
                    <h2 id="pp-noupd" style={{ fontSize: 24, fontWeight: 600 }}>
                      No updates from your care team
                    </h2>
                    <p className="pp-muted">
                      If your clinician records the results of any tests, a plain-language summary
                      will appear here, on this same link. We never send email, texts or app alerts,
                      so check back after your next appointment.
                    </p>
                    <button
                      type="button"
                      className="pp-btn pp-btn-ghost"
                      onClick={function () {
                        setTab("story");
                      }}
                    >
                      Back to my health story
                    </button>
                  </section>
                )}
              </div>
            )}
          </React.Fragment>
        )}
      </main>

      <footer style={{ borderTop: "1px solid " + brand.neutralColor }}>
        <div
          className={
            inner + " py-6 flex flex-col md:flex-row md:items-center justify-between gap-4"
          }
        >
          <p className="pp-small pp-muted max-w-[640px]">
            DiagnosAI shows your history so you can talk it through with a clinician. It does not
            give a diagnosis. All data on this screen is synthetic demonstration data.
          </p>
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              className="pp-link"
              onClick={function () {
                navigate("sign-in");
              }}
            >
              Clinician sign-in
            </button>
            <button
              type="button"
              className="pp-link"
              onClick={function () {
                navigate("odyssey-replay");
              }}
            >
              Odyssey replay
            </button>
          </div>
        </div>
      </footer>
    </div>
  );
}
