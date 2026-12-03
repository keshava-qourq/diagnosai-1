# Product Requirements

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
## Summary

### REQ-TECH-001 · approved · source: requirements:technology_stack

The product owner approved a fixed technology stack: FastAPI backend, AWS hosting, PostgreSQL 16 and a React 19 responsive web frontend. Designs must target exactly these; substitutions are not permitted.

- Backend: FastAPI 0.115. Changed from the Node API the analyst assumed (Node is not buildable on this platform; FastAPI is the closest fit and suits the product better). Rationale: the PoC is arithmetic and evidence — replaying the condition pack as-of every date in a history, importing boosted-tree scores, computing the evaluation view's confusion matrix, per-journey sensitivity and PPV re-weighted to 5% prevalence. Python is cheapest to write and easiest for a clinical informaticist to check. Also renders the referral PDF server-side.
- Cloud: AWS. US hosting requested; AWS offers US regions with signed agreements and an audit trail so a later SOC 2 / HITRUST conversation is not blocked by re-platforming (no certification work in this release). Cheap, small always-on environment reachable by a link for clinical advisors and investors, with managed Postgres.
- Database: PostgreSQL 16. Matches the assumption. FHIR R4 bundles and claims arrive as nested JSON and are stored whole in JSONB so every flag can point back at the untouched source item (the 100%-evidence-linked success metric); hot query fields (codes, dates, tiers, decisions, outcomes) sit in indexed columns so the worklist sorts fast and point-in-time replay can scan by date.
- Frontend: React 19. One responsive codebase for three audiences: phone-based one-question-per-screen intake, a dense clinician worklist/case summary readable in under two minutes, and the investor-facing odyssey replay. Supports one-click drill-down from a flag to its source record and matches the six drafted MVP screens without rework.
- Delivery scope: lightweight. Requirements version 1.

**Related:** REQ-SVC-001, REQ-SCOPE-001

### REQ-SVC-001 · approved · source: requirements:services

Three runtime services were approved and must appear in runtime needs: Anthropic (Claude) for optional wording polish, Amazon S3 for file storage, and Redis used as a background queue.

- AI provider: Anthropic (Claude) — SaaS, env ANTHROPIC_API_KEY. Used only for an optional fluency pass over template-generated prose (patient health story, visit-prep questions, clinician wording). It never sets a risk tier and never picks evidence; with no key configured the product runs entirely on templates.
- File storage: Amazon S3 — SaaS, env AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_REGION, S3_BUCKET. Holds ingested synthetic FHIR bundles and claims files and the server-rendered referral-packet PDFs, so binaries stay out of the database and survive demo-environment restarts.
- Queue: Redis as a queue — container redis:7-alpine. The internal evaluation view replays the engine across the whole labelled cohort at a chosen threshold (minutes, not seconds); running it in the background keeps the screen responsive and stops a cohort run blocking the 60-second ingest-to-summary demo.
- API keys/config the app needs: ANTHROPIC_API_KEY, AWS_ACCESS_KEY_ID, AWS_REGION, AWS_SECRET_ACCESS_KEY, REDIS_URL, S3_BUCKET. All values are to be written as placeholders such as <your-anthropic-api-key> and <database-password>.

**Related:** REQ-TECH-001

### REQ-SCOPE-001 · approved · source: requirements:scope

Scope is an axSpA-only proof of concept running on a supplied labelled synthetic dataset. A long out-of-scope list keeps data generation, model training, live integrations, clinical actions and security certification out of this release.

In scope:
- Synthetic FHIR R4 bundle and claims ingestion; loads existing labelled dataset files (no generator built).
- Merged timeline with items tagged Record, Insurance claim or You told us; visible gaps and unreachable-history markers.
- axSpA condition pack encoding ASAS/SPARTAN logic and the signal map, edited as a config file (no in-app rule builder).
- 'Insufficient history' as a distinct tier, never shown as Low.
- Imported per-patient boosted-tree scores combined with the rules result (scores supplied with the dataset; no training in the app).
- Point-in-time scoring as of a chosen date.
- Worklist sorted by status with a one-line reason and reachable history.
- One-page case summary: risk tier, top evidence for, evidence against, conflicting labels already in the record, ASAS/SPARTAN criteria met and missing, named alternatives such as osteitis condensans ilii, suggested workup with reasoning.
- One-click drill-down from any flag to its source record; radiology phrase extraction linked to the quoted sentence (keyword/phrase matching, not a trained NLP model).
- Clinician sign-in over seeded demo accounts (email and password only).
- Demo runbook and dataset-loading documentation.
- PoC scale: a few thousand patients, under 20 concurrent users.

Out of scope — do not design or build:
- Synthetic patient data generator.
- Machine-learning model training inside the application.
- Native iOS/Android patient app.
- Live EHR, health-portal and insurer connections (patient-authorised data import).
- Test ordering, e-prescribing, scheduling and billing.
- Payments, subscriptions and billing of any kind.
- SOC 2 / HITRUST certification and production security hardening.
- Conditions other than axSpA (lupus, endometriosis) and any broader differential diagnosis.

Industry-tag note (for human confirmation, not legal advice): the discovery intake tagged this project Energy & Utilities, whose domain skill would normally require tracing critical-infrastructure security rules (NERC CIP, NIS2), IEC 62443 / IEC 61850 and smart-metering standards, energy-regulator reporting, meter/consumption-data protection, grid-topology sensitivity and operational-technology segregation. The approved requirements state the product is digital health, so none of these have been applied and no meter-data, SCADA, outage-management or regulator-reporting requirement exists. Confirm or correct the industry tag.

**Related:** REQ-TECH-001, REQ-SVC-001, NFR-028

### REQ-FEAT-001 · approved · source: requirements:functional:Sign-in & access

Access is by email and password on pre-seeded accounts with two roles. Role boundaries decide which views a signed-in user reaches, and tokenised patient invite and case-share links can be issued and revoked.

- Sign in and sign out of a seeded account: email and password on accounts created in advance; no self-registration, and the sign-in screen explains that accounts are provisioned by the team. An account still holding its placeholder password must set a new one before any patient data is shown. The signed-in user's role is visible in the interface. Signing out returns to the sign-in screen.
- See only what your role allows: clinician accounts reach the worklist, case summaries, decision and outcome capture and the referral packet export. Demo-viewer accounts reach the odyssey replay and are offered the views their role permits instead of clinical cases.
- Issue and revoke patient and share links: the team issues an invite link for a patient to open their own health story; a patient can produce a share link plus matching QR code for their prepared case. Any link can be revoked or left to expire, after which opening it shows a message that the link is no longer valid.

**Related:** NFR-005, NFR-006, NFR-007, NFR-008, NFR-025

### REQ-FEAT-002 · approved · source: requirements:functional:Loading the data

A demo operator loads supplied synthetic FHIR R4 bundles and claims files. Loads are resilient to bad resources, idempotent on re-load, and every load writes a log of what was stored, what failed and how long it took.

- Load synthetic record bundles: every Patient, Encounter, Condition, Observation, MedicationRequest, Procedure, report and document resource is stored against the right patient with a count reported per type. Unused resource types or resources failing structural checks are listed with their identifier and the reason while the rest of the file still loads. Loading the same file again replaces the content rather than duplicating it.
- Load synthetic claims: each claim line is stored with its service date, diagnosis and procedure codes, place or type of service and payer-identified provider, linked to the same patient as the bundle. A claims file whose patient identifier matches no loaded patient is reported as an error and is never attached to another patient.
- Report what each load did: every load writes a log showing what was stored, what failed and elapsed time, including the measured time from starting ingest to a fully rendered case summary. A full-cohort load reports total patients loaded, total failures and elapsed time.

**Related:** NFR-001, NFR-004, NFR-010

### REQ-FEAT-003 · approved · source: requirements:functional:The merged timeline

Records, claims and intake answers are merged into one chronological timeline. Every item carries a source tag that links through to its underlying data, and missing history is drawn explicitly rather than left blank.

- One chronological timeline: all three sources merged in date order, each item showing date, short description and origin. A clinical encounter and a claim line describing the same service on the same date for the same provider appear as one item. Filtering by category (back pain, eye, medication, laboratory, imaging) shows the number of hidden items.
- Source tag on every item: each item tagged Record, Insurance claim or You told us; an item backed by both a record and a claim carries both tags. Every tag links through to the underlying resource, claim line or intake question and answer.
- Gaps and unreachable history shown: the period before the first reachable record is an explicit band of history that cannot be reached; any continuous gap of twelve months or more is marked with start date, end date and duration. Care the patient reports but that appears in no record or claim is tagged You told us and annotated as not present in records or claims. The header states the earliest reachable date, the total span and which of records, claims and intake are present.

**Related:** NFR-013, REQ-FEAT-002

### REQ-FEAT-004 · approved · source: requirements:functional:Patient health story

The patient side is reached from an invite link with no account: a plain-language health story, a one-question-per-screen symptom intake, a visit-prep summary, link/QR sharing with a clinician, and a calm update after a negative workup.

- Open the patient side from an invite link: no sign-in and no account; the link gives access to that patient only. In demo mode an operator can pick one of the six hero personas and produce a valid invite link for it.
- Read my health story: records, claims and answers in date order with plain-language descriptions and a source tag on each item; gaps worded as records we could not reach for this period. Summary lines (for example the number of back-pain visits across providers) expand to the individual dated items behind them.
- Complete the symptom intake: exactly one question per screen with a why we ask explanation and a progress indicator, covering morning stiffness duration, night pain, improvement with exercise or rest, alternating buttock pain, response to anti-inflammatory medicines, family history and a body map of affected areas. 'I'm not sure' is treated as unknown rather than as a no. The patient can close the browser and resume at the next unanswered question; completed answers become You told us evidence for the engine.
- Get a visit-prep summary: after intake, a plain-language account of the history, patterns worth raising with the dates behind each, and suggested questions to ask the clinician.
- Share the case by link or QR: from the visit-prep screen the patient produces a tokenised share link and a scannable QR code for the same link, which opens the clinician case summary for a signed-in clinician. The patient can revoke the share, after which the link shows no data and states it is no longer valid.
- See a calm update after a negative workup: when a clinician records a negative workup outcome, the patient sees an update through their existing invite link naming in plain language which tests were done, what they ruled out and what to do if symptoms change.

