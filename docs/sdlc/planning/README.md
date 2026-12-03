# Planning

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
### EPIC-001 · approved · source: planning:EPIC-001

Load the supplied labelled synthetic dataset (FHIR R4 bundles and claims, v0.1 test split, hero personas synth-hero-01..06 plus look-alike cohort) and merge records, claims and intake answers into one chronological patient timeline. Every item carries a provenance tag and gaps/unreachable history are made explicit rather than silently absent.

Goal: ingestion of pre-existing synthetic files plus a single merged, provenance-tagged timeline that shows gaps as gaps.

Stories: US-001, US-002, US-003, US-004, US-005, US-006 (6 stories, 24 points, all assigned to backend-agent).
Task breakdown present in the plan for US-001: schema with JSONB payload and indexed code/date columns; bundle parser with per-resource validation and skip reporting; idempotent re-load keyed on patient and resource identifier; loader exposed as both FastAPI endpoint and CLI command writing an ingest_runs record (all backend-agent, unpointed).

Assumptions carried into this epic (as stated in the input):
- The dataset already exists as files; no synthetic data generator is built.
- No live EHR, health-portal or insurer connections; loading is from supplied files only.
- Storage is PostgreSQL with JSONB for bundles and claims, hosted in a US region.
- The discovery intake tagged the project 'Energy & Utilities' but the product is digital health, so no energy-sector rules (NERC CIP, IEC 62443, meter data) are applied — flagged for the human to confirm or correct.
- All data is synthetic, so there is no PHI and no IRB obligation.

Provenance tags in scope: 'Record', 'Insurance claim', 'You told us'.

**Related:** US-001, US-002, US-003, US-004, US-005, US-006

### EPIC-002 · approved · source: planning:EPIC-002

Build a generic scoring engine driven by a declarative axSpA condition pack encoding ASAS/SPARTAN referral logic and the PRD signal map, combined with pre-computed boosted-tree scores imported per patient. Scoring is point-in-time and replayable, every flag links to its source, and 'Insufficient history' is a distinct tier never rendered as Low.

Goal: transparent, file-configurable risk engine for axSpA.

Scope signals named in the epic: ICD-10 back-pain, uveitis, psoriasis, IBD and enthesitis codes; NSAID fills; CRP/ESR and HLA-B27 LOINCs; care-seeking patterns; intake answers.

Stories: US-007, US-008, US-009, US-010, US-011, US-012, US-013, US-014, US-015 (9 stories, 40 points — the largest epic — all assigned to backend-agent).
Task breakdown present in the plan for US-008: code-set matcher driving all coded signals from the pack; chronic-back-pain-onset and care-seeking pattern detectors; medication-fill and laboratory result detectors; intake-answer signal detection tagged 'You told us' (all backend-agent, unpointed).

Assumptions carried into this epic (as stated in the input):
- The condition pack is a configuration file (code sets, signal definitions, weights, tier thresholds, counter-evidence and look-alike rules, workup text) edited as a file — no in-app visual rule builder.
- Boosted-tree scores are supplied with the dataset; no model training happens in the application.
- Radiology 'NLP' is deterministic phrase and keyword matching over synthetic report text, not a trained model.
- The codes in the pack are starting points still needing a clinical informaticist's review before tuning.
- axSpA is the only condition in scope — no second condition pack and no broader differential.

**Related:** US-007, US-008, US-009, US-010, US-011, US-012, US-013, US-014, US-015

### EPIC-003 · approved · source: planning:EPIC-003

Deliver the patient side on mobile web: invite-link entry with no patient account, a 'Your health story' timeline, a roughly ten-minute symptom intake shown one question per screen with 'why we ask' explanations, and a plain-language visit-prep summary shareable to a clinician by link or QR code.

Goal: an account-free patient experience that turns a fragmented history into a readable story and a usable visit preparation.

