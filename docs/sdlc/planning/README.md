# Planning

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
### EPIC-001 · approved · source: planning:EPIC-001

Load the pre-existing labelled synthetic dataset (FHIR R4 bundles and claims, v0.1 test split, six hero personas synth-hero-01..06 plus the look-alike cohort) and merge each patient's records, claims and intake answers into one chronological timeline. Provenance tags and visible gaps are the point: missing history must look missing.

Assumptions carried into this epic:
- The dataset already exists as files; no synthetic data generator is built.
- No live EHR, health-portal or insurer connections — loading is from supplied files only.
- Storage is PostgreSQL with JSONB for bundles and claims, hosted in a US region.
- The discovery intake tagged this project Energy & Utilities but the product is digital health, so no energy-sector rules (NERC CIP, IEC 62443, meter data) are applied — to be corrected if the tag was deliberate.
- All data is synthetic, so there is no PHI and no IRB obligation.
Stories in scope: US-001, US-002, US-003, US-004, US-005, US-006.

**Related:** US-001, US-002, US-003, US-004, US-005, US-006, REQ-FEAT-002, REQ-FEAT-003

### EPIC-002 · approved · source: planning:EPIC-002

Build a generic scoring engine driven by a declarative axSpA condition pack encoding ASAS/SPARTAN referral logic and the signal map, combined with imported boosted-tree scores. Scoring is point-in-time so a history can be replayed, every flag links to its source, and Insufficient history is a distinct tier never rendered as Low.

Pack content: ICD-10 back-pain, uveitis, psoriasis, IBD and enthesitis codes; NSAID fills; CRP/ESR and HLA-B27 LOINCs; care-seeking patterns; intake answers.
Assumptions carried into this epic:
- The condition pack is a configuration file (code sets, signal definitions, weights, tier thresholds, counter-evidence and look-alike rules, workup text) edited as a file — no in-app visual rule builder.
- Boosted-tree scores are supplied with the dataset; no model training happens in the application.
- Radiology 'NLP' is deterministic phrase and keyword matching over synthetic report text, not a trained model.
- The codes in the pack are starting points that still need a clinical informaticist's review before tuning.
- axSpA is the only condition in scope — no second pack and no broader differential.
Stories in scope: US-007 through US-015.

**Related:** US-007, US-008, US-009, US-010, US-011, US-012, US-013, US-014, US-015, REQ-FEAT-005

### EPIC-003 · approved · source: planning:EPIC-003

Deliver the patient side on mobile web: an invite-link entry point with no patient account, a 'Your health story' timeline, a roughly 10-minute symptom intake one question per screen with a why we ask explanation, and a plain-language visit-prep summary shareable to a clinician by link or QR code.

Assumptions carried into this epic:
- Mobile web inside one responsive application, not a native iOS/Android app.
- The patient reaches it through an unguessable invite link and never creates an account.
- In the demo the patient picks a synthetic persona; there are no live health-portal or insurer connections.
- Sharing is by link and QR only, with no email or SMS notifications.
- Plain-language prose is template-generated from engine output, with an optional Anthropic Claude pass for fluency requiring ANTHROPIC_API_KEY (set as <your-anthropic-api-key>) that never sets tiers or selects evidence.
- The FDA non-device CDS boundary means the patient side never shows a risk score and never names a likely disease.
Stories in scope: US-016 through US-020.

**Related:** US-016, US-017, US-018, US-019, US-020, REQ-FEAT-004

### EPIC-004 · approved · source: planning:EPIC-004

Build the clinician entry point: a worklist of patients sorted by status, each row carrying the one-line reason and how much history is reachable, plus opening a case from the worklist or from a patient's shared link.

- Described as part of the centrepiece of the release, built to the highest depth alongside the case summary.
- No separate assumption list was supplied for this epic.
Stories in scope: US-021, US-022, US-023.

**Related:** US-021, US-022, US-023, REQ-FEAT-006

### EPIC-005 · approved · source: planning:EPIC-005

Deliver the centrepiece one-page case summary readable in under 2 minutes: risk tier, top evidence for, evidence against, conflicting labels, ASAS/SPARTAN criteria met and missing, named alternatives, suggested workup with reasoning, and one-click drill-down from any flag to its source record.

- The summary states 'consider axSpA and here is why'; it never states a diagnosis and never recommends treatment, ordering, scheduling or billing.
- No separate assumption list was supplied for this epic.
Stories in scope: US-024 through US-029.

**Related:** US-024, US-025, US-026, US-027, US-028, US-029, REQ-FEAT-007

### EPIC-006 · approved · source: planning:EPIC-006

Close the loop on the clinician side: capture the decision (agree, disagree, need more info) with a reason, capture the post-workup outcome so a negative workup lowers the tier and produces a plain, non-alarming patient update, and export a referral packet for the rheumatologist.

Assumptions carried into this epic:
- The referral packet is a server-rendered PDF.
- The post-workup patient update is delivered through the patient's existing invite link, not by push notification, email or SMS.
- Captured decisions are stored as feedback for later engine tuning; no automated retraining happens in this release.
Stories in scope: US-030, US-031, US-032, US-033.

**Related:** US-030, US-031, US-032, US-033, REQ-FEAT-007

### EPIC-007 · approved · source: planning:EPIC-007

Build the demo and measurement surfaces: an odyssey replay showing 'what happened' against 'what would have happened' with the lead time and the facts nobody connected, and an internal evaluation view that runs the engine across the labelled cohort with a confusion matrix and a threshold control.

Assumptions carried into this epic:
- The evaluation view is internal-facing and deliberately built to a lighter standard than the clinician case summary.
- Results come from synthetic data and demonstrate mechanical behaviour, not clinical accuracy.
Stories in scope: US-034, US-035.

**Related:** US-034, US-035, REQ-FEAT-008

### EPIC-008 · approved · source: planning:EPIC-008

Provide email and password sign-in over pre-seeded demo accounts with two roles — clinician and demo viewer — plus the unguessable tokenised links used for the patient side and case sharing. There is no patient account and no self-registration.

Assumptions carried into this epic:
- No SSO and no SMART on FHIR EHR launch.
- Accounts are seeded for the demo, with each seeded password set at first sign-in using a placeholder such as <set-at-first-login>; no real-looking credential is ever written into the dataset, documentation or seed files.
- This is a proof of concept running on synthetic data, so no SOC 2 / HITRUST certification or production security hardening is in scope.
Stories in scope: US-036, US-037, US-038, US-039.

**Related:** US-036, US-037, US-038, US-039, REQ-FEAT-001

### EPIC-009 · approved · source: planning:EPIC-009

Give the team what it needs to stand the proof of concept up and demo it: dataset-loading documentation, a runbook covering the acceptance journeys, configuration of the optional narrative fluency pass, and confirmation of proof-of-concept scale and performance targets.

Assumptions carried into this epic:
- Scale is a few thousand synthetic patients and under 20 concurrent users.
- The build targets the shortest path to a credible end-to-end demo as no hard external deadline was given.
- The discovery intake's 'Energy & Utilities' tag is treated as a mis-selection — no energy-sector regulation, meter-data handling or operational-technology segregation requirement is applied; this is flagged for the human to confirm or correct.
- There are no payments, pricing or billing of any kind in this product.
Stories in scope: US-040, US-041, US-042, US-043.

**Related:** US-040, US-041, US-042, US-043, REQ-FEAT-008
<!-- sdlc:auto:end narrative -->