**Related:** NFR-011, NFR-016, NFR-018, NFR-026, REQ-FEAT-003

### REQ-FEAT-005 · approved · source: requirements:functional:Risk engine

A generic engine driven by one declarative axSpA condition pack detects signals across records, claims and intake, evaluates ASAS/SPARTAN criteria, extracts quoted radiology phrases, combines imported model scores, scores as of any date, and links every flag to its source.

- Condition pack configuration file: code sets, signal definitions, weights, tier thresholds, counter-evidence and look-alike rules and workup text all live in one declarative file that the engine loads and can reload. A pack with an unknown field, a missing required field or an out-of-range threshold is rejected with a message naming the offending field and line while the previously loaded pack stays in force. The loaded pack's name and version are shown on the case summary.
- Detect signals across all sources: chronic back pain starting before forty-five across more than one provider; uveitis, psoriasis, bowel disease and enthesitis-type codes; repeat anti-inflammatory fills together with the patient's rating; inflammatory marker and HLA-B27 results with value, units, reference range and date; care-seeking patterns across provider types; and each answered intake item. Every detected signal lists the contributing items and dates.
- Evaluate ASAS and SPARTAN criteria: states which published referral criteria are met, with the dates and items satisfying the entry criterion, and marks each additional flag met, not met or unknown. The points system is scored item by item with the total and whether the configured referral threshold is reached. A criterion that cannot be evaluated because data is absent is marked unknown, never not met.
- Extract imaging phrases with the quoted sentence: configured phrases are matched against synthetic radiology report text, creating a finding per match showing the verbatim sentence, report date and modality. Selecting a finding opens the full report with the matched sentence highlighted. A report with no configured phrase produces no findings but still appears on the timeline as an imaging item.
- Combine imported model scores: pre-computed per-patient scores supplied with the dataset are loaded against their patient with model name and version recorded; patients with no supplied score are listed. The case summary shows the rules contribution, the imported score and the combination rule from the pack that produced the final tier; with no score, the tier comes from the rules alone and the summary says so.
- Show Insufficient history as its own tier: a patient whose reachable history falls below the pack's sufficiency threshold is returned at Insufficient history, with no Low, Moderate or High tier displayed anywhere, plus a what we need list naming the specific missing inputs. A displayed Low tier is accompanied by wording that the absence of a flag is not a negative finding.
- Score a patient as of any date: scoring uses only records, claims and answers dated on or before the chosen date, and the result states that date. A replay across the whole history returns the earliest date each tier would first have been reached with the evidence present then, and reports lead time against the simulated diagnosis date.
- Link every flag to its source: every evidence item carries a reference to at least one source item (record resource, claim line, intake answer or quoted report sentence) with its date. A completeness check reports the percentage of evidence items with a resolvable source link and lists any failures.
- Counter-evidence and look-alike rules: configured rules pull the tier down and name the alternative pattern that better explains the picture; the summary states which rule fired, the triggering evidence and the tier adjustment it caused.

**Related:** NFR-013, NFR-017, NFR-020, NFR-021, NFR-022

### REQ-FEAT-006 · approved · source: requirements:functional:Clinician worklist

Clinicians triage from a worklist ordered by status, where each row carries a one-line reason, the reachable history span and intake completeness, and opens the full case summary.

- Worklist sorted by status: patients ordered High first, then Moderate, then Insufficient history, then Low, with the ordering rule visible on screen. Filter by status or search by patient name or identifier with the matching count shown. Each row shows the current tier and the date the patient was last scored.
- Reason and reachable history on each row: a single sentence naming the top contributing signals behind the status, the reachable history span and whether the symptom intake is complete. A row at Insufficient history says the history is too short to score and shows the reachable span, and never shows the word Low.
- Open a case from the worklist or a link: selecting a row opens the full case summary; a signed-in clinician opening a valid patient share link sees the same case summary content including the timeline, labs and imaging.

**Related:** NFR-002, NFR-017, REQ-FEAT-005

### REQ-FEAT-007 · approved · source: requirements:functional:Case summary & decisions

The one-page case summary presents the tier with evidence for and against, conflicting labels, criteria status, named alternatives and a reasoned workup, with one-click drill-down to sources. Clinicians record decisions and post-workup outcomes and export a referral packet PDF.

- Tier and top evidence in one card: risk tier, as-of date, condition pack version and up to five top evidence items each with date and source tag. The page states a consideration rather than a diagnosis and contains no treatment recommendation, prescription, test order, appointment or billing action.
- Evidence against and conflicting labels: an evidence-against section is always shown, stating explicitly when no counter-evidence was found rather than hiding it, and lists existing labels in the record that conflict with the flag with their dates and a plain explanation of why they may not fit. Each item opens its source record, claim line, intake answer or quoted sentence.
- Criteria met, not met or unknown: each referral criterion and points item is listed with the evidence or the missing data named; unknown items say what would resolve them; the points total shows every contributing item with its points and the configured referral threshold.
- Named alternative diagnoses: where a look-alike pattern fits better it is named with supporting items and a suggested next step, presented as a pattern to consider rather than a diagnosis; no alternative beyond axSpA and its configured look-alikes is offered.
- Suggested workup with reasoning: for Moderate or High patients, each suggested test or referral carries a one-line reason referring to that patient's own evidence or to the criterion it would resolve; a test already performed is shown as already done with its date and result instead of being suggested again. Items are suggestions only, with no way to order, prescribe, schedule or bill. A patient at Insufficient history gets a what we need list in place of a workup.
- One-click drill-down to the source: any evidence item, criterion result or extracted imaging finding opens its underlying record resource, claim line, intake answer or report text in a single interaction, showing date, source tag and raw values; an imaging finding opens the report with the quoted sentence highlighted. Closing the panel returns the clinician to the same position on the summary.
- Record a decision on a case: agree, disagree or need more info with a free-text reason, required for disagree and need more info. Stored with clinician identity, timestamp, tier shown and condition pack version. Reopening a case shows the prior decision, reason, author and date; new decisions do not overwrite history; the whole set can be exported in a machine-readable file.
- Record a post-workup outcome: results of a workup carried out outside the tool. A negative outcome lowers the tier per the pack's outcome rules with the reason workup negative, the previous tier is kept in history and the worklist row reflects the revised status. Positive or equivocal outcomes are stored and displayed, with the tier adjusted only where the pack defines a rule and that rule named.
- Export a referral packet: a server-rendered PDF containing tier, evidence for and against, conflicting labels, criteria met and missing, named alternatives, suggested workup with reasoning, the relevant timeline, labs and imaging findings and any recorded decision. Each evidence item is printed with its date and source tag; the packet shows the condition pack version, the generation date and a visible marker that the content is synthetic proof-of-concept data.

**Related:** NFR-012, NFR-013, NFR-015, NFR-022, REQ-FEAT-005

### REQ-FEAT-008 · approved · source: requirements:functional:Demo & evaluation tools

Demo and measurement surfaces: a side-by-side odyssey replay for a persona, an internal cohort evaluation view with a threshold control, setup and runbook documentation, and a configuration switch for the optional wording polish.

- Odyssey replay for a persona: a demo viewer watches a side-by-side replay of the patient's actual timeline up to their simulated diagnosis date against the date each tier would first have fired with the evidence present then. The replay states lead time in years and months and lists the facts nobody connected, each linked to its source item.
- Cohort evaluation view: an internal view runs the engine across the labelled cohort and reports median lead time at the operating threshold, per-journey sensitivity, false-High rate per look-alike type, predictive value re-weighted to five per cent prevalence, Insufficient history coverage and evidence-link completeness, with a confusion matrix whose patient counts can be listed. Moving the threshold control recomputes every figure and the threshold in force is shown with each one.
- Setup documentation and demo runbook: written instructions take an engineer from an empty environment to the six hero personas and the look-alike cohort loaded, scored and visible in the worklist with no undocumented step, showing every secret as a placeholder and describing the error and corrective action for a missing or malformed file. A runbook holds one section per acceptance journey stating the persona, the clicks to perform and the result to expect, plus how to reset the environment including clearing recorded decisions and outcomes.
- Switch the wording polish on or off: an optional wording-polish pass over template-generated prose is turned on or off by configuration. With it off, or with no key configured, the template text is used in full with all sections complete and no error. With it on, the tier, evidence items, criteria results, named alternatives and workup items are identical to the template output and only the surrounding wording differs; a failure or timeout falls back to the template text and records the failure in the application log.

**Related:** NFR-003, NFR-019, NFR-023, NFR-027, REQ-SVC-001

### NFR-001 · approved · source: requirements:NFR-001

Performance: for a single synthetic patient at typical dataset file size, ingest through to a fully rendered clinician case summary must complete in under 60 seconds.

- Category: performance.
- Measured elapsed time is recorded in the load log.
- Target: under 60 seconds per patient, ingest to fully rendered summary.

**Related:** REQ-FEAT-002

### NFR-002 · approved · source: requirements:NFR-002

Performance: with a few thousand synthetic patients loaded and up to 20 concurrent users, the worklist and case summary each render within a few seconds and without errors.

- Category: performance.
- Target: worklist and case summary render within a few seconds at up to 20 concurrent users.

**Related:** REQ-FEAT-006, REQ-FEAT-007

### NFR-003 · approved · source: requirements:NFR-003

Performance: a full-cohort evaluation run takes minutes rather than seconds, so it runs in the background.