Stories: US-016, US-017, US-018, US-019, US-020 (5 stories, 24 points). Roles: frontend-agent for US-016, US-017, US-018 and US-020; backend-agent for US-019.
Task breakdown present in the plan for US-018: intake question set configuration and intake_answers persistence (backend-agent); next-question and answer-submission portal endpoints with resume (backend-agent); one-question-per-screen mobile intake flow (frontend-agent); wiring completed answers into the engine as 'You told us' evidence (backend-agent).

Assumptions carried into this epic (as stated in the input):
- Mobile web inside one responsive application, not a native iOS/Android app.
- The patient reaches it through an unguessable invite link and never creates an account.
- In the demo the patient picks a synthetic persona; no live health-portal or insurer connections.
- Sharing is by link and QR only; no email or SMS notifications.
- Plain-language prose is template-generated from engine output, with an optional Anthropic Claude fluency pass requiring an API key configured as <your-anthropic-api-key>; the pass never sets tiers or selects evidence.
- The FDA non-device CDS boundary means the patient side never shows a risk score and never names a likely disease.

**Related:** US-016, US-017, US-018, US-019, US-020

### EPIC-004 · approved · source: planning:EPIC-004

Build the clinician entry point: a worklist of patients sorted by status, each row carrying a one-line reason for the status and how much history is reachable, with case access from the worklist or from a patient's shared link.

Goal: triage without opening every chart, and a single case-open path from either the worklist or a shared link.

Depth note from the input: this epic is part of the centrepiece of the release and is built to the highest depth alongside the case summary.

Stories: US-021, US-022, US-023 (3 stories, 10 points). Roles: frontend-agent for US-021 and US-023; backend-agent for US-022. No task breakdown was supplied for this epic.

No epic-level assumptions were recorded in the input for EPIC-004.

**Related:** US-021, US-022, US-023

### EPIC-005 · approved · source: planning:EPIC-005

Build the one-page clinician case summary — the centrepiece of the release — readable in under two minutes and covering tier, evidence for and against, conflicting labels, ASAS/SPARTAN criteria met and missing, named alternatives, a suggested workup with reasoning, and one-click drill-down to source records.

Goal: a single page that says 'consider axSpA and here is why'.

Stated boundary from the input: the summary never states a diagnosis and never recommends treatment, ordering, scheduling or billing.

Stories: US-024, US-025, US-026, US-027, US-028, US-029 (6 stories, 21 points). Roles: frontend-agent for US-024, US-025, US-026, US-027 and US-029; backend-agent for US-028. No task breakdown was supplied for this epic.

No epic-level assumptions were recorded in the input for EPIC-005.

**Related:** US-024, US-025, US-026, US-027, US-028, US-029

### EPIC-006 · approved · source: planning:EPIC-006

Close the clinician loop: capture the clinician decision (agree, disagree, need more info) with a reason, capture the post-workup outcome so a negative workup lowers the tier and produces a calm patient update, and export a referral packet so a rheumatologist starts from the evidence.

Goal: decision capture, outcome capture with tier adjustment, and a self-contained referral export.

Stories: US-030, US-031, US-032, US-033 (4 stories, 13 points). Roles: backend-agent for US-030, US-031 and US-033; frontend-agent for US-032. No task breakdown was supplied for this epic.

Assumptions carried into this epic (as stated in the input):
- The referral packet is a server-rendered PDF.
- The post-workup patient update is delivered through the patient's existing invite link, not by push notification, email or SMS.
- Captured decisions are stored as feedback for later engine tuning; no automated retraining happens in this release.

**Related:** US-030, US-031, US-032, US-033

### EPIC-007 · approved · source: planning:EPIC-007

Build the demo and measurement surfaces: an odyssey replay showing 'what happened' against 'what would have happened' with lead time and the facts nobody connected, and an internal evaluation view that runs the engine across the labelled cohort with the PRD metrics, a confusion matrix and a threshold control.

Goal: make the shortened odyssey visible to a demo audience and make condition-pack changes measurable internally.

Depth note from the input: built to a working but lighter standard than the clinician case summary.