- Category: performance.
- Must not block the screen the engineer is using.
- Must not hold up a live ingest-to-summary demo.

**Related:** REQ-FEAT-008, REQ-SVC-001, NFR-001

### NFR-004 · approved · source: requirements:NFR-004

Scalability: the system is sized for proof-of-concept use only — a few thousand synthetic patients and fewer than 20 concurrent users. No larger scale is designed for.

- Category: scalability.
- Includes a full-cohort load completing without error at that size.
- Target: a few thousand patients; under 20 concurrent users.

**Related:** REQ-SCOPE-001

### NFR-005 · approved · source: requirements:NFR-005

Security: sessions end on sign-out, expire after a configured inactivity period, and stop working when an administrator deactivates the account.

- Category: security.
- Signing out ends the session immediately so no later request using it returns data.
- An idle session expires after the configured inactivity period and the user must sign in again.
- A deactivated account's existing sessions stop working and the account can no longer sign in.

**Related:** REQ-FEAT-001

### NFR-006 · approved · source: requirements:NFR-006

Security: passwords are stored only as salted hashes, failed sign-in reveals nothing about whether an email exists, and placeholder passwords must be changed before patient data is shown.

- Category: security.
- Passwords cannot be read back from storage, logs or exports.
- A failed sign-in says only that access is refused.
- A seeded account still holding its placeholder password, e.g. <set-at-first-login>, must set a new one before any patient data is shown.

**Related:** REQ-FEAT-001, NFR-009

### NFR-007 · approved · source: requirements:NFR-007

Security: role boundaries hold even when a view address is typed directly; clinician views and the internal evaluation view are refused to demo-viewer accounts and return no data.

- Category: security.
- A clinician view requested by a demo-viewer account is refused and returns no data from that view, including on direct address entry.
- The internal evaluation view is refused to demo-viewer accounts.

**Related:** REQ-FEAT-001, REQ-FEAT-008

### NFR-008 · approved · source: requirements:NFR-008

Security: invite and share link tokens are high-entropy random values, scoped to one patient, and stop returning data once revoked or expired.

- Category: security.
- Tokens are not derived from the patient identifier, name or any sequence.
- Altering a single character returns no patient data.
- A link reaches only the patient it was issued for.
- Revoking a link or letting its expiry pass stops it returning data.

**Related:** REQ-FEAT-001, REQ-FEAT-004

### NFR-009 · approved · source: requirements:NFR-009

Security: no real-looking credentials appear anywhere. Every secret, password and connection value in documentation, seed files and the dataset is written as a placeholder in angle brackets.

- Category: security.
- Placeholders such as <database-password> and <your-anthropic-api-key> are used throughout.
- No example value may resemble a real credential.

**Related:** REQ-FEAT-008, NFR-006

### NFR-010 · approved · source: requirements:NFR-010

Privacy: the product runs entirely on synthetic data with no real patient identifiers, so no protected health information is involved, and every surface is labelled as synthetic demonstration data.

- Category: privacy.
- Applies to every screen, every link-reached page and every export.

**Related:** REQ-SCOPE-001

### NFR-011 · approved · source: requirements:NFR-011

Compliance: patient-facing content never shows a risk score or tier and never states that the patient likely has a named disease, keeping the product inside the non-device clinical decision support boundary.

- Category: compliance.
- Applies to the health story, the visit-prep summary and the post-workup update.
- Holds for all six hero personas.

**Related:** REQ-FEAT-004

### NFR-012 · approved · source: requirements:NFR-012

Compliance: the clinician case summary and referral packet state a consideration with its reasons and never a diagnosis; the product offers no clinical or financial action.

- Category: compliance.
- No way to recommend treatment, prescribe, order a test, schedule an appointment or bill.

**Related:** REQ-FEAT-007

### NFR-013 · approved · source: requirements:NFR-013

Compliance: every evidence item behind a flag must resolve to the source record, claim line, intake answer or quoted report sentence it came from, with no dead links.

- Category: compliance.
- Any failure is listed by the completeness check.
- Target: 100% of evidence items with a resolvable source link; no dead links.

**Related:** REQ-FEAT-005, REQ-FEAT-007

### NFR-014 · approved · source: requirements:NFR-014

Compliance: the system is hosted in a United States region and designed so a later security certification effort is not blocked, even though no certification work is done in this release.

- Category: compliance.
- Supports the approved AWS US-region hosting decision.

**Related:** REQ-TECH-001, NFR-024

### NFR-015 · approved · source: requirements:NFR-015

Usability: a clinician reading a case summary for the first time must reach the tier, evidence for, evidence against, criteria and suggested workup on one page.

- Category: usability.
- Target: under 2 minutes measured from opening to a decision-ready state.

**Related:** REQ-FEAT-007

### NFR-016 · approved · source: requirements:NFR-016

Usability: a representative patient answering at a normal pace must complete the symptom intake, from first question to submission, in under 10 minutes.

- Category: usability.
- Supported by one question per screen, a why we ask explanation and a progress indicator.
- Target: under 10 minutes from first question to submission.

**Related:** REQ-FEAT-004

### NFR-017 · approved · source: requirements:NFR-017

Usability: a thin record is never read as reassurance — every below-threshold patient is shown at Insufficient history and none at Low.

- Category: usability.
- The word Low must not appear for those patients anywhere, including on worklist rows.
- Target: 100% of below-threshold patients reported at Insufficient history, none at Low.

**Related:** REQ-FEAT-005, REQ-FEAT-006

### NFR-018 · approved · source: requirements:NFR-018

Compatibility: patient screens are mobile web inside the same responsive web application as the clinician screens and open on a phone browser without horizontal scrolling.

- Category: compatibility.
- One responsive web app serves patient, clinician and demo-viewer surfaces.

**Related:** REQ-TECH-001, REQ-FEAT-004

### NFR-019 · approved · source: requirements:NFR-019

Availability: the product must run fully on template-generated prose when the optional wording-polish pass is off or no key is configured, and must fall back to templates on failure or timeout.

- Category: availability.
- All sections complete with no error when the pass is disabled.
- An enabled call that fails or times out falls back to the template text and logs the failure.

**Related:** REQ-SVC-001, REQ-FEAT-008

### NFR-020 · approved · source: requirements:NFR-020

Maintainability: no axSpA code set, weight or threshold may be hard-coded outside the condition pack configuration file, so a second condition would be a new pack rather than new code.

- Category: maintainability.
- Demonstrable by changing a code in the pack and seeing the matched evidence change.

**Related:** REQ-FEAT-005

### NFR-021 · approved · source: requirements:NFR-021

Maintainability: scoring and extraction are repeatable — the same patient as of the same date yields the same tier, evidence set and criteria results, and the same report yields identical findings.

- Category: maintainability.
- Scoring the same patient as of the same date twice must produce identical results.
- Processing the same radiology report twice must produce the identical set of findings and quoted sentences.

**Related:** REQ-FEAT-005

### NFR-022 · approved · source: requirements:NFR-022

Maintainability: every result carries the condition pack version that produced it, and evaluation results additionally state the dataset version, so logic changes are traceable to results.

- Category: maintainability.
- Applies to the case summary, recorded decisions, the referral packet and evaluation results.

**Related:** REQ-FEAT-005, REQ-FEAT-007, REQ-FEAT-008

### NFR-023 · approved · source: requirements:NFR-023

Compliance: every evaluation result, on screen and when exported, is labelled as computed on synthetic data and notes that it demonstrates mechanical behaviour, not clinical accuracy.

- Category: compliance.
- Evaluation results are not a clinical claim.

**Related:** REQ-FEAT-008, NFR-010

### NFR-024 · approved · source: requirements:NFR-024

Compliance (accepted risk): no security certification work and no production security hardening are carried out for this proof of concept.

- Category: compliance; marked accepted risk.
- The team accepted this because the system runs only on synthetic data.
- The design is kept clear of anything that would block certification later.

**Related:** REQ-SCOPE-001, NFR-014

### NFR-025 · approved · source: requirements:NFR-025

Security (accepted risk): access is email and password sign-in over pre-seeded accounts only; single sign-on and EHR-launched sign-in are deliberately not built and no user can self-register.

- Category: security; marked accepted risk.

**Related:** REQ-FEAT-001

### NFR-026 · approved · source: requirements:NFR-026

Usability (accepted risk): the product sends no email, SMS or push notification; sharing is by link and QR code only.

- Category: usability; marked accepted risk.
- The post-workup patient update becomes visible through the patient's existing invite link.
- Consequence: a patient will not learn of an update unless they open their link.

**Related:** REQ-FEAT-004

### NFR-027 · approved · source: requirements:NFR-027

Usability (accepted risk): the internal evaluation view and the odyssey replay are deliberately built to a working but lighter standard than the clinician worklist and case summary.

- Category: usability; marked accepted risk.
- The clinician worklist and case summary get the depth in this release.

**Related:** REQ-FEAT-008

### NFR-028 · approved · source: requirements:NFR-028

Compliance (accepted risk): the discovery intake tagged the project Energy & Utilities while the product is digital health, so no energy-sector regulation, meter-data handling or operational-technology separation has been applied.

- Category: compliance; marked accepted risk.
- Energy & Utilities domain traceability that was NOT applied, for a human to confirm or correct: NERC CIP / NIS2 critical-infrastructure security controls; IEC 62443 and IEC 61850 grid and substation requirements; smart-metering standards; energy-regulator reporting and market rules; data-protection controls for consumption and billing data; protection of security-sensitive grid topology and asset data; segregation of operational systems; high-volume time-series meter data handling; outage management and customer notification.
- This assumption is flagged for the team to confirm or correct. Traceability note only, not legal advice.

**Related:** REQ-SCOPE-001
<!-- sdlc:auto:end narrative -->