Stories: US-034 (frontend-agent, 5 points) and US-035 (backend-agent, 8 points) — 2 stories, 13 points.
Task breakdown present in the plan for US-035: RQ worker and Redis job wiring for cohort evaluation runs (devops-agent); cohort metric computation at a given threshold (backend-agent); confusion matrix with per-cell patient listing (backend-agent); evaluation screen with threshold control and synthetic-data labelling (frontend-agent).

Assumptions carried into this epic (as stated in the input):
- The evaluation view is internal-facing and deliberately built to a lighter standard.
- Results come from synthetic data and demonstrate mechanical behaviour, not clinical accuracy.

**Related:** US-034, US-035

### EPIC-008 · approved · source: planning:EPIC-008

Provide email-and-password sign-in over pre-seeded demo accounts with two roles (clinician, demo viewer), session handling, and the unguessable tokenised links used for the patient side and case sharing. There is no patient account and no self-registration.

Goal: role-separated access for the demo plus account-free but non-guessable patient/share entry points.

Stories: US-036, US-037, US-038, US-039 (4 stories, 14 points, all assigned to security-agent). No task breakdown was supplied for this epic.

Assumptions carried into this epic (as stated in the input):
- No SSO and no SMART on FHIR EHR launch.
- Accounts are seeded for the demo, with each seeded password set at first sign-in using a placeholder such as <set-at-first-login>; no real-looking credential is ever written into the dataset, documentation or seed files.
- This is a proof of concept on synthetic data, so SOC 2 / HITRUST certification and production security hardening are out of scope.

**Related:** US-036, US-037, US-038, US-039

### EPIC-009 · approved · source: planning:EPIC-009

Cover what the team needs to stand the proof of concept up and present it: dataset-loading documentation, a demo runbook walking the seven acceptance journeys, configuration of the optional narrative fluency pass, and confirmation of proof-of-concept scale and performance targets.

Goal: a repeatable setup and a demo that lands the same way every time.

Stories: US-040 (devops-agent, 2 points), US-041 (qa-agent, 3 points), US-042 (integration-agent, 3 points), US-043 (qa-agent, 3 points) — 4 stories, 11 points. No task breakdown was supplied for this epic.

Assumptions carried into this epic (as stated in the input):
- Scale is a few thousand synthetic patients and under 20 concurrent users.
- The build targets the shortest path to a credible end-to-end demo, as no hard external deadline was given.
- The discovery intake's 'Energy & Utilities' tag is treated as a mis-selection: no energy-sector regulation, meter-data handling or operational-technology segregation requirement is applied. This conflicts with the discovery intake's recorded industry tag and is explicitly flagged in the input for a human to confirm or correct.
- There are no payments, pricing or billing of any kind in this product.

Configuration values referenced by this epic are documented as placeholders only, e.g. <database-password> and <your-anthropic-api-key>.

**Related:** US-040, US-041, US-042, US-043

### SPRINT-1 · draft · source: plan:SPRINT-1

Sprint 1 of a nine-sprint generated plan (version 1). Goal: signed-in roles, revocable links and synthetic FHIR bundles loading into Postgres. Capacity 20.

Goal (verbatim): 'Signed-in roles, revocable links and synthetic FHIR bundles loading into Postgres'. Capacity: 20.

The plan input lists sprints and backlog items as separate lists and does not assign backlog items to sprints, so no story-to-sprint allocation is documented here. The related_ids above reflect only the epics the goal wording refers to (access/roles/links and FHIR ingestion); they are not a committed sprint backlog.

Plan status: generated, version 1 — not recorded as approved in the input.

**Related:** EPIC-008, EPIC-001

### SPRINT-2 · draft · source: plan:SPRINT-2

Sprint 2 of the generated v1 plan. Goal: claims loaded, one merged provenance-tagged timeline, and the condition pack driving the engine from a file. Capacity 20.

Goal (verbatim): 'Claims loaded, one merged provenance-tagged timeline, and the condition pack driving the engine from a file'. Capacity: 20.

No item-to-sprint assignment is present in the plan input; related_ids reflect the epics named by the goal wording only.

**Related:** EPIC-001, EPIC-002

### SPRINT-3 · draft · source: plan:SPRINT-3