<!-- sdlc:auto:start summary -->
**Requirements version:** v1  
**Delivery scope:** lightweight  
**Approved:** 2026-12-03

**Capabilities in scope:** Synthetic FHIR R4 bundle and claims ingestion, Merged timeline tagged Record, Insurance claim or You told us, Visible gaps and unreachable-history markers on the timeline, axSpA condition pack encoding ASAS/SPARTAN logic and the signal map, "Insufficient history" as a distinct tier, never shown as Low, Imported per-patient boosted-tree scores combined with the rules result, Point-in-time scoring as of a chosen date, Worklist sorted by status with one-line reason and history reachable, One-page case summary with risk tier and top evidence for, Evidence against and conflicting labels already in the record, ASAS/SPARTAN criteria met and missing, Named alternative diagnoses such as osteitis condensans ilii, Suggested workup with the reasoning behind each item, One-click drill-down from any flag to its source record, Radiology phrase extraction linked to the quoted sentence, Clinician sign-in over seeded demo accounts, Demo runbook and dataset-loading documentation, Loads the existing labelled synthetic dataset files; no data generator built, Boosted-tree scores supplied with the dataset; no model training in the app, Condition pack edited as a config file, not an in-app rule builder, Keyword and phrase matching on radiology text, not a trained NLP model, Email and password sign-in on pre-seeded demo accounts, PoC scale: a few thousand patients, under 20 concurrent users

**Approved technology stack:**

| Layer | Choice | Rationale |
|---|---|---|
| backend | FastAPI | I changed this from the Node API the analyst assumed: Node is not something this platform can build, and FastAPI is the closest available fit — and it suits the product better. The heart of this PoC is arithmetic and evidence: replaying the condition pack as-of every date in a patient's history, importing boosted-tree scores, and computing the evaluation view's confusion matrix, per-journey sensitivity and PPV re-weighted to 5% prevalence. Python is where that is cheapest to write and easiest for a clinical informaticist to check. It also renders the referral PDF server-side. |
| cloud | AWS | You asked for US hosting, and AWS gives you US regions with the signed agreements and audit trail that keep the later SOC 2 / HITRUST conversation open without re-platforming — the PRD says the design must not block it, even though no certification work happens now. For a PoC this size it is also cheap and boring: a small always-on environment your clinical advisors and investors can open on a link, with Postgres managed for you so nobody is babysitting a database the night before a demo. |
| database | PostgreSQL | This is exactly what was assumed and it is the right call. FHIR R4 bundles and claims arrive as nested JSON documents, and Postgres JSONB stores them whole — so every flag can point back at the untouched source item, which is your 100%-evidence-linked success metric. At the same time the parts you query hard (codes, dates, tiers, decisions, outcomes) sit in ordinary indexed columns, so the worklist sorts fast and the point-in-time replay can scan a history by date. One database covers both shapes. |
| frontend | React | You need one codebase for three very different audiences: Priya on her phone doing a one-question-per-screen intake, Dr. Patel scanning a worklist and a dense case summary in under two minutes, and an investor watching the odyssey replay. React handles all three as one responsive web app, exactly as assumed, and the one-click drill-down from any flag to its source record is the kind of interaction it is built for. It also matches the six MVP screens already drafted, without rework. |
<!-- sdlc:auto:end summary -->

<!-- sdlc:auto:start epics -->
## EPIC-001: Synthetic Data Ingestion and the Merged Patient Timeline

Load the pre-existing labelled synthetic dataset (FHIR R4 bundles and claims files, v0.1 test split, six hero personas synth-hero-01..06 plus the look-alike cohort) into the application and merge each patient's records, claims and intake answers into one chronological timeline. Every item carries a provenance tag of Record, Insurance claim or You told us, and the timeline makes gaps and unreachable history visible rather than silently absent.

Assumptions carried into this epic: (a) the dataset already exists as files and no synthetic data generator is built; (b) there are no live EHR, health-portal or insurer connections — loading is from supplied files only; (c) storage is PostgreSQL with JSONB for bundles and claims, hosted in a US region; (d) the discovery intake tagged this project 'Energy & Utilities' but the product is digital health, so no energy-sector rules (NERC CIP, IEC 62443, meter data) are applied — correct us if the tag was deliberate; (e) all data is synthetic, so there is no PHI and no IRB obligation.

### US-001: Load synthetic FHIR R4 bundles for a patient

**Priority:** critical

> As a demo operator preparing the proof of concept, I want to load the supplied synthetic FHIR R4 bundles for a patient into the application, so that the patient's clinical records are available to the timeline and the risk engine.

| ID | Given | When | Then |
|---|---|---|---|
| AC-001 | a supplied synthetic FHIR R4 bundle file containing Patient, Encounter, Condition, Observation, MedicationRequest, Procedure, DiagnosticReport and DocumentReference resources | the operator runs the dataset load for that file | every resource of those eight types is stored and retrievable against the correct patient identifier, and the load reports the count stored per resource type |
| AC-002 | a bundle file containing a resource type the application does not use or a resource that fails FHIR R4 structural validation | the load runs | the load completes for the valid resources and lists each skipped or rejected resource with its identifier and the reason, without aborting the whole file |
| AC-003 | a bundle that has already been loaded for a patient | the operator loads the same file again | the patient's record set is not duplicated and the load reports that the content was replaced or already present |

### US-002: Load synthetic claims for a patient

**Priority:** critical

> As a demo operator preparing the proof of concept, I want to load the supplied synthetic claims file alongside the FHIR bundles, so that claim-only signals such as pharmacy fills and specialty visits are available even where no clinical record exists.

| ID | Given | When | Then |
|---|---|---|---|
| AC-004 | a supplied synthetic claims file for a patient | the operator runs the claims load | each claim line is stored with its service date, diagnosis and procedure codes, place or type of service and payer-identified provider, and is linked to the same patient as the FHIR bundle |
| AC-005 | a claims file whose patient identifier matches no loaded FHIR Patient resource | the load runs | the load reports the unmatched identifier as an error and does not attach the claims to any other patient |

### US-003: See all records, claims and intake answers in one merged timeline

**Priority:** critical

> As a clinician or patient, I want one chronological timeline that merges records, claims and intake answers, so that I can see a fragmented history in one place instead of one slice per provider.

| ID | Given | When | Then |
|---|---|---|---|
| AC-006 | a patient with loaded FHIR resources, claims and completed intake answers | the timeline is opened | all three sources appear as dated items in a single chronological order, and each item shows its date, a short description and its originating source |
| AC-007 | a clinical encounter and a claim line that describe the same service on the same date for the same provider | the timeline is built | they are presented as one timeline item showing both contributing sources rather than two separate items |
| AC-008 | a patient with several years of history | the user filters the timeline by item category (for example back pain, eye, medication, laboratory, imaging) | only items in the selected categories are shown and the count of hidden items is displayed |

### US-004: See where each timeline item came from

**Priority:** critical

> As a clinician or patient, I want every timeline item tagged Record, Insurance claim or You told us, so that I can judge how much weight to give each fact and see what is self-reported.

| ID | Given | When | Then |
|---|---|---|---|
| AC-009 | a timeline item derived from a FHIR resource | the item is displayed | it carries the tag 'Record' and links to the underlying resource detail |
| AC-010 | a timeline item derived only from a claim line | the item is displayed | it carries the tag 'Insurance claim' and links to the underlying claim detail |
| AC-011 | a timeline item derived from an intake answer | the item is displayed | it carries the tag 'You told us' and links to the intake question and the answer given |
| AC-012 | a merged item backed by both a record and a claim | the item is displayed | both source tags are shown on the item |

### US-005: See gaps and unreachable history on the timeline

**Priority:** high

> As a clinician or patient, I want periods with no reachable data marked explicitly on the timeline, so that missing history is visible as missing rather than mistaken for an absence of symptoms.

| ID | Given | When | Then |
|---|---|---|---|
| AC-013 | a patient such as Luis (synth-hero-05) whose reachable records begin only 10 months ago because of a job and insurer change | the timeline is displayed | the period before the first reachable record is shown as an explicit 'history not reachable' band rather than as empty space |
| AC-014 | a patient with a continuous gap of 12 months or more between reachable items | the timeline is displayed | the gap is marked with its start date, end date and duration |
| AC-015 | a patient such as Maya (synth-hero-04) whose cash-pay chiropractic care appears in no record or claim but is reported in the intake | the timeline is displayed | that care appears tagged 'You told us' and is annotated as not present in records or claims |
| AC-016 | any patient | the timeline header is displayed | it states how much history is reachable (earliest reachable date and total span) and which of records, claims and intake are present or absent |

### US-006: Load a patient end to end within the demo performance target

**Priority:** high

> As a demo operator running a live demo, I want ingest through to a readable case summary to complete in under 60 seconds for a patient, so that the live demo does not stall in front of clinical advisors or investors.

| ID | Given | When | Then |
|---|---|---|---|
| AC-017 | a single synthetic patient's bundle and claims files at the dataset's typical size | the operator triggers ingest and then opens the clinician case summary | the elapsed time from starting ingest to the summary being fully rendered is under 60 seconds and the measured time is recorded in the load log |
| AC-018 | the proof-of-concept scale of a few thousand synthetic patients and up to 20 concurrent users | a full-cohort load is run | the load completes without error and reports total patients loaded, total failures and elapsed time |

## EPIC-002: axSpA Condition Pack and Transparent Risk Engine

A generic scoring engine driven by a declarative axSpA condition pack that encodes the ASAS/SPARTAN referral logic and the PRD signal map (ICD-10 back-pain, uveitis, psoriasis, IBD and enthesitis codes; NSAID fills; CRP/ESR and HLA-B27 LOINCs; care-seeking patterns; intake answers). Rules results are combined with pre-computed boosted-tree model scores imported per patient. Scoring is point-in-time so the engine can be replayed over a history. Every flag links to the source record behind it, and 'Insufficient history' is a distinct tier that is never rendered as Low.

Assumptions carried into this epic: (a) the condition pack is a configuration file (code sets, signal definitions, weights, tier thresholds, counter-evidence and look-alike rules, workup text) edited as a file — there is no in-app visual rule builder; (b) boosted-tree scores are supplied with the dataset and no model training happens in the application; (c) radiology 'NLP' is deterministic phrase and keyword matching over synthetic report text, not a trained model; (d) the codes in the pack are starting points that still need a clinical informaticist's review before the engine is tuned; (e) axSpA is the only condition in scope — no second condition pack and no broader differential are built.

### US-007: Define the axSpA logic in an editable condition pack file

**Priority:** critical

> As a clinical engineer tuning the proof of concept, I want the axSpA signals, weights, thresholds and text to live in one declarative configuration file, so that I can change the clinical logic without changing application code.

| ID | Given | When | Then |
|---|---|---|---|
| AC-019 | a condition pack file containing code sets, signal definitions, weights, tier thresholds, counter-evidence rules, look-alike rules and workup text | the application starts or the pack is reloaded | the engine scores patients using the values in that file, and the loaded pack's name and version are displayed on the case summary |
| AC-020 | a condition pack file with an unknown field, a missing required field or a threshold that is out of range | the pack is loaded | the load is rejected with a message naming the offending field and line, and the previously loaded pack remains in force |
| AC-021 | an engineer changes a weight or tier threshold in the pack and reloads it | a previously scored patient is re-scored | the new result reflects the changed value and the summary shows which pack version produced it |
| AC-022 | the pack is the only place axSpA logic is defined | a reviewer inspects the application | no axSpA-specific code set, weight or threshold is hard-coded outside the pack file, and this is demonstrable by changing a code in the pack and seeing the matched evidence change |

### US-008: Detect signal-map signals from records, claims and intake

**Priority:** critical

> As a clinician relying on the flag, I want the engine to detect the PRD's signal-map items across records, claims and intake answers, so that signals scattered across providers and data types are all counted once.

| ID | Given | When | Then |
|---|---|---|---|
| AC-023 | a patient with ICD-10 back-pain codes recorded before age 45 across more than one provider | the engine runs | a 'chronic back pain with onset under 45' signal is detected with the earliest qualifying date and the contributing items listed |
| AC-024 | a patient with uveitis (H20.0x), psoriasis (L40.x), IBD (K50.x/K51.x) or enthesitis-type codes (M76.6x, M72.2, M25.5x) in records or claims | the engine runs | each matching extra-articular or peripheral signal is detected separately and each links to the record or claim that matched |
| AC-025 | a patient with repeat NSAID medication requests or pharmacy fills and an intake answer rating NSAID response | the engine runs | an 'NSAID response' signal is detected citing both the fill history and the patient's rating |
| AC-026 | a patient with CRP/ESR results (LOINC 1988-5, 4537-7) and an HLA-B27 result | the engine runs | each laboratory signal is detected with its value, units, reference range and result date |
| AC-027 | a patient with repeated visits across PCP, physiotherapy, chiropractic, orthopaedics, pain and emergency settings and repeat imaging | the engine runs | a 'care-seeking pattern' signal is detected stating the visit count, the number of distinct provider types and the period covered |
| AC-028 | intake answers covering morning stiffness duration, night pain, improvement with exercise, alternating buttock pain and family history | the engine runs | each answered item is detected as a patient-reported signal tagged 'You told us' |

### US-009: Evaluate ASAS and SPARTAN referral criteria explicitly

**Priority:** critical

> As a clinician who already trusts published referral guidance, I want the engine to state which ASAS and SPARTAN referral criteria are met and which are not, so that I can see the recommendation in terms I already use.

| ID | Given | When | Then |
|---|---|---|---|
| AC-029 | a patient with chronic back pain of 3 months or more starting before age 45 | the engine evaluates the ASAS referral rule | the entry criterion is marked met with the dates and items that satisfy it, and each additional ASAS flag is individually marked met, not met or unknown |
| AC-030 | the SPARTAN points system configured in the condition pack | the engine evaluates an adult aged 45 or under | the per-item points and total are shown, and whether the configured referral point threshold is reached is stated |
| AC-031 | a criterion that cannot be evaluated because the underlying data is absent | the criteria list is produced | that criterion is marked 'unknown — data not available' and is never marked 'not met' |

### US-010: Extract radiology findings from report text with the quoted sentence

**Priority:** high

> As a clinician verifying an imaging-based flag, I want each extracted imaging finding shown with the exact sentence it came from, so that I can judge the wording myself instead of trusting an extraction.

| ID | Given | When | Then |
|---|---|---|---|
| AC-032 | a synthetic radiology report containing a configured phrase such as 'bone marrow edema', 'no erosions' or 'iliac side only' | the engine processes the report text | a finding is created for each matched phrase, showing the verbatim sentence containing the match, the report date and the modality |
| AC-033 | an extracted finding shown on the case summary | the clinician selects it | the full report text is opened with the matched sentence highlighted |
| AC-034 | a report containing none of the configured phrases | the engine processes it | no findings are invented, and the report is still listed on the timeline as an imaging item with no extracted findings |
| AC-035 | extraction is deterministic phrase matching rather than a trained model | the same report is processed twice | the identical set of findings and quoted sentences is produced both times |

### US-011: Combine imported boosted-tree scores with the rules result

**Priority:** critical

> As a clinical engineer, I want the per-patient model score supplied with the dataset to be combined with the rules result in a stated way, so that the tier reflects both sources without any model being trained in the application.

| ID | Given | When | Then |
|---|---|---|---|
| AC-036 | a dataset file of pre-computed boosted-tree scores keyed by patient identifier | the scores are loaded | each score is stored against its patient with the model name and version recorded, and patients with no supplied score are listed |
| AC-037 | a patient with both a rules result and an imported model score | the engine produces the tier | the case summary shows the rules contribution, the imported model score and the combination rule from the condition pack that produced the final tier |
| AC-038 | a patient with a rules result but no imported model score | the engine produces the tier | the tier is produced from the rules alone and the summary states that no model score was available |
| AC-039 | the application contains no training capability | an operator inspects the system | model scores can only be imported as data, and there is no function to fit, retrain or update a model inside the application |

### US-012: Show 'Insufficient history' as a distinct tier, never as Low

**Priority:** critical

> As a clinician reviewing a thin record, I want patients with too little reachable data shown as 'Insufficient history', so that a thin record is never read as reassurance.

| ID | Given | When | Then |
|---|---|---|---|
| AC-040 | a patient such as Luis (synth-hero-05) whose reachable history is below the sufficiency threshold set in the condition pack | the engine scores them | the tier returned is 'Insufficient history' and no Low, Moderate or High tier is displayed anywhere for that patient |
| AC-041 | a patient at the 'Insufficient history' tier | the clinician opens the case | a 'what we need' list is shown naming the specific missing inputs (for example completed symptom intake, records before the insurer change, CRP or HLA-B27 result) |
| AC-042 | every patient in the labelled cohort whose reachable history is below the sufficiency threshold | the evaluation view is run | 100% of those patients are reported at 'Insufficient history' and none at Low |
| AC-043 | a patient at the Low tier | the tier is displayed | it is accompanied by wording that states the absence of a flag is not a negative finding |

### US-013: Score a patient as of any chosen date

**Priority:** critical

> As a clinical engineer or demo viewer, I want the engine to score a patient using only data available up to a chosen date, so that we can replay a history and find the earliest date each tier would have fired.

| ID | Given | When | Then |
|---|---|---|---|
| AC-044 | a patient and a chosen as-of date | the engine scores them | only records, claims and intake answers dated on or before that date are used, and the result states the as-of date |
| AC-045 | a patient's full history | a replay is run across the history | the earliest date at which each tier (Moderate, High) would first have been reached is returned, together with the evidence present at that date |
| AC-046 | a patient with a simulated diagnosis date in the dataset | the replay completes | the lead time is reported as the difference between the earliest qualifying tier date and the simulated diagnosis date |
| AC-047 | the same patient and the same as-of date | scoring is run twice | the same tier, the same evidence set and the same criteria results are produced |

### US-014: Link every flag to the source record behind it

**Priority:** critical

> As a clinician deciding whether to act, I want each piece of evidence behind a flag to carry a link to the exact source item, so that no part of the result is unverifiable.

| ID | Given | When | Then |
|---|---|---|---|
| AC-048 | any scored patient | the engine returns its evidence list | every evidence item carries a reference to at least one source item (FHIR resource, claim line, intake answer or quoted report sentence) with its date |
| AC-049 | the labelled cohort is scored | the evidence-link completeness metric is computed | it reports the percentage of evidence items with a resolvable source link, with a target of 100%, and lists any item that fails |

### US-015: Apply counter-evidence and look-alike rules so the tool can say 'looks like it, isn't'

**Priority:** critical

> As a clinician who distrusts over-flagging tools, I want counter-evidence and look-alike patterns to pull the tier down and name the alternative, so that patients who merely resemble axSpA are not pushed toward unnecessary treatment.

| ID | Given | When | Then |
|---|---|---|---|
| AC-050 | Hannah (synth-hero-03) with HLA-B27 positive, family psoriasis and SI changes, plus postpartum onset, iliac-side-only sclerosis, no erosions, normal CRP and pain worse with standing | the engine scores her | the ASAS-style rules are shown as fired, the final tier is Moderate or Low, the counter-evidence items are listed, and 'pattern consistent with osteitis condensans ilii' is named as an alternative |
| AC-051 | Dana (synth-hero-06) with widespread pain, poor sleep, normal labs and poor NSAID response | the engine scores her | the tier is Moderate at most, never High, and the counter-evidence (normal labs, poor NSAID response, widespread non-axial pain) is listed |
| AC-052 | a counter-evidence rule configured in the condition pack | it fires for a patient | the summary states which rule fired, the evidence that triggered it and the tier adjustment it caused |