Sprint 3 of the generated v1 plan. Goal: signal detection across records, claims and intake, imaging phrase extraction, gaps visible, every flag linked to its source. Capacity 20.

Goal (verbatim): 'Signal detection across records, claims and intake, imaging phrase extraction, gaps visible, every flag linked to its source'. Capacity: 20.

No item-to-sprint assignment is present in the plan input; related_ids reflect the epics named by the goal wording only.

**Related:** EPIC-002, EPIC-001

### SPRINT-4 · draft · source: plan:SPRINT-4

Sprint 4 of the generated v1 plan. Goal: ASAS/SPARTAN criteria, 'Insufficient history' as its own tier, point-in-time replay and look-alike counter-evidence. Capacity 20.

Goal (verbatim): 'ASAS/SPARTAN criteria, Insufficient history as its own tier, point-in-time replay and look-alike counter-evidence'. Capacity: 20.

No item-to-sprint assignment is present in the plan input; related_ids reflect the epic named by the goal wording only.

**Related:** EPIC-002

### SPRINT-5 · draft · source: plan:SPRINT-5

Sprint 5 of the generated v1 plan. Goal: clinician worklist with reason and reachable history, the one-page case summary top card, and the 60-second ingest-to-summary path proven. Capacity 20.

Goal (verbatim): 'Clinician worklist with reason and reachable history, the one-page case summary top card, and the 60-second ingest-to-summary path proven'. Capacity: 20.

No item-to-sprint assignment is present in the plan input; related_ids reflect the epics named by the goal wording only.

**Related:** EPIC-004, EPIC-005, EPIC-001

### SPRINT-6 · draft · source: plan:SPRINT-6

Sprint 6 of the generated v1 plan. Goal: the full case summary — evidence against, criteria, alternatives, suggested workup, one-click drill-down and decision capture. Capacity 20.

Goal (verbatim): 'The full case summary: evidence against, criteria, alternatives, suggested workup, one-click drill-down and decision capture'. Capacity: 20.

No item-to-sprint assignment is present in the plan input; related_ids reflect the epics named by the goal wording only.

**Related:** EPIC-005, EPIC-006

### SPRINT-7 · draft · source: plan:SPRINT-7

Sprint 7 of the generated v1 plan. Goal: patient mobile web — invite-link entry, the health story and the ten-minute symptom intake, with the fluency pass switchable. Capacity 20.

Goal (verbatim): 'Patient mobile web: invite-link entry, the health story and the ten-minute symptom intake, with the fluency pass switchable'. Capacity: 20.

No item-to-sprint assignment is present in the plan input; related_ids reflect the epics named by the goal wording only.

**Related:** EPIC-003, EPIC-009

### SPRINT-8 · draft · source: plan:SPRINT-8

Sprint 8 of the generated v1 plan. Goal: visit prep, sharing by link and QR, post-workup outcome with a calm patient update, referral packet PDF and setup documentation. Capacity 20.

Goal (verbatim): 'Visit prep, sharing by link and QR, post-workup outcome with a calm patient update, referral packet PDF and setup documentation'. Capacity: 20.

No item-to-sprint assignment is present in the plan input; related_ids reflect the epics named by the goal wording only.

**Related:** EPIC-003, EPIC-006, EPIC-009

### SPRINT-9 · draft · source: plan:SPRINT-9

Sprint 9 of the generated v1 plan. Goal: odyssey replay, the background cohort evaluation view, the demo runbook and confirmed proof-of-concept scale. Capacity 20.

Goal (verbatim): 'Odyssey replay, the background cohort evaluation view, the demo runbook and confirmed PoC scale'. Capacity: 20.

No item-to-sprint assignment is present in the plan input; related_ids reflect the epics named by the goal wording only.

Plan-level arithmetic for context: the backlog carries 170 story points across 43 stories, against a stated total capacity of 180 (nine sprints at 20). Epic items and task items are unpointed in the plan.

**Related:** EPIC-007, EPIC-009
<!-- sdlc:auto:end narrative -->