## EPIC-003: Patient Experience: Health Story, Symptom Intake and Visit Prep

The patient side on mobile web: an invite-link entry point with no patient account, a 'Your health story' timeline, a roughly 10-minute symptom intake presented one question per screen with a 'why we ask' explanation, and a plain-language visit-prep summary with patterns worth raising and questions to ask, shareable to a clinician by link or QR code.

Assumptions carried into this epic: (a) this is mobile web inside one responsive application, not a native iOS/Android app; (b) the patient reaches it through an unguessable invite link and never creates an account; (c) in the demo the patient picks a synthetic persona — there are no live health-portal or insurer connections; (d) sharing is by link and QR only, with no email or SMS notifications; (e) plain-language prose is template-generated from engine output, with an optional Anthropic Claude pass for fluency that requires an ANTHROPIC_API_KEY (set as <your-anthropic-api-key>) and never sets tiers or selects evidence; (f) the FDA non-device CDS boundary means the patient side never shows a risk score and never names a likely disease.

### US-016: Open the patient side from an invite link

**Priority:** high

> As a patient like Maya, I want to open my health story from the invite link my clinician gave me, so that I can get started without creating yet another account.

| ID | Given | When | Then |
|---|---|---|---|
| AC-053 | a valid, unexpired invite link for a patient | the patient opens it on a phone browser | the patient's own health story is shown without any sign-in step, and the layout is usable on a small screen without horizontal scrolling |
| AC-054 | an invite link token that is altered, expired or revoked | it is opened | no patient data is shown and a message explains the link is no longer valid |
| AC-055 | the demo persona picker | a demo operator opens the patient side in demo mode | the six hero personas (synth-hero-01..06) can be selected and a valid invite link is produced for the selected persona |
| AC-056 | an invite link issued for one patient | it is opened | it gives access only to that patient and to no other patient's data |

### US-017: Read my health story as one organised timeline

**Priority:** high

> As a patient like Priya, I want to see my records, claims and answers merged into one readable story, so that I do not have to retell years of history from scratch at every visit.

| ID | Given | When | Then |
|---|---|---|---|
| AC-057 | a patient with records, claims and intake answers loaded | the health story screen is opened | items appear in date order with plain-language descriptions and the source tag Record, Insurance claim or You told us on each |
| AC-058 | a patient with visible gaps or unreachable history | the health story is shown | those gaps are shown as 'we could not reach records for this period' rather than being left blank |
| AC-059 | any patient viewing their own health story | the screen is rendered | no risk tier, no risk score and no named likely disease appears anywhere on it |
| AC-060 | a summary line such as the number of back-pain visits across providers | it is shown on the health story | the patient can expand it to see the individual dated items it counts |

### US-018: Complete the symptom intake in about ten minutes

**Priority:** high

> As a patient like Priya, I want a short symptom intake with one question per screen and an explanation of why each is asked, so that I can add the details my records never captured without giving up halfway.

| ID | Given | When | Then |
|---|---|---|---|
| AC-061 | the intake is started | the patient moves through it | exactly one question is shown per screen, each with a 'why we ask' explanation available, and a progress indicator shows position and remaining questions |
| AC-062 | the configured intake question set | the patient completes it | answers have been collected for morning stiffness duration, night pain, improvement with exercise or rest, alternating buttock pain, NSAID response, family history of axSpA, uveitis, psoriasis or IBD, and a body map of affected areas |
| AC-063 | a representative patient answering at a normal pace | the intake is timed from first question to submission | completion takes under 10 minutes |
| AC-064 | a patient who closes the browser part way through | they reopen the invite link | the intake resumes at the next unanswered question with previous answers retained |
| AC-065 | a question the patient cannot answer | they choose 'I'm not sure' | the intake continues, and that item is treated as unknown by the engine rather than as a negative answer |
| AC-066 | a completed intake | the engine next runs for that patient | the answers appear as 'You told us' evidence and are reflected in the clinician-side tier and evidence list |

### US-019: Get a visit-prep summary with questions to ask

**Priority:** high

> As a patient like Maya preparing for a 15-minute appointment, I want a plain-language summary of my story with patterns worth raising and questions to ask, so that I can be taken seriously and use the short visit well.

| ID | Given | When | Then |
|---|---|---|---|
| AC-067 | a patient who has completed the intake | the visit-prep screen is opened | it shows a plain-language account of the history, a list of patterns worth raising with the dates behind each, and suggested questions such as 'Could this be inflammatory back pain?' and 'Should I be tested for HLA-B27?' |
| AC-068 | any visit-prep summary | it is rendered | it contains no risk score, no risk tier and no statement that the patient likely has a named disease, and this holds for all six hero personas |
| AC-069 | the optional Anthropic Claude fluency pass is disabled or the ANTHROPIC_API_KEY is absent | the summary is produced | the template-generated text is shown in full with no error and no missing sections |
| AC-070 | the optional fluency pass is enabled | the summary is produced | the facts, dates, patterns and questions are identical to the template output and only the wording differs, with no tier, evidence selection or clinical claim introduced by the pass |

### US-020: Share my case with a clinician by link or QR code

**Priority:** high

> As a patient like Maya, I want to hand my clinician a link or QR code to my prepared case, so that the visit can start from the evidence instead of from zero.

| ID | Given | When | Then |
|---|---|---|---|
| AC-071 | a patient on the visit-prep screen | they choose to share | a tokenised share link and a scannable QR code for the same link are produced on screen |
| AC-072 | a clinician opens a valid share link while signed in | the case loads | the clinician case summary for that patient is shown |
| AC-073 | a patient who has shared a case | they revoke the share | subsequent attempts to open that link show no patient data and state the link is no longer valid |
| AC-074 | sharing is by link and QR only in this release | a patient shares a case | no email or SMS is sent by the system |

## EPIC-004: Clinician Worklist and Case Access

The clinician entry point: a worklist of patients sorted by status, each row carrying the one-line reason for the status and how much history is reachable, plus the ability to open a case from the worklist or from a patient's shared link. This is part of the centrepiece of the release and is built to the highest depth alongside the case summary.

### US-021: See patients sorted by status in a worklist

**Priority:** critical

> As a PCP like Dr. Patel between appointments, I want a worklist of patients ordered by status, so that I can see who needs attention without opening every chart.

| ID | Given | When | Then |
|---|---|---|---|
| AC-075 | a cohort of scored patients | the worklist is opened | patients are ordered by status with High first, then Moderate, then Insufficient history, then Low, and the ordering rule is visible to the user |
| AC-076 | the six hero personas in the worklist | it is displayed | Marcus appears at High, Priya at Moderate or High, Hannah at Moderate or Low, Maya at Moderate or High once her intake is complete, Luis at Insufficient history and Dana at Moderate at most |
| AC-077 | a worklist with more rows than fit one screen | the clinician filters by status or searches by patient name or identifier | only matching rows are shown and the total matching count is displayed |
| AC-078 | a patient whose tier has changed since the clinician last looked | the worklist is refreshed | the row shows the current tier and the date it was last scored |

### US-022: See the one-line reason and how much history is reachable on each row

**Priority:** critical

> As a PCP like Dr. Patel, I want each worklist row to state in one line why the patient has that status and how much history is behind it, so that I can triage without opening the case and know how much to trust the status.

| ID | Given | When | Then |
|---|---|---|---|
| AC-079 | a patient at High | their worklist row is displayed | a single-sentence reason naming the top contributing signals is shown (for example '6 back-pain visits before 30, repeat NSAID fills, one uveitis episode') |
| AC-080 | any worklist row | it is displayed | it states the reachable history span (earliest reachable date and number of years or months) and whether the symptom intake is complete |
| AC-081 | Luis at Insufficient history | his row is displayed | the reason line states that history is too short to score and shows the 10-month reachable span, and the word 'Low' does not appear on the row |

### US-023: Open a case from the worklist or a shared link

**Priority:** high

> As a rheumatologist like Dr. Chen, I want to open the same case summary whether I come from the worklist or from a patient's shared link, so that a referred patient arrives pre-worked-up rather than as a fresh chart.

| ID | Given | When | Then |
|---|---|---|---|
| AC-082 | a clinician viewing the worklist | they select a row | the full case summary for that patient opens |
| AC-083 | a signed-in clinician who opens a valid patient share link | the case loads | the same case summary content is shown as from the worklist, including timeline, labs and imaging access |
| AC-084 | a user signed in with the demo-viewer role | they attempt to open a clinician case summary | access is refused and the demo-viewer-permitted views are offered instead |

## EPIC-005: One-Page Clinician Case Summary

The centrepiece of this release: a one-page case summary a clinician can read in under 2 minutes, showing the risk tier, the top evidence for, the evidence against, conflicting labels already in the record, the ASAS/SPARTAN criteria met and missing, named alternative diagnoses, a suggested workup with the reasoning behind each item, and one-click drill-down from any flag to its source record. The summary states 'consider axSpA and here is why' — it never states a diagnosis and never recommends treatment, ordering, scheduling or billing.

### US-024: Read the risk tier and the top evidence for it on one page

**Priority:** critical

> As a PCP like Dr. Patel inside a 15-minute visit, I want the tier and the strongest supporting evidence in the top card, so that I get the point immediately and the detail stays one click away.

| ID | Given | When | Then |
|---|---|---|---|
| AC-085 | a scored patient | the case summary opens | the top card shows the risk tier, the as-of date, the condition pack version and up to five top evidence items, each with its date and source tag |
| AC-086 | Marcus (synth-hero-01) scored at the point two years before his simulated diagnosis | his case summary is opened | the tier is High and the top evidence includes his back-pain visit pattern before age 30, repeat NSAID fills, HLA-B27 positive and the uveitis episode |
| AC-087 | a clinician reading a case summary for the first time | review time is measured from opening to a recorded decision-ready state | the tier, evidence for, evidence against, criteria and suggested workup are all reachable on one page and the measured review time is under 2 minutes |
| AC-088 | any case summary | it is rendered | it states a consideration rather than a diagnosis, and contains no treatment recommendation, prescription, test order, appointment or billing action |

### US-025: See the evidence against and conflicting labels already in the record

**Priority:** critical

> As a clinician who will only trust a tool that argues both sides, I want evidence against the flag and any existing labels that conflict with it, so that I can weigh the case rather than be sold one.

| ID | Given | When | Then |
|---|---|---|---|
| AC-089 | any flagged patient | the case summary is opened | an 'evidence against' section is shown; where the engine found none, it states explicitly that no counter-evidence was found rather than hiding the section |
| AC-090 | Priya (synth-hero-02) carrying fibromyalgia and anxiety labels with a negative HLA-B27 and normal CRP | her case summary is opened | the conflicting labels are listed with their dates, and the summary states plainly that a negative HLA-B27 and a normal CRP do not rule out axSpA and that her heel pain and NSAID response fit fibromyalgia poorly |
| AC-091 | Hannah (synth-hero-03) | her case summary is opened | the evidence-against section lists onset five months after delivery, iliac-side-only sclerosis, no erosions, normal CRP and pain worse with standing, each linked to its source |
| AC-092 | an item appearing as evidence against | the clinician selects it | the source record, claim line, intake answer or quoted report sentence opens |

### US-026: See which ASAS/SPARTAN criteria are met and which are missing

**Priority:** critical

> As a PCP like Dr. Patel, I want the referral criteria laid out as met, not met or unknown, so that I can see the recommendation against guidance I already follow.

| ID | Given | When | Then |
|---|---|---|---|
| AC-093 | a scored patient | the criteria section is displayed | each ASAS criterion and each SPARTAN point item is listed as met, not met or unknown, with the evidence or the missing data named |
| AC-094 | a criterion marked unknown because the data has never been collected | it is displayed | it names what would resolve it (for example 'HLA-B27 never ordered' or 'morning stiffness duration not asked') |
| AC-095 | the SPARTAN total is shown | the clinician inspects it | each contributing item and its points are visible and the configured referral threshold is stated |

### US-027: See named alternative diagnoses when the pattern fits something else

**Priority:** critical

> As a clinician assessing a look-alike, I want the tool to name the alternative it thinks better explains the picture, so that I can act on 'looks like it, probably isn't' as readily as on a flag.

| ID | Given | When | Then |
|---|---|---|---|
| AC-096 | Hannah (synth-hero-03) | her case summary is opened | 'pattern consistent with osteitis condensans ilii' is named as an alternative with the supporting items listed, and the suggested next step is rheumatology review of imaging with no treatment change |
| AC-097 | Dana (synth-hero-06) | her case summary is opened | fibromyalgia is named as the better-fitting alternative with its supporting items, and the tier is not High |
| AC-098 | a named alternative | it is displayed | it is presented as a pattern to consider and is explicitly not stated as a diagnosis, and no differential beyond axSpA and its configured look-alikes is offered |

### US-028: See a suggested workup with the reasoning for each item

**Priority:** critical

> As a PCP like Dr. Patel, I want each suggested test or referral to come with the reason it is suggested, so that I can judge the suggestion rather than follow it blindly.

| ID | Given | When | Then |
|---|---|---|---|
| AC-099 | a patient at Moderate or High | the suggested workup is displayed | each item (for example CRP, ESR, HLA-B27, MRI of the sacroiliac joints, rheumatology referral) is shown with a one-line reason referring to that patient's own evidence or to the criterion it would resolve |
| AC-100 | a test that has already been performed for this patient | the suggested workup is produced | that item is shown as already done with its date and result rather than suggested again |
| AC-101 | a displayed workup item | the clinician views the page | it is presented as a suggestion with no mechanism to order the test, prescribe, schedule an appointment or bill for it |
| AC-102 | a patient at Insufficient history | the summary is displayed | a 'what we need' list is shown in place of a scored workup, naming the specific missing inputs |

### US-029: Drill down from any flag to its source record in one click

**Priority:** critical

> As a clinician verifying a claim the tool has made, I want one click from any evidence item to the underlying record, so that I can confirm the fact myself without leaving the case.

| ID | Given | When | Then |
|---|---|---|---|
| AC-103 | any evidence item, criterion result or extracted imaging finding on the case summary | the clinician selects it | the underlying FHIR resource, claim line, intake answer or report text opens in a single interaction, showing the date, the source tag and the raw values |
| AC-104 | an extracted imaging finding | the clinician drills into it | the report text opens with the quoted sentence highlighted |
| AC-105 | a drill-down panel is open | the clinician closes it | they return to the same position on the case summary |
| AC-106 | a case summary for any patient in the labelled cohort | every displayed evidence item is checked | each one resolves to a source item and none is a dead link |

## EPIC-006: Clinician Decision, Post-Workup Outcome and Referral Packet

Closing the loop on the clinician side: capturing the clinician's decision (agree, disagree, need more info) with a reason, capturing the post-workup outcome so a negative workup lowers the tier and produces a plain, non-alarming patient update, and exporting a referral packet so a rheumatologist starts the first visit from the evidence.

Assumptions carried into this epic: (a) the referral packet is a server-rendered PDF; (b) the post-workup patient update is delivered through the patient's existing invite link, not by push notification, email or SMS; (c) captured decisions are stored as feedback for later engine tuning — no automated retraining happens in this release.

### US-030: Record my decision on a flagged case

**Priority:** critical

> As a PCP like Dr. Patel, I want to record whether I agree, disagree or need more information, with a reason, so that my judgement is captured and can be used to tune the engine.

| ID | Given | When | Then |
|---|---|---|---|
| AC-107 | an open case summary | the clinician records a decision | agree, disagree and need more info are each selectable, a free-text reason can be entered, and the decision is stored with the clinician identity, timestamp, tier shown and condition pack version |
| AC-108 | a decision of disagree or need more info | the clinician attempts to save without a reason | the save is blocked and the reason field is marked as required |
| AC-109 | a case with a previously recorded decision | it is reopened | the prior decision, reason, author and date are shown, and a new decision can be added without overwriting the history |
| AC-110 | a set of recorded decisions | an engineer exports the feedback | all decisions with their reasons, patients, tiers and pack versions are exported in a machine-readable file |

### US-031: Record a post-workup outcome and lower the tier

**Priority:** high

> As a clinician who ordered the workup outside the tool, I want to record that the workup came back negative and have the tier change accordingly, so that the case does not keep showing a flag that has been investigated and closed.

| ID | Given | When | Then |
|---|---|---|---|
| AC-111 | a flagged patient whose HLA-B27, CRP and SI-joint MRI results are negative | the clinician records the outcome with those results | the tier is lowered according to the condition pack's outcome rules, the case shows the new tier with the reason 'workup negative' and the previous tier is retained in the history |
| AC-112 | an outcome has been recorded | the worklist is refreshed | the patient's row shows the revised status and the reason line reflects the recorded outcome |
| AC-113 | a workup outcome that is positive or equivocal | it is recorded | the outcome is stored and displayed on the case and the tier is adjusted only where the pack defines a rule, with the applied rule named |

### US-032: Produce a plain, non-alarming patient update after a negative workup

**Priority:** high

> As a patient who was flagged and then tested negative, I want a clear, calm explanation of what was ruled out and what happens next, so that I am not left anxious or confused by a flag I never saw.

| ID | Given | When | Then |
|---|---|---|---|
| AC-114 | a clinician has recorded a negative workup outcome | the patient opens their existing invite link | an update is shown naming in plain language which tests were done, what they ruled out and what to do if symptoms change |
| AC-115 | the patient update is rendered | its content is checked | it contains no risk score, no risk tier and no statement that the patient likely has or had a named disease |
| AC-116 | the proof of concept sends no notifications | an outcome update is produced | it becomes visible through the existing invite link and no email, SMS or push notification is sent |

### US-033: Export a referral packet for the rheumatologist

**Priority:** high

> As a PCP referring to a rheumatologist like Dr. Chen, I want to export the case as a self-contained referral packet, so that the specialist visit starts from the evidence rather than from zero.

| ID | Given | When | Then |
|---|---|---|---|
| AC-117 | an open case summary | the clinician exports the referral packet | a PDF is produced containing the tier, evidence for, evidence against, conflicting labels, ASAS/SPARTAN criteria met and missing, named alternatives, suggested workup with reasoning, the relevant timeline, labs and imaging findings, and any recorded decision |
| AC-118 | a generated referral packet | it is inspected | each evidence item is printed with its date and source tag so the reader can locate the underlying record, and the condition pack version and generation date are shown |
| AC-119 | the packet is generated from synthetic data | it is produced | it carries a visible marker that the content is synthetic proof-of-concept data and not a clinical document |

## EPIC-007: Odyssey Replay and Internal Evaluation View

The demo and measurement surfaces, built to a working but lighter standard than the clinician case summary. The odyssey replay shows a demo viewer 'what happened' against 'what would have happened', with the lead time and the facts nobody connected. The internal evaluation view runs the engine across the labelled cohort and reports the PRD's metrics with a confusion matrix and a threshold control.

Assumptions carried into this epic: (a) the evaluation view is internal-facing and deliberately built to a lighter standard; (b) results come from synthetic data and demonstrate mechanical behaviour, not clinical accuracy.

### US-034: Watch the odyssey replay for a persona

**Priority:** medium

> As a demo viewer such as an investor or clinical advisor, I want a side-by-side replay of what actually happened against what the copilot would have done, so that I can see the odyssey shortened rather than be told it is.

| ID | Given | When | Then |
|---|---|---|---|
| AC-120 | Marcus (synth-hero-01) | the replay is run | one track shows his actual timeline to his simulated diagnosis date and the other shows the date each tier would first have fired, with the evidence present at that date |
| AC-121 | a completed replay | it is displayed | the lead time in years and months is stated and the 'facts nobody connected' are listed, each linked to its source item |
| AC-122 | the replay for Marcus | the lead time is computed | the first High tier date is at least 2 years before his simulated diagnosis date |
| AC-123 | a demo viewer running the replay | they use it | the replay is available to the demo-viewer role and the full clinician case summary is not |

### US-035: Run the engine across the labelled cohort and see the PRD metrics

**Priority:** medium

> As a clinical engineer on the team, I want an internal view that scores the whole labelled cohort and reports the PRD's success metrics, so that I can tell whether a change to the condition pack helped or hurt.

| ID | Given | When | Then |
|---|---|---|---|
| AC-124 | the labelled synthetic cohort and a loaded condition pack | the evaluation is run | it reports median lead time at the operating threshold, per-journey sensitivity for strong, weak and side-door journeys, false-High rate per look-alike type, PPV re-weighted to 5% prevalence, 'Insufficient history' coverage and evidence-link completeness |
| AC-125 | an evaluation result | it is displayed | a confusion matrix at the current threshold is shown and the patient counts behind each cell can be listed |
| AC-126 | an evaluation result on screen | the engineer moves the threshold control | all reported metrics and the confusion matrix recompute for the new threshold and the threshold in force is displayed with each figure |
| AC-127 | any evaluation result | it is displayed or exported | it is labelled as computed on synthetic data, states the dataset and condition pack versions used, and carries a note that it demonstrates mechanical behaviour and not clinical accuracy |
| AC-128 | the evaluation view is internal | a demo-viewer account attempts to open it | access is refused |

## EPIC-008: Access, Roles and Session Security

Email and password sign-in over pre-seeded demo accounts with two roles, clinician and demo viewer, plus the unguessable tokenised links used for the patient side and case sharing. There is no patient account and no self-registration.

Assumptions carried into this epic: (a) no SSO and no SMART on FHIR EHR launch; (b) accounts are seeded for the demo, with each seeded password set at first sign-in using a placeholder such as <set-at-first-login> — no real-looking credential is ever written into the dataset, documentation or seed files; (c) this is a proof of concept running on synthetic data, so no SOC 2 / HITRUST certification or production security hardening is in scope.

### US-036: Sign in to a seeded demo account

**Priority:** high

> As a clinician or demo viewer, I want to sign in with an email address and password on a pre-seeded account, so that I can reach the views my role allows without a self-registration flow.

| ID | Given | When | Then |
|---|---|---|---|
| AC-129 | a seeded account and its correct password | the user signs in | they are taken to the landing view for their role and their role is visible in the interface |
| AC-130 | an unknown email address or an incorrect password | sign-in is attempted | access is refused with a message that does not reveal whether the email address exists |
| AC-131 | a seeded account whose password is still the placeholder <set-at-first-login> | the user first signs in | they are required to set a new password before reaching any patient data |
| AC-132 | any stored account password | the account store is inspected | only a salted hash is present and no password is recoverable in readable form from storage, logs or exports |
| AC-133 | there is no self-registration in this release | a user without a seeded account visits the application | no account can be created and the sign-in screen explains that accounts are provisioned by the team |

### US-037: See only what my role allows

**Priority:** high

> As a team member running the demo, I want the clinician and demo-viewer roles to see different things, so that a demo audience can see the replay without being given clinical case access.

| ID | Given | When | Then |
|---|---|---|---|
| AC-134 | a user with the clinician role | they sign in | they can reach the worklist, case summaries, decision and outcome capture and the referral packet export |
| AC-135 | a user with the demo-viewer role | they sign in | they can reach the odyssey replay and are refused the worklist, case summaries, decision capture and the evaluation view |
| AC-136 | a signed-in user of either role | they request a view their role does not allow by direct address | the request is refused and no data from that view is returned |

### US-038: End my session when I sign out or when it expires

**Priority:** high

> As a clinician using a shared demo machine, I want my session to end when I sign out and to expire on its own after a period of inactivity, so that the next person at the machine cannot continue as me.

| ID | Given | When | Then |
|---|---|---|---|
| AC-137 | a signed-in user | they sign out | the session is ended immediately and any subsequent request using that session is refused and returns the user to sign-in |
| AC-138 | a signed-in user who takes no action for the configured inactivity period | they next act | the session has expired, no patient data is returned and the user is asked to sign in again |
| AC-139 | an account that an administrator deactivates | that account's existing sessions are next used | they are refused and the account cannot sign in again |

### US-039: Rely on unguessable, revocable patient and share links

**Priority:** high

> As a team member handing a link to a patient or a clinician, I want invite and share links that cannot be guessed and can be revoked, so that an account-free entry point does not become an open door to other patients' cases.

| ID | Given | When | Then |
|---|---|---|---|
| AC-140 | a newly issued invite or share link | its token is examined | it is a high-entropy random value that is not derived from the patient identifier, name or a sequence |
| AC-141 | a valid invite or share link | its token is altered by any character | no patient data is returned |
| AC-142 | an issued link | a team member revokes it or its configured expiry passes | opening it returns no patient data and states the link is no longer valid |
| AC-143 | all data in the proof of concept is synthetic | a link is issued | the screen reached by the link is labelled as synthetic demonstration data |

## EPIC-009: Demo Operations: Dataset Loading, Runbook and Proof-of-Concept Readiness

What the team needs to stand the proof of concept up and run it in front of an audience: documentation for loading the supplied dataset files, a demo runbook that walks the seven acceptance journeys, configuration of the optional narrative fluency pass, and confirmation that the system meets its proof-of-concept scale and performance targets.

Assumptions carried into this epic: (a) scale is a few thousand synthetic patients and under 20 concurrent users; (b) the build targets the shortest path to a credible end-to-end demo as no hard external deadline was given; (c) the discovery intake's 'Energy & Utilities' tag is treated as a mis-selection — no energy-sector regulation, meter-data handling or operational-technology segregation requirement is applied; (d) there are no payments, pricing or billing of any kind in this product.

### US-040: Follow documentation to load the dataset from scratch

**Priority:** high

> As a engineer setting up the proof of concept on a new environment, I want written instructions for loading the supplied dataset files and model scores, so that I can reach a working demo without reverse-engineering the loader.

| ID | Given | When | Then |
|---|---|---|---|
| AC-144 | an empty environment and the supplied dataset files | an engineer follows the dataset-loading documentation end to end | the six hero personas and the look-alike cohort are loaded, scored and visible in the worklist with no undocumented step |
| AC-145 | the documentation describes required configuration | it is read | every secret and connection value is shown as a placeholder such as <database-password> and <your-anthropic-api-key>, and no example value resembles a real credential |
| AC-146 | a dataset file that is missing or malformed | the documented load is run | the documentation states the error the operator will see and the corrective action |

### US-041: Run the demo from a runbook covering the seven journeys

**Priority:** high

> As a team member presenting to clinical advisors or investors, I want a runbook that walks each of the seven acceptance journeys in order, so that the demo lands the same way every time and nothing is improvised.

| ID | Given | When | Then |
|---|---|---|---|
| AC-147 | the runbook | it is read | it contains one section per journey (Marcus, Priya, Hannah, Maya, Luis, Dana and the flagged-but-negative-workup loop) stating the persona, the clicks to perform and the result to expect |
| AC-148 | a presenter following the runbook on a loaded environment | each journey is performed | the stated pass test is observed: Marcus High at least 2 years early; Priya flagged with the conflicting labels named; Hannah not High with counter-evidence and the alternative named; Maya flagged only after the intake joins her eye history to her cash-pay back care; Luis at Insufficient history with a 'what we need' list and no Low tier; Dana never High; and the negative-workup loop ending in a recorded outcome, a lowered tier and a calm patient update |
| AC-149 | a demo that has been run | the presenter needs to reset | the runbook describes how to return the environment to its starting state, including clearing recorded decisions and outcomes |

### US-042: Configure the optional narrative fluency pass

**Priority:** medium

> As a engineer preparing a demo environment, I want to turn the optional Anthropic Claude fluency pass on or off by configuration, so that the demo still works without an external dependency and the clinical content never depends on a model.

| ID | Given | When | Then |
|---|---|---|---|
| AC-150 | the fluency pass is switched off or no ANTHROPIC_API_KEY is configured | any patient or clinician narrative is produced | the template-generated text is used, all sections are complete and no error is shown to the user |
| AC-151 | the fluency pass is switched on with a configured key placeholder <your-anthropic-api-key> | a narrative is produced | the tier, evidence items, criteria results, named alternatives and workup items are byte-identical to the template output and only the surrounding wording differs |
| AC-152 | the fluency pass is switched on and the external call fails or times out | a narrative is requested | the template text is returned instead and the failure is recorded in the application log |

### US-043: Meet the proof-of-concept scale and responsiveness targets

**Priority:** medium

> As a team member running a live demo, I want the system to stay responsive at proof-of-concept scale, so that a room of advisors and investors never waits on the software.

| ID | Given | When | Then |
|---|---|---|---|
| AC-153 | a loaded cohort of a few thousand synthetic patients | up to 20 users use the worklist, case summaries and replay at the same time | each view renders without error and the worklist and case summary each render within a few seconds |
| AC-154 | the proof of concept runs only on synthetic data | any screen or export is produced | it is labelled as synthetic demonstration data and contains no real patient identifier |
| AC-155 | the discovery intake tagged this project 'Energy & Utilities' while the product is digital health | requirements are reviewed | no energy-sector rule (NERC CIP, IEC 62443, meter data handling) has been applied, and this assumption is flagged for the human to confirm or correct |
<!-- sdlc:auto:end epics -->
