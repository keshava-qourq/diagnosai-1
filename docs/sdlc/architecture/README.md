# Architecture

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
## Overview

### ARCH-OVERVIEW · approved · source: architecture:summary

DiagnosAI is a proof-of-concept clinical copilot built as a React 19 SPA over a FastAPI 0.115 backend with a declarative-pack scoring engine, PostgreSQL 16, Redis and S3, deployed on a small always-on AWS environment in a US region. It loads supplied synthetic FHIR R4 bundles, claims files and imported boosted-tree scores, merges them into one provenance-tagged timeline and scores patients point-in-time. One codebase serves clinicians, patients and demo viewers. Approved at version 1.

Approved architecture, version 1.

- Data in: supplied synthetic FHIR R4 bundles, claims files and imported boosted-tree scores, loaded into PostgreSQL 16 — JSONB for untouched source documents, indexed columns for codes, dates, tiers and decisions.
- Merge: each patient's records, claims and intake answers become one provenance-tagged timeline.
- Scoring: a generic engine driven entirely by a declarative axSpA condition pack file (no condition logic hard-coded in the engine).
- Backend: FastAPI 0.115 hosts the ingestion loader, the point-in-time scoring engine, deterministic radiology phrase extraction, the server-rendered referral-packet PDF and an optional Anthropic (Claude) fluency pass over template-generated prose that never sets a tier and never selects evidence.
- Frontend: a React 19 responsive SPA serving three audiences from one codebase — (1) clinician worklist and one-page case summary with one-click drill-down, (2) mobile patient health story, one-question-per-screen intake and visit prep reached by an unguessable invite link, (3) demo-viewer odyssey replay.
- Asynchrony: full-cohort evaluation runs are queued to Redis and executed by a background worker so the screen stays responsive and a live ingest-to-summary demo is never blocked.
- Deployment: AWS, US region — SPA on S3 + CloudFront; API and worker on ECS Fargate behind their own HTTPS host; RDS PostgreSQL 16 and an S3 bucket for dataset files and generated PDFs, both encrypted at rest.
- Access: server-side sessions with an opaque bearer token over pre-seeded clinician and demo-viewer accounts; every access to patient data is written to an audit log.

**Related:** ARCH-CMP-WEB, ARCH-CMP-API, ARCH-CMP-ENGINE, ARCH-CMP-INGEST, ARCH-CMP-WORKER, ARCH-CMP-DB, ARCH-CMP-QUEUE, ARCH-CMP-OBJECTSTORE, ARCH-CMP-LLM

### ARCH-CMP-WEB · approved · source: architecture:components.web

DiagnosAI Web App: a single responsive React 19 SPA covering all three audiences plus the internal evaluation view. It holds the opaque session token and sends it as a bearer token on every call.

Technology: React 19.

Responsibilities:
- Clinician worklist and one-page case summary with drill-down panels.
- Decision and outcome capture.
- Referral-packet download.
- Mobile patient health story.
- One-question-per-screen intake.
- Visit prep with share link and QR.
- Odyssey replay for demo viewers.
- Internal evaluation view for clinical engineers.

Integration:
- Stores the opaque session token and sends it as `Authorization: Bearer` on every call.
- Reads the API base URL from `VITE_API_BASE_URL`.

**Related:** ARCH-OVERVIEW, ARCH-TECH-FRONTEND, ARCH-NODE-SPA-HOST

### ARCH-CMP-API · approved · source: architecture:components.api

DiagnosAI API: the FastAPI 0.115 HTTP API and the only writer to the database. It handles authentication, role checks, link resolution, case assembly, narratives, PDF rendering, job enqueuing and audit logging.

Technology: FastAPI 0.115 (Python). Stated as the only writer to the database.

Responsibilities:
- Sign-in and opaque session tokens.
- Role checks for `clinician` and `demo_viewer`.
- Invite and share link resolution.
- Worklist and case-summary assembly.
- Timeline merge and gap detection.
- Drill-down to source items.
- Decision and outcome capture.
- Template-generated narratives with the optional Claude fluency pass.
- Server-rendered referral-packet PDF.
- Enqueuing cohort evaluation jobs.
- Audit logging of every access to patient data.

**Related:** ARCH-OVERVIEW, ARCH-CMP-DB, ARCH-CMP-ENGINE, ARCH-TECH-BACKEND, ARCH-NODE-API-SERVICE

### ARCH-CMP-ENGINE · approved · source: architecture:components.engine

Condition Pack Scoring Engine: a framework-free Python package inside the backend that loads and validates the declarative axSpA condition pack and produces a tier with resolvable evidence. It can score as of any chosen date and replay a full history.

Technology: Python module served by FastAPI 0.115; framework-free package inside the backend.

Responsibilities:
- Loads and validates the declarative axSpA condition pack file.
- Detects signal-map signals across records, claims and intake.
- Evaluates ASAS entry criteria and SPARTAN points.
- Runs deterministic radiology phrase matching, keeping the quoted sentence.
- Applies counter-evidence and look-alike rules and names alternatives.
- Combines the imported boosted-tree score by the pack's combination rule.
- Returns 'Insufficient history' as a distinct tier.
- Scores as of any chosen date and replays a full history.

Constraint: every evidence item it returns carries a resolvable source reference.

**Related:** ARCH-CMP-API, ARCH-PATH-SCORING, NFR-013, NFR-021

### ARCH-CMP-INGEST · approved · source: architecture:components.ingest

Dataset Loader: a Python module exposed both as a FastAPI endpoint and a CLI command that reads supplied FHIR bundles, claims and boosted-tree score files from S3 or a local path and stores them against the correct patient. Bad items are reported rather than aborting the file, and a repeat load replaces rather than duplicates.

Technology: Python module exposed as a FastAPI 0.115 endpoint and a CLI command.

Responsibilities:
- Reads supplied FHIR R4 bundle files, claims files and boosted-tree score files from S3 or a local path.
- Validates resource structure.
- Stores the eight used resource types and claim lines against the correct patient, with per-type counts.
- Lists skipped or rejected items with identifier and reason, without aborting the file.
- Makes a repeat load replace rather than duplicate.
- Rejects claims whose patient identifier matches no loaded patient.
- Writes an ingest run log with counts, failures and elapsed time.

**Related:** ARCH-CMP-API, ARCH-CMP-OBJECTSTORE, ARCH-PATH-INGEST, ARCH-API-INGEST

### ARCH-CMP-WORKER · approved · source: architecture:components.worker

Background Evaluation Worker: a Python RQ worker running the same codebase as the API, consuming jobs from Redis. It runs full-cohort evaluation runs and full-cohort loads/re-scores and writes results back to PostgreSQL so the UI polls instead of waiting.

Technology: Python RQ worker, same FastAPI 0.115 codebase (same container image as the API).

Jobs consumed from the Redis queue:
- Full-cohort evaluation runs at a chosen threshold, computing: median lead time, per-journey sensitivity, false-High rate per look-alike type, PPV re-weighted to 5% prevalence, Insufficient-history coverage, evidence-link completeness and the confusion matrix.
- Full-cohort loads and re-scores.

Results are written back to PostgreSQL so the screen polls instead of waiting.

**Related:** ARCH-CMP-QUEUE, ARCH-CMP-DB, ARCH-PATH-EVALUATION, ARCH-NODE-WORKER-SERVICE

### ARCH-CMP-DB · approved · source: architecture:components.db

Primary Database (PostgreSQL 16): stores FHIR bundles and claim documents whole as JSONB so every flag points at the untouched source item, with codes, dates, tiers, decisions and outcomes in indexed columns. It also holds accounts, sessions, links, pack versions, assessments, evidence, runs and the audit log, and is encrypted at rest.

Technology: PostgreSQL 16.

Storage model:
- FHIR bundles and claim documents stored whole as JSONB so every flag points at the untouched source item.
- Codes, dates, tiers, decisions and outcomes held in indexed columns for a fast worklist and date-bounded point-in-time replay.

Also holds: accounts, sessions, access links, condition pack versions, assessments, evidence, criteria results, ingest and evaluation runs, and the audit log.

Encrypted at rest.

**Related:** ARCH-TECH-DATABASE, ARCH-NODE-DATABASE, NFR-013

### ARCH-CMP-QUEUE · approved · source: architecture:components.queue

Job Queue (Redis 7, redis:7-alpine container): holds background job records for cohort evaluation and full-cohort loads so a minutes-long run never blocks the UI or the 60-second ingest-to-summary demo.

Technology: Redis 7 (redis:7-alpine container).

Purpose: holds background job records for cohort evaluation and full-cohort loads so a minutes-long run never blocks the UI or the 60-second ingest-to-summary demo.

**Related:** ARCH-CMP-WORKER, ARCH-TECH-QUEUE, ARCH-NODE-QUEUE, NFR-003

### ARCH-CMP-OBJECTSTORE · approved · source: architecture:components.objectstore

File Storage (Amazon S3): holds the uploaded synthetic FHIR bundles, claims files and score files plus the server-rendered referral-packet PDFs, keeping binaries out of the database and surviving a demo-environment restart.

Technology: Amazon S3.

Contents: uploaded synthetic FHIR bundles, claims files and score files; server-rendered referral-packet PDFs.

Controls: server-side encrypted, private, access only through time-limited pre-signed URLs issued by the API.

Rationale as stated: binaries stay out of the database and survive a demo-environment restart.

**Related:** ARCH-TECH-FILE-STORAGE, ARCH-NODE-OBJECT-STORE

### ARCH-CMP-LLM · approved · source: architecture:components.llm

Narrative Fluency Pass (Anthropic Claude API): an optional external rewrite of template-generated prose for the patient health story, visit-prep questions and clinician wording. It never sets a tier, never selects evidence and never introduces a clinical claim.

Technology: Anthropic (Claude) API — external SaaS.

Scope: optional rewrite of template-generated prose only (patient health story, visit-prep questions, clinician wording).

Hard limits: never sets a tier, never selects evidence, never introduces a clinical claim.

Fallback: if disabled or unkeyed, or on failure or timeout, the backend returns the full template text and logs the failure. The API key is held in Secrets Manager as <your-anthropic-api-key>.

**Related:** ARCH-TECH-AI-PROVIDER, ARCH-PATH-PORTAL, ARCH-NODE-ANTHROPIC-API, NFR-019

### ARCH-PATH-INGEST · approved · source: architecture:critical_path.ingest_to_summary

Critical path: dataset ingest to rendered case summary in under 60 seconds. The loader validates and stores a patient's bundle, claims and score files, the timeline builder merges records, claims and intake into one dated list, and the engine scores the patient before the case summary is served.

Steps as stated:
1. Operator uploads or points at a patient's bundle, claims and score files.
2. The loader validates and stores resources and claim lines against the patient, skipping and reporting bad items without aborting, replacing on re-load.
3. The timeline builder merges records, claims and intake into one dated list, coalescing an encounter and a claim line for the same service, date and provider into a single item carrying both source tags.
4. Unreachable history and gaps of 12 months or more are marked.
5. The engine scores the patient and the case summary is served.
6. Elapsed time is written to the ingest run log.

Motivating requirement named in the input: NFR-001 (ingest-to-summary under 60 seconds).

**Related:** ARCH-CMP-INGEST, ARCH-CMP-ENGINE, ARCH-API-INGEST, NFR-001

### ARCH-PATH-SCORING · approved · source: architecture:critical_path.point_in_time_scoring

Critical path: point-in-time scoring with the condition pack and evidence links. The engine uses only data dated on or before the as-of date, evaluates ASAS/SPARTAN, matches radiology phrases deterministically, applies counter-evidence and look-alike rules, and combines the imported boosted-tree score by the pack's combination rule.

Steps as stated:
1. Load the active condition pack version.
2. Select only records, claims and intake answers dated on or before the as-of date.
3. Detect signal-map signals.
4. Evaluate ASAS entry criteria and SPARTAN points.
5. Run deterministic radiology phrase matching, keeping the verbatim sentence.
6. Apply counter-evidence and look-alike rules.
7. Combine the imported boosted-tree score by the pack's combination rule.
8. Return a tier, which is 'Insufficient history' when reachable history is below the pack's sufficiency threshold.

Guarantees: every evidence item carries a reference to a FHIR resource, claim line, intake answer or quoted sentence; re-running with the same inputs produces an identical result (NFR-021).

**Related:** ARCH-CMP-ENGINE, ARCH-API-CLINICAL, NFR-021

### ARCH-PATH-CLINICIAN · approved · source: architecture:critical_path.worklist_summary_drilldown

Critical path: clinician worklist, one-page case summary and one-click drill-down. Rows are ordered High, Moderate, Insufficient history, Low, and selecting any evidence item, criterion or imaging finding resolves its source in a single call and returns to the same scroll position.

Steps as stated:
1. A signed-in clinician opens the worklist, ordered High, Moderate, Insufficient history, Low, with a one-line reason, reachable span and intake status on each row.
2. Selecting a row — or opening a valid share link — loads the one-page case summary.
3. Selecting any evidence item, criterion or imaging finding resolves its source reference in a single call.
4. A drill-down panel opens showing the raw resource, claim line, intake answer or report text, with the matched sentence highlighted.
5. Closing the panel returns to the same scroll position.

Motivating requirements named in the input: NFR-013 (evidence linking), NFR-015.

**Related:** ARCH-CMP-WEB, ARCH-API-CLINICAL, ARCH-API-SOURCES, NFR-013, NFR-015

### ARCH-PATH-AUTH · approved · source: architecture:critical_path.auth_session_roles

Critical path: sign-in, opaque session token and server-side role enforcement. The API checks a bcrypt password hash, answers identically for an unknown email and a wrong password, stores only the token hash with an idle-expiry timestamp, and enforces roles on every route.

Steps and rules as stated:
- Sign-in checks the email and bcrypt password hash; an unknown email and a wrong password get the same answer.
- On success the API mints a high-entropy opaque token, stores only its hash with an idle-expiry timestamp, and returns the token in the response body.
- The SPA keeps the token and sends `Authorization: Bearer` on every call.
- Every request refreshes `last_activity_at`; a request is refused once idle expiry passes, on sign-out, or when the account is deactivated.
- A seeded account still holding the placeholder password <set-at-first-login> must set a new password before any patient data is returned.
- Role checks run server-side on every route, so a demo-viewer hitting a clinician path by direct address gets no data.

Motivating requirements named in the input: NFR-005, NFR-006, NFR-007.

**Related:** ARCH-API-AUTH, ARCH-DATA-IDENTITY, NFR-005, NFR-006, NFR-007

### ARCH-PATH-EVALUATION · approved · source: architecture:critical_path.background_cohort_evaluation

Critical path: background full-cohort evaluation at a chosen threshold. The API records a run row, enqueues the job on Redis and returns immediately; the worker replays the engine across the labelled cohort and writes the metrics back, and the UI polls the run.

Steps as stated:
1. A clinical engineer starts an evaluation run at a chosen threshold.
2. The API records a run row, enqueues the job on Redis and returns immediately.
3. The worker replays the engine across the labelled cohort and computes: median lead time, per-journey sensitivity, false-High rate per look-alike type, PPV re-weighted to 5% prevalence, Insufficient-history coverage, evidence-link completeness, and the confusion matrix with the patient ids behind each cell.
4. Results are written back with the dataset and pack versions.
5. The UI polls the run until it is complete, so neither the screen nor a live ingest-to-summary demo is blocked.

Motivating requirements named in the input: NFR-003, NFR-023.

**Related:** ARCH-CMP-WORKER, ARCH-CMP-QUEUE, ARCH-API-EVALUATION, NFR-003, NFR-023

### ARCH-PATH-PORTAL · approved · source: architecture:critical_path.patient_portal

Critical path: patient invite link, intake and visit prep with template-first narrative. The link token is hashed and checked for expiry and revocation, access is scoped to one patient with no sign-in, and the health story and visit prep carry no risk tier, score or named disease.

Steps and rules as stated:
1. The patient opens an unguessable invite link on a phone.
2. The API hashes the token, checks expiry and revocation, scopes access to that one patient, and returns the health story with no sign-in, no risk tier, no score and no named disease.
3. Intake serves one question per screen with a 'why we ask' note and resumes at the next unanswered question.
4. Answers are stored as 'You told us' facts and feed the engine.
5. Visit prep is generated from templates over engine output and only then, if enabled and keyed, passed to Claude for wording.
6. On disabled, missing key, failure or timeout, the full template text is returned and the failure is logged.

Motivating requirements named in the input: NFR-011, NFR-019.

**Related:** ARCH-CMP-LLM, ARCH-API-PORTAL, ARCH-DATA-ACCESS-LINKS, NFR-011, NFR-019

### ARCH-DATA-IDENTITY · approved · source: architecture:entities (users, sessions, access_links)

Data model — identity and access. Three tables hold pre-seeded accounts, server-side sessions keyed by a token hash, and hashed invite/share link tokens scoped to a single patient.

- users: id, email, password_hash, must_set_password, role, display_name, is_active, created_at
- sessions: id, user_id, token_hash, created_at, last_activity_at, idle_expires_at, revoked_at
- access_links: id, patient_id, kind, token_hash, created_by_user_id, expires_at, revoked_at, created_at

Notes from the input: only hashes of session and link tokens are stored; `must_set_password` supports the seeded placeholder <set-at-first-login> rule; `idle_expires_at` and `revoked_at` carry idle expiry and sign-out/revocation.

**Related:** ARCH-CMP-DB, ARCH-PATH-AUTH, ARCH-PATH-PORTAL

### ARCH-DATA-SOURCE · approved · source: architecture:entities (patients, fhir_resources, claim_lines, intake_answers, model_scores, timeline_items, timeline_gaps)

Data model — patients, source records and the merged timeline. Loaded FHIR resources, claim lines, intake answers and imported model scores sit alongside the derived timeline items and gaps, each carrying its source tags and references.

- patients: id, dataset_patient_id, display_name, birth_date, persona_key, cohort_label, simulated_diagnosis_date, earliest_reachable_date, dataset_version, is_synthetic
- fhir_resources: id, patient_id, resource_type, resource_fhir_id, effective_date, primary_codes, resource, source_file, loaded_at
- claim_lines: id, patient_id, claim_line_ref, service_date, diagnosis_codes, procedure_codes, place_of_service, provider_name, provider_type, raw
- intake_answers: id, patient_id, question_key, question_text, answer_value, is_unknown, answered_at, reported_event_date
- model_scores: id, patient_id, model_name, model_version, score, imported_at
- timeline_items: id, patient_id, item_date, category, description, source_tags, source_refs, not_in_records_or_claims
- timeline_gaps: id, patient_id, kind, start_date, end_date, duration_months

Notes from the input: `resource` and `raw` hold the untouched source document as JSONB; `is_unknown` distinguishes 'I'm not sure' from a negative answer; `timeline_gaps` records unreachable history and gaps of 12 months or more.

**Related:** ARCH-CMP-INGEST, ARCH-CMP-DB, ARCH-PATH-INGEST

### ARCH-DATA-ASSESSMENT · approved · source: architecture:entities (condition_packs, risk_assessments, evidence_items, criteria_results, imaging_findings)

Data model — condition pack and scoring output. Pack versions are stored with a checksum and active flag; each assessment records the tier, scores, combination rule and threshold, with evidence items, criteria results and imaging findings hanging off it.

- condition_packs: id, name, version, content, checksum, is_active, loaded_at
- risk_assessments: id, patient_id, condition_pack_id, as_of_date, tier, rules_score, model_score, combination_rule, threshold_used, reason_line, alternatives, counter_evidence_rules_fired, what_we_need, suggested_workup, is_current, created_at
- evidence_items: id, assessment_id, polarity, signal_key, label, item_date, source_type, source_ref_id, source_tag, rank, link_resolved
- criteria_results: id, assessment_id, framework, criterion_key, status, points, resolution_hint, supporting_refs
- imaging_findings: id, patient_id, fhir_resource_id, report_date, modality, matched_phrase, quoted_sentence, char_start, char_end

Notes from the input: `as_of_date` supports point-in-time scoring and replay; `polarity` carries evidence for and against; `link_resolved` supports the evidence-link completeness metric; `char_start`/`char_end` drive the highlighted quoted sentence in drill-down.

**Related:** ARCH-CMP-ENGINE, ARCH-PATH-SCORING, NFR-013

### ARCH-DATA-CLINICIAN-ACTIONS · approved · source: architecture:entities (clinician_decisions, workup_outcomes)

Data model — clinician decisions and post-workup outcomes. Decisions are stamped with the tier shown and pack version and are never overwritten; outcomes record the previous and new tier, the rule applied and the patient update text.

- clinician_decisions: id, patient_id, assessment_id, user_id, decision, reason, tier_shown, pack_version, created_at
- workup_outcomes: id, patient_id, user_id, result, tests, previous_tier, new_tier, applied_rule, patient_update_text, recorded_at

Notes from the input: new decisions never overwrite history; a negative workup result lowers the tier by the pack's outcome rule while the previous tier is kept in history.

**Related:** ARCH-API-DECISIONS, ARCH-CMP-DB

### ARCH-DATA-OPERATIONS · approved · source: architecture:entities (ingest_runs, evaluation_runs, audit_log)

Data model — operational runs and audit. Ingest runs capture counts, failures and the measured ingest-to-summary time; evaluation runs hold the threshold, metrics and confusion matrix; the audit log records every access to patient data.

- ingest_runs: id, kind, source_file, status, counts, failures, elapsed_ms, ingest_to_summary_ms, started_at
- evaluation_runs: id, requested_by_user_id, condition_pack_id, dataset_version, threshold, status, metrics, confusion_matrix, started_at, finished_at
- audit_log: id, occurred_at, user_id, access_link_id, patient_id, action, detail, client_ip

Notes from the input: `ingest_to_summary_ms` is the measurement behind NFR-001; `audit_log.access_link_id` lets portal access via an invite link be audited alongside signed-in user access.

**Related:** ARCH-CMP-WORKER, ARCH-PATH-INGEST, ARCH-PATH-EVALUATION, NFR-001, NFR-003

### ARCH-API-AUTH · approved · source: architecture:endpoints (/api/auth/*)

API surface — authentication and session. Four routes cover sign-in with an opaque token, the forced password set for seeded accounts, immediate sign-out, and the current account/role lookup.

- POST /api/auth/login — sign in to a seeded account; returns an opaque session token in the response body; an unknown email and a wrong password return the same refusal.
- POST /api/auth/password — set a new password; required before any patient data is returned while the account still holds the placeholder <set-at-first-login>.
- POST /api/auth/logout — revoke the current session immediately so any later request with that token is refused.
- GET /api/auth/me — current account and role for the interface to display; refreshes session activity.

**Related:** ARCH-PATH-AUTH, ARCH-CMP-API, NFR-005, NFR-006, NFR-007

### ARCH-API-INGEST · approved · source: architecture:endpoints (/api/ingest/*, /api/condition-pack/*)

API surface — dataset ingest and condition pack management. Routes load bundles, claims and pre-computed boosted-tree scores, expose the ingest run log, and load/reload and report the active condition pack.

- POST /api/ingest/bundles — load one or more synthetic FHIR R4 bundle files; stores the eight used resource types per patient, reports counts per type, and lists each skipped or rejected resource with identifier and reason.
- POST /api/ingest/claims — load the synthetic claims file, linking each claim line to the same patient; unmatched patient identifiers are reported as errors and attached to no patient.
- POST /api/ingest/model-scores — import the pre-computed boosted-tree scores supplied with the dataset, recording model name and version and listing patients with no supplied score. Import only — no training capability exists.
- GET /api/ingest/runs — ingest run log with counts, failures, elapsed time and the measured ingest-to-summary time.
- POST /api/condition-pack/reload — load or reload the declarative axSpA condition pack file; a pack with an unknown field, a missing required field or an out-of-range threshold is rejected naming the field and line, and the previously loaded pack stays in force.
- GET /api/condition-pack/active — the active pack's name, version and checksum, shown on the case summary and stamped on every result.

**Related:** ARCH-CMP-INGEST, ARCH-PATH-INGEST, ARCH-DATA-OPERATIONS

### ARCH-API-CLINICAL · approved · source: architecture:endpoints (/api/worklist, /api/patients/*)

API surface — worklist, timeline, case summary, scoring and replay. These routes assemble the clinician view, score a patient as of a chosen date and replay the engine across a history.

- GET /api/worklist — patients ordered High, Moderate, Insufficient history, Low with the one-line reason, reachable history span, intake completeness, current tier and last-scored date; supports status filter and name or identifier search with a matching count.
- GET /api/patients/{patient_id}/timeline — merged chronological timeline with source tags, merged record-plus-claim items, category filter with hidden-item count, unreachable-history bands, gaps of 12 months or more, and the reachability header.
- GET /api/patients/{patient_id}/case-summary — one-page summary: tier, as-of date, pack version, up to five top evidence items, evidence against (explicitly stating when none was found), conflicting labels, ASAS/SPARTAN criteria met / not met / unknown, named alternatives, suggested workup with reasoning or a 'what we need' list, and the synthetic-data label. States a consideration, never a diagnosis, and exposes no ordering, prescribing, scheduling or billing action.
- POST /api/patients/{patient_id}/score — score the patient as of a chosen date using only data on or before it; deterministic for the same patient and date.
- GET /api/patients/{patient_id}/replay — replay the engine across the history: the actual timeline against the earliest date each tier would first have fired with the evidence present then, the lead time against the simulated diagnosis date, and the facts nobody connected, each linked to its source.

**Related:** ARCH-PATH-CLINICIAN, ARCH-PATH-SCORING, ARCH-CMP-ENGINE

### ARCH-API-SOURCES · approved · source: architecture:endpoints (/api/sources/{source_type}/{source_ref_id})

API surface — single-call source resolution. One route resolves any evidence item, criterion or imaging finding to its underlying source item for the drill-down panel.

- GET /api/sources/{source_type}/{source_ref_id} — resolves any evidence item, criterion or imaging finding to its underlying FHIR resource, claim line, intake answer or report text in one interaction, returning date, source tag, raw values and the quoted-sentence offsets for highlighting.

**Related:** ARCH-PATH-CLINICIAN, ARCH-DATA-ASSESSMENT, NFR-013

### ARCH-API-DECISIONS · approved · source: architecture:endpoints (/api/patients/*/decisions, /api/decisions/export, /api/patients/*/outcomes, /api/patients/*/referral-packet)

API surface — decision capture, outcome capture, decision export and referral-packet PDF. Decisions are append-only, a negative outcome lowers the tier by the pack's rule, and the rendered PDF is stored in S3 and returned as a pre-signed URL.

- POST /api/patients/{patient_id}/decisions — record agree, disagree or need more info with a reason (required for disagree and need more info), stored with clinician identity, timestamp, tier shown and pack version. New decisions never overwrite history.
- GET /api/decisions/export — export all recorded decisions with reasons, patients, tiers and pack versions as a machine-readable file for later engine tuning.
- POST /api/patients/{patient_id}/outcomes — record a post-workup outcome; a negative result lowers the tier by the pack's outcome rule with the reason 'workup negative', the previous tier is kept in history, and the patient update text is generated with no tier or score in it.
- POST /api/patients/{patient_id}/referral-packet — render the referral packet PDF server-side with tier, evidence for and against, conflicting labels, criteria, alternatives, workup with reasoning, timeline, labs, imaging findings and any recorded decision, each item printed with date and source tag, plus pack version, generation date and a visible synthetic-data marker. Stored in S3 and returned as a time-limited pre-signed URL.

**Related:** ARCH-DATA-CLINICIAN-ACTIONS, ARCH-CMP-OBJECTSTORE

### ARCH-API-LINKS · approved · source: architecture:endpoints (/api/patients/*/links, /api/links/{link_id}, /api/demo/personas)

API surface — access links and the demo persona picker. Links are high-entropy, stored only as a hash, returned in plaintext once, and revocable; the demo route lists the six hero personas and issues an invite link for the selected one.

- POST /api/patients/{patient_id}/links — issue a high-entropy invite or share link for one patient with an expiry; only the token hash is stored and the plaintext token is returned once.
- DELETE /api/links/{link_id} — revoke an invite or share link so opening it returns no patient data and states the link is no longer valid.
- GET /api/demo/personas — list the six hero personas for the demo persona picker and issue a valid invite link for the selected persona.

**Related:** ARCH-DATA-IDENTITY, ARCH-PATH-PORTAL

### ARCH-API-PORTAL · approved · source: architecture:endpoints (/api/portal/{token}/*)

API surface — token-scoped patient portal. Five routes serve the health story, the next intake question, answer saving with re-score, visit prep and share-link/QR creation, all without sign-in and without any score, tier or named disease.

- GET /api/portal/{token}/health-story — patient health story for the invite-link holder only: merged dated items in plain language with source tags, gaps worded as records we could not reach, expandable summary lines and a synthetic-demonstration label. Contains no risk score, no tier and no named disease.
- GET /api/portal/{token}/intake/next — the next unanswered intake question with its 'why we ask' note and progress position, so a reopened link resumes where the patient stopped.
- POST /api/portal/{token}/intake/answers — save one intake answer, including 'I'm not sure' which is stored as unknown rather than a negative answer, and re-score the patient so the answer appears as 'You told us' evidence.
- GET /api/portal/{token}/visit-prep — plain-language account of the history, patterns worth raising with their dates, and suggested questions to ask. Template-generated; the optional Claude pass only changes wording and never the facts. No score, tier or named disease.
- POST /api/portal/{token}/share — produce a tokenised share link and the matching QR payload for the clinician case summary, and allow the patient to revoke it.

**Related:** ARCH-PATH-PORTAL, ARCH-CMP-LLM, NFR-011, NFR-019

### ARCH-API-EVALUATION · approved · source: architecture:endpoints (/api/evaluation/runs)

API surface — cohort evaluation runs. One route starts a run at a chosen threshold and returns immediately with a run id; the other is polled for the computed metrics and confusion matrix. Demo-viewer accounts are refused the start route.

- POST /api/evaluation/runs — start a full-cohort evaluation at a chosen threshold; returns immediately with a run id while the background worker computes the metrics. Refused to demo-viewer accounts.
- GET /api/evaluation/runs/{run_id} — poll an evaluation run: median lead time, per-journey sensitivity, false-High rate per look-alike type, PPV re-weighted to 5% prevalence, Insufficient-history coverage, evidence-link completeness and the confusion matrix with listable patient counts. Labelled as computed on synthetic data with the dataset and pack versions, and carrying a note that it demonstrates mechanical behaviour and not clinical accuracy.

**Related:** ARCH-PATH-EVALUATION, ARCH-CMP-WORKER, NFR-003, NFR-023

### ARCH-NODE-SPA-HOST · approved · source: architecture:deployment_node.spa_host

spa_host: Amazon S3 static website behind CloudFront, SPA origin only, serving the React 19 production build as static assets.

- Platform: Amazon S3 static website behind CloudFront (SPA origin only).
- Artefact: React 19 production build served as static assets.
- Configuration: `VITE_API_BASE_URL` baked at build time.

**Related:** ARCH-CMP-WEB, ARCH-TECH-CLOUD

### ARCH-NODE-API-SERVICE · approved · source: architecture:deployment_node.api_service

api_service: an Amazon ECS Fargate service behind an Application Load Balancer on its own HTTPS host, running FastAPI 0.115 on Uvicorn in a Python 3.12 container.

- Platform: Amazon ECS Fargate service behind an Application Load Balancer, on its own HTTPS host.
- Runtime: FastAPI 0.115 on Uvicorn, Python 3.12 container.

**Related:** ARCH-CMP-API, ARCH-TECH-CLOUD

### ARCH-NODE-WORKER-SERVICE · approved · source: architecture:deployment_node.worker_service

worker_service: an Amazon ECS Fargate service with no public ingress running the Python RQ worker from the same container image as the API.

- Platform: Amazon ECS Fargate service, no public ingress.
- Runtime: Python RQ worker, same container image as the API.

**Related:** ARCH-CMP-WORKER, ARCH-NODE-API-SERVICE

### ARCH-NODE-DATABASE · approved · source: architecture:deployment_node.database

database: Amazon RDS for PostgreSQL 16 in a US region, a single-AZ dev instance encrypted at rest with AWS KMS and taking automated daily snapshots.

- Platform: Amazon RDS for PostgreSQL, US region.
- Version: PostgreSQL 16.
- Sizing: single-AZ dev instance.
- Protection: encrypted at rest with AWS KMS; automated daily snapshots.
- Credential: <database-password>, held in AWS Secrets Manager.

**Related:** ARCH-CMP-DB, ARCH-TECH-DATABASE

### ARCH-NODE-QUEUE · approved · source: architecture:deployment_node.queue

queue: an Amazon ECS Fargate task running the redis:7-alpine container, reachable only inside the VPC.

- Platform: Amazon ECS Fargate task running the redis:7-alpine container.
- Version: Redis 7.
- Network: reachable only inside the VPC (no public ingress).

**Related:** ARCH-CMP-QUEUE, ARCH-TECH-QUEUE

### ARCH-NODE-OBJECT-STORE · approved · source: architecture:deployment_node.object_store

object_store: a private Amazon S3 bucket for dataset files and generated referral PDFs, SSE-KMS encrypted with versioning on and access only via API-issued pre-signed URLs.

- Platform: Amazon S3 bucket (dataset files and generated referral PDFs).
- Controls: private bucket, SSE-KMS encryption, versioning on.
- Access: only via pre-signed URLs issued by the API.

**Related:** ARCH-CMP-OBJECTSTORE, ARCH-TECH-FILE-STORAGE

### ARCH-NODE-SECRETS · approved · source: architecture:deployment_node.secrets

secrets: AWS Secrets Manager holds the database password, the Anthropic API key and the S3 credentials, injected into the ECS task definitions. No secret lives in an image or a repository.

- Platform: AWS Secrets Manager.
- Holds: <database-password>, <your-anthropic-api-key> and the S3 credentials.
- Delivery: injected into the ECS task definitions.
- Rule stated: no secret in an image or a repository.

**Related:** ARCH-NODE-API-SERVICE, ARCH-NODE-DATABASE, ARCH-CMP-LLM

### ARCH-NODE-OBSERVABILITY · approved · source: architecture:deployment_node.observability

observability: Amazon CloudWatch Logs and Metrics carry application logs, audit-log shipping, ingest and evaluation timings and fluency-pass failure records.

- Platform: Amazon CloudWatch Logs and Metrics.
- Collects: application logs, audit-log shipping, ingest and evaluation timings, fluency-pass failure records.

**Related:** ARCH-DATA-OPERATIONS, ARCH-CMP-LLM

### ARCH-NODE-ANTHROPIC-API · approved · source: architecture:deployment_node.anthropic_api

anthropic_api: the external Anthropic (Claude) SaaS endpoint, called only for the optional wording pass, with a timeout and template fallback.

- Platform: Anthropic (Claude) API — external SaaS endpoint.
- Called only for the optional wording pass.
- Guarded by a timeout, with fallback to the full template text.

**Related:** ARCH-CMP-LLM, ARCH-TECH-AI-PROVIDER

### ARCH-TECH-FRONTEND · approved · source: architecture:technology_decision.frontend

Decision: React 19 for the frontend, over Vue and Svelte. One codebase covers all three audiences and maps directly onto the six MVP screens already drafted.

Chosen: React 19. Alternatives considered: Vue, Svelte.

Rationale as stated:
- One codebase covers all three audiences in this design: the clinician worklist and one-page case summary where the drill-down panel opens over the summary and returns to the same scroll position; the one-question-per-screen mobile intake (Priya); and the demo viewer's side-by-side odyssey replay.
- Maps directly onto the six MVP screens already drafted.
- Built as a Vite SPA, deployed as static assets on its own origin, reading the API host from `VITE_API_BASE_URL`.

**Related:** ARCH-CMP-WEB, ARCH-NODE-SPA-HOST

### ARCH-TECH-BACKEND · approved · source: architecture:technology_decision.backend

Decision: FastAPI 0.115 (Python) for the backend, over Django REST Framework and Flask. The design is dominated by arithmetic and evidence work that is cheapest to write in Python and readable by a clinical informaticist.

Chosen: FastAPI 0.115 (Python). Alternatives considered: Django REST Framework, Flask.

Rationale as stated:
- The heart of the design is arithmetic and evidence — replaying the condition pack as of every date in a history, importing boosted-tree scores, computing the confusion matrix, per-journey sensitivity and PPV re-weighted to 5% prevalence — and Python is where that is cheapest to write and easiest for a clinical informaticist to read.
- The same process also runs the deterministic radiology phrase matcher, the template narrative, the optional Claude pass and the server-side referral-packet PDF.
- It shares its container image with the RQ worker.

**Related:** ARCH-CMP-API, ARCH-CMP-ENGINE, ARCH-CMP-WORKER

### ARCH-TECH-DATABASE · approved · source: architecture:technology_decision.database

Decision: PostgreSQL 16, over MongoDB and SQLite. JSONB holds whole FHIR bundles and claim lines so every evidence item points at the untouched source, while hard-queried fields sit in indexed columns; one database covers both shapes.

Chosen: PostgreSQL 16. Alternatives considered: MongoDB, SQLite.

Rationale as stated:
- FHIR R4 bundles and claim lines arrive as nested JSON and are stored whole in JSONB, so every evidence item points back at the untouched source item — the 100%-evidence-linked success metric (NFR-013).
- The parts queried hard (codes, dates, tiers, decisions, outcomes) sit in indexed columns so the worklist sorts fast and the point-in-time replay scans a history by date.
- One database covers both shapes and also carries accounts, sessions, hashed link tokens, pack versions, evaluation runs and the audit log.

**Related:** ARCH-CMP-DB, ARCH-NODE-DATABASE, NFR-013

### ARCH-TECH-CLOUD · approved · source: architecture:technology_decision.cloud

Decision: AWS, over Google Cloud and Azure. US-region hosting with signed agreements and an audit trail keeps a later SOC 2 / HITRUST conversation open without re-platforming, and gives a small always-on environment advisors and investors can open on a link.

Chosen: AWS. Alternatives considered: Google Cloud, Azure.

Rationale as stated:
- US-region hosting with the signed agreements and audit trail that keep the later SOC 2 / HITRUST conversation open without re-platforming (NFR-014).
- A small always-on environment advisors and investors can open on a link.
- Service mapping: S3 and CloudFront for the SPA; ECS Fargate for the API and worker; RDS for PostgreSQL 16 so nobody babysits a database before a demo; S3 for dataset files and PDFs; Secrets Manager for keys; CloudWatch for the ingest timings and fluency-pass failures.

Note for a human to confirm: SOC 2 / HITRUST is named here as a future readiness goal, not as a certification achieved in this proof of concept.

**Related:** ARCH-NODE-SPA-HOST, ARCH-NODE-API-SERVICE, ARCH-NODE-DATABASE, ARCH-NODE-SECRETS, ARCH-NODE-OBSERVABILITY, NFR-014

### ARCH-TECH-QUEUE · approved · source: architecture:technology_decision.queue

Decision: Redis for the job queue, over AWS SQS and a PostgreSQL-backed job table. It carries full-cohort evaluation jobs and loads so a minutes-long run never blocks the engineer's screen or the 60-second ingest-to-summary demo.

Chosen: Redis. Alternatives considered: AWS SQS, PostgreSQL-backed job table.

Rationale as stated:
- Carries the full-cohort evaluation jobs and full-cohort loads so a minutes-long run never blocks the engineer's screen or the 60-second ingest-to-summary demo (NFR-003).
- Run as the approved redis:7-alpine container inside the VPC with no public ingress.

**Related:** ARCH-CMP-QUEUE, ARCH-NODE-QUEUE, NFR-003

### ARCH-TECH-FILE-STORAGE · approved · source: architecture:technology_decision.file_storage

Decision: Amazon S3 for file storage, over a local container volume and PostgreSQL large objects. Binaries stay out of the database and survive a demo-environment restart.

Chosen: Amazon S3. Alternatives considered: local container volume, PostgreSQL large objects.

Rationale as stated:
- Holds the uploaded synthetic bundles, claims and score files and the server-rendered referral-packet PDFs, so binaries stay out of the database and survive a demo-environment restart.
- Private bucket with SSE-KMS encryption, reached only through short-lived pre-signed URLs issued by the API after a role check and an audit entry.

**Related:** ARCH-CMP-OBJECTSTORE, ARCH-NODE-OBJECT-STORE, ARCH-API-DECISIONS

### ARCH-TECH-AI-PROVIDER · approved · source: architecture:technology_decision.ai_provider

Decision: Anthropic (Claude) as AI provider, over template-only output with no model and over OpenAI. It is used only for the optional fluency pass over template-generated prose, and its output is compared against the template before display.

Chosen: Anthropic (Claude). Alternatives considered: template-only output with no model, OpenAI.

Rationale and constraints as stated:
- Used only for the optional fluency pass over template-generated prose — the health story, the visit-prep questions and the clinician wording.
- It never sets a tier, never picks evidence and never introduces a clinical claim.
- The facts, dates, patterns and questions are compared against the template output before display.
- On disabled, missing key, failure or timeout, the full template text is returned and the failure is logged.

**Related:** ARCH-CMP-LLM, ARCH-NODE-ANTHROPIC-API, NFR-019
<!-- sdlc:auto:end narrative -->

<!-- sdlc:auto:start building-blocks -->
## Building Block View

| ID | Name | Technology | Responsibility | Depends on |
|---|---|---|---|---|
| web | DiagnosAI Web App | React 19 | Single responsive SPA for all three audiences: clinician worklist and one-page case summary with drill-down panels, decision and outcome capture, referral-packet download, mobile patient health story, one-question-per-screen intake, visit prep with share link and QR, odyssey replay for demo viewers and the internal evaluation view for clinical engineers. Stores the opaque session token and sends it as Authorization: Bearer on every call. Reads the API base URL from VITE_API_BASE_URL. | api |
| api | DiagnosAI API | FastAPI 0.115 (Python) | HTTP API and the only writer to the database. Handles sign-in and opaque session tokens, role checks for clinician and demo_viewer, invite and share link resolution, worklist and case-summary assembly, timeline merge and gap detection, drill-down to source items, decision and outcome capture, template-generated narratives with the optional Claude fluency pass, server-rendered referral-packet PDF, enqueuing cohort evaluation jobs, and audit logging of every access to patient data. | db, engine, ingest, queue, objectstore, llm |
| engine | Condition Pack Scoring Engine | Python module served by FastAPI 0.115 | Framework-free Python package inside the backend. Loads and validates the declarative axSpA condition pack file, detects signal-map signals across records, claims and intake, evaluates ASAS entry criteria and SPARTAN points, runs deterministic radiology phrase matching with the quoted sentence, applies counter-evidence and look-alike rules and names alternatives, combines the imported boosted-tree score by the pack's combination rule, returns 'Insufficient history' as a distinct tier, scores as of any chosen date and replays a full history. Every evidence item it returns carries a resolvable source reference. | db |
| ingest | Dataset Loader | Python module exposed as a FastAPI 0.115 endpoint and a CLI command | Reads the supplied FHIR R4 bundle files, claims files and boosted-tree score files from S3 or a local path, validates resource structure, stores the eight used resource types and claim lines against the correct patient with per-type counts, lists skipped or rejected items with identifier and reason without aborting the file, makes a repeat load replace rather than duplicate, rejects claims whose patient identifier matches no loaded patient, and writes an ingest run log with counts, failures and elapsed time. | db, objectstore |
| worker | Background Evaluation Worker | Python RQ worker (same FastAPI 0.115 codebase) | Consumes jobs from the Redis queue: full-cohort evaluation runs at a chosen threshold (median lead time, per-journey sensitivity, false-High rate per look-alike type, PPV re-weighted to 5% prevalence, Insufficient-history coverage, evidence-link completeness, confusion matrix) and full-cohort loads and re-scores. Writes results back to PostgreSQL so the screen polls instead of waiting. | db, queue, engine, ingest |
| db | Primary Database | PostgreSQL 16 | Stores FHIR bundles and claim documents whole as JSONB so every flag points at the untouched source item, with codes, dates, tiers, decisions and outcomes in indexed columns for a fast worklist and date-bounded point-in-time replay. Also holds accounts, sessions, access links, condition pack versions, assessments, evidence, criteria results, ingest and evaluation runs and the audit log. Encrypted at rest. | — |
| queue | Job Queue | Redis 7 (redis:7-alpine container) | Holds background job records for cohort evaluation and full-cohort loads so a minutes-long run never blocks the UI or the 60-second ingest-to-summary demo. | — |
| objectstore | File Storage | Amazon S3 | Holds the uploaded synthetic FHIR bundles, claims files and score files, and the server-rendered referral-packet PDFs, so binaries stay out of the database and survive a demo-environment restart. Server-side encrypted, private, access only through time-limited pre-signed URLs issued by the API. | — |
| llm | Narrative Fluency Pass | Anthropic (Claude) API | Optional external rewrite of template-generated prose (patient health story, visit-prep questions, clinician wording). Never sets a tier, never selects evidence and never introduces a clinical claim. Disabled or unkeyed, or on failure or timeout, the backend returns the full template text and logs the failure. | — |

```mermaid
graph TD
  c_web["DiagnosAI Web App"]
  c_api["DiagnosAI API"]
  c_engine["Condition Pack Scoring Engine"]
  c_ingest["Dataset Loader"]
  c_worker["Background Evaluation Worker"]
  c_db["Primary Database"]
  c_queue["Job Queue"]
  c_objectstore["File Storage"]
  c_llm["Narrative Fluency Pass"]
  c_web --> c_api
  c_api --> c_db
  c_api --> c_engine
  c_api --> c_ingest
  c_api --> c_queue
  c_api --> c_objectstore
  c_api --> c_llm
  c_engine --> c_db
  c_ingest --> c_db
  c_ingest --> c_objectstore
  c_worker --> c_db
  c_worker --> c_queue
  c_worker --> c_engine
  c_worker --> c_ingest
```
<!-- sdlc:auto:end building-blocks -->

<!-- sdlc:auto:start runtime -->
## Runtime View

### Dataset ingest to rendered case summary under 60 seconds

Operator uploads or points at a patient's bundle, claims and score files. The loader validates and stores resources and claim lines against the patient, skipping and reporting bad items without aborting, replacing on re-load. The timeline builder merges records, claims and intake into one dated list, coalescing an encounter and a claim line for the same service, date and provider into one item with both source tags, and marks unreachable history and gaps of 12 months or more. The engine then scores the patient and the case summary is served. Elapsed time is written to the ingest run log (NFR-001).

- **Components:** api, ingest, engine, db, objectstore
- **Modules:** ingest/bundle_loader.py, ingest/claims_loader.py, ingest/score_import.py, timeline/merge.py, timeline/gaps.py, ingest/run_log.py
- **Key functions:** load_bundle(file_ref, dataset_version) -> IngestRunResult, validate_resource(resource) -> ValidationOutcome, upsert_fhir_resource(patient_id, resource), load_claims(file_ref) -> IngestRunResult, import_model_scores(file_ref) -> ScoreImportResult, build_timeline(patient_id) -> list[TimelineItem], coalesce_encounter_and_claim(items) -> list[TimelineItem], detect_gaps(items, min_months=12) -> list[TimelineGap], record_ingest_run(kind, counts, failures, elapsed_ms)

```mermaid
sequenceDiagram
  participant OP as Demo operator
  participant WEB as Web App
  participant API as DiagnosAI API
  participant S3 as File Storage
  participant ING as Dataset Loader
  participant DB as PostgreSQL 16
  participant ENG as Scoring Engine
  OP->>WEB: upload bundle, claims and score files
  WEB->>API: POST /api/ingest/bundles with Bearer token
  API->>S3: put dataset files
  API->>ING: load_bundle(file_ref)
  ING->>DB: upsert resources by patient and resource id
  ING-->>API: counts per type plus skipped items with reasons
  API->>ING: load_claims(file_ref)
  ING->>DB: insert claim lines linked to the same patient
  API->>ING: import_model_scores(file_ref)
  ING->>DB: store score with model name and version
  API->>DB: build_timeline and detect_gaps - store timeline items
  API->>ENG: score_patient(patient_id, as_of=today)
  ENG->>DB: persist assessment, evidence and criteria results
  API->>DB: record_ingest_run with elapsed milliseconds
  API-->>WEB: ingest summary with elapsed time
  WEB->>API: GET /api/patients/{id}/case-summary
  API-->>WEB: tier, evidence, criteria, workup - rendered under 60 seconds
```

### Point-in-time scoring with the condition pack and evidence links

The engine loads the active pack version, selects only records, claims and intake answers dated on or before the as-of date, detects signal-map signals, evaluates ASAS and SPARTAN, runs deterministic radiology phrase matching keeping the verbatim sentence, applies counter-evidence and look-alike rules, combines the imported boosted-tree score by the pack's combination rule, and returns a tier that is 'Insufficient history' when reachable history is below the pack's sufficiency threshold. Every evidence item carries a reference to a FHIR resource, claim line, intake answer or quoted sentence. Re-running with the same inputs produces an identical result (NFR-021).

- **Components:** engine, db, api
- **Modules:** engine/pack_loader.py, engine/signals.py, engine/criteria.py, engine/radiology.py, engine/counter_evidence.py, engine/combine.py, engine/replay.py
- **Key functions:** load_pack(path) -> ConditionPack \| PackValidationError(field, line), gather_facts(patient_id, as_of) -> FactSet, detect_signals(facts, pack) -> list[Signal], evaluate_criteria(facts, pack) -> list[CriterionResult], extract_radiology_findings(report_text, pack.phrases) -> list[Finding], apply_counter_evidence(signals, pack) -> TierAdjustment, combine_with_model_score(rules_score, model_score, pack.combination) -> Tier, check_sufficiency(facts, pack.sufficiency) -> bool, score_patient(patient_id, as_of) -> Assessment, replay_history(patient_id) -> ReplayResult(first_moderate_date, first_high_date, lead_time)

```mermaid
sequenceDiagram
  participant API as DiagnosAI API
  participant ENG as Scoring Engine
  participant DB as PostgreSQL 16
  API->>ENG: score_patient(patient_id, as_of)
  ENG->>DB: load active condition pack version
  ENG->>DB: select resources, claims and intake dated on or before as_of
  ENG->>ENG: detect_signals across all three sources
  ENG->>ENG: extract_radiology_findings with verbatim sentence
  ENG->>ENG: evaluate_criteria - met, not met or unknown
  ENG->>ENG: apply_counter_evidence and name look-alike alternatives
  ENG->>DB: read imported boosted-tree score if present
  ENG->>ENG: combine_with_model_score by the pack rule
  ENG->>ENG: check_sufficiency - returns Insufficient history when below threshold
  ENG->>DB: persist assessment, evidence items with source refs, criteria results
  ENG-->>API: tier, as-of date, pack version, evidence and criteria
```

### Clinician worklist, case summary and one-click drill-down

A signed-in clinician opens the worklist ordered High, Moderate, Insufficient history, Low, with a one-line reason, reachable span and intake status on each row. Selecting a row, or opening a valid share link, loads the one-page case summary. Selecting any evidence item, criterion or imaging finding resolves its source reference in a single call and opens a drill-down panel showing the raw resource, claim line, intake answer or report text with the matched sentence highlighted, then returns to the same scroll position (NFR-013, NFR-015).

- **Components:** web, api, db, engine
- **Modules:** api/routers/worklist.py, api/routers/cases.py, api/routers/sources.py, web/pages/Worklist.tsx, web/pages/CaseSummary.tsx, web/components/DrillDownPanel.tsx
- **Key functions:** list_worklist(filters, search) -> WorklistPage, build_reason_line(assessment) -> str, get_case_summary(patient_id) -> CaseSummary, resolve_source(source_type, source_ref_id) -> SourceDetail, check_evidence_link_completeness(cohort) -> CompletenessReport, write_audit(user_id, patient_id, action)

```mermaid
sequenceDiagram
  participant DR as Clinician
  participant WEB as Web App
  participant API as DiagnosAI API
  participant DB as PostgreSQL 16
  DR->>WEB: open worklist
  WEB->>API: GET /api/worklist with Authorization Bearer token
  API->>DB: select current assessments ordered by tier rank
  API-->>WEB: rows with tier, reason line, reachable span, intake status
  DR->>WEB: select a row
  WEB->>API: GET /api/patients/{id}/case-summary
  API->>DB: load assessment, evidence, criteria, alternatives, workup
  API->>DB: write audit entry for patient access
  API-->>WEB: one-page summary payload with source refs
  DR->>WEB: click an imaging finding
  WEB->>API: GET /api/sources/{source_type}/{source_ref_id}
  API->>DB: fetch raw JSONB resource or claim line
  API-->>WEB: raw values, date, source tag, quoted sentence offsets
  WEB-->>DR: drill-down panel opens - closing returns to the same position
```

### Sign-in, opaque session token and role enforcement

Sign-in checks the email and bcrypt password hash and answers identically for an unknown email and a wrong password. On success the API mints a high-entropy opaque token, stores only its hash with an idle-expiry timestamp, and returns the token in the response body; the SPA keeps it and sends Authorization: Bearer on every call. Every request refreshes last_activity_at and is refused once idle expiry passes, on sign-out or when the account is deactivated. A seeded account still holding the placeholder password <set-at-first-login> must set a new password before any patient data is returned. Role checks run server-side on every route, so a demo-viewer hitting a clinician path by direct address gets no data (NFR-005, NFR-006, NFR-007).

- **Components:** web, api, db
- **Modules:** api/auth/sessions.py, api/auth/passwords.py, api/auth/dependencies.py, web/auth/session.ts
- **Key functions:** sign_in(email, password) -> SessionToken \| AccessRefused, mint_opaque_token() -> str, resolve_session(bearer_token) -> Session \| None, require_role(session, role), set_initial_password(user_id, new_password), sign_out(session_id), revoke_sessions_for_user(user_id)

```mermaid
sequenceDiagram
  participant U as User
  participant WEB as Web App
  participant API as DiagnosAI API
  participant DB as PostgreSQL 16
  U->>WEB: enter email and password
  WEB->>API: POST /api/auth/login
  API->>DB: load account and verify bcrypt hash
  API->>DB: insert session with token hash and idle expiry
  API-->>WEB: opaque token in response body plus role and must_set_password
  WEB->>WEB: store token - send Authorization Bearer on every call
  WEB->>API: GET /api/worklist with Bearer token
  API->>DB: resolve session, check active account, check role
  API->>DB: refresh last activity timestamp
  API-->>WEB: worklist data
  U->>WEB: sign out
  WEB->>API: POST /api/auth/logout
  API->>DB: revoke session immediately
  API-->>WEB: later requests with that token are refused
```

### Background full-cohort evaluation at a chosen threshold

A clinical engineer starts an evaluation run at a threshold. The API records a run row, enqueues the job on Redis and returns immediately. The worker replays the engine across the labelled cohort, computes median lead time, per-journey sensitivity, false-High rate per look-alike type, PPV re-weighted to 5% prevalence, Insufficient-history coverage, evidence-link completeness and the confusion matrix with the patient ids behind each cell, and writes them back with the dataset and pack versions. The UI polls the run until it is complete, so neither the screen nor a live ingest-to-summary demo is blocked (NFR-003, NFR-023).

- **Components:** web, api, queue, worker, engine, db
- **Modules:** api/routers/evaluation.py, worker/jobs/cohort_eval.py, engine/metrics.py
- **Key functions:** start_evaluation(threshold, pack_version) -> EvaluationRun, enqueue(job_name, payload), run_cohort_evaluation(run_id), compute_metrics(results, threshold, prevalence=0.05) -> Metrics, build_confusion_matrix(results, threshold) -> Matrix, get_evaluation_run(run_id) -> EvaluationRun

```mermaid
sequenceDiagram
  participant ENGR as Clinical engineer
  participant WEB as Web App
  participant API as DiagnosAI API
  participant Q as Redis Queue
  participant WK as Evaluation Worker
  participant DB as PostgreSQL 16
  ENGR->>WEB: set threshold and run evaluation
  WEB->>API: POST /api/evaluation/runs with Bearer token
  API->>DB: insert evaluation run as queued
  API->>Q: enqueue cohort evaluation job
  API-->>WEB: run id returned immediately
  WK->>Q: pick up job
  WK->>DB: score each labelled patient at the threshold
  WK->>WK: compute metrics and confusion matrix
  WK->>DB: store metrics, matrix cells, dataset and pack versions
  WEB->>API: GET /api/evaluation/runs/{id} polled while running
  API-->>WEB: metrics plus the synthetic-data and not-clinical-accuracy label
```

### Patient invite link, intake and visit prep with template-first narrative

The patient opens an unguessable invite link on a phone. The API hashes the token, checks expiry and revocation, scopes access to that one patient and returns the health story with no sign-in, no risk tier, no score and no named disease. The intake serves one question per screen with a 'why we ask' note and resumes at the next unanswered question. Answers are stored as 'You told us' facts and feed the engine. Visit prep is generated from templates over engine output and only then, if enabled and keyed, passed to Claude for wording; on disabled, missing key, failure or timeout the full template text is returned and the failure is logged (NFR-011, NFR-019).

- **Components:** web, api, engine, llm, db
- **Modules:** api/routers/patient_portal.py, api/links/tokens.py, narrative/templates.py, narrative/fluency.py, web/pages/HealthStory.tsx, web/pages/Intake.tsx, web/pages/VisitPrep.tsx
- **Key functions:** issue_link(patient_id, kind, expires_at) -> plaintext_token, resolve_link(token) -> AccessLink \| Invalid, get_health_story(patient_id) -> PatientStory, next_intake_question(patient_id) -> Question \| None, save_intake_answer(patient_id, question_key, value_or_unknown), render_visit_prep(patient_id) -> TemplateNarrative, polish(narrative) -> str  # falls back to template on failure or timeout, strip_clinical_disclosures(narrative) -> str

```mermaid
sequenceDiagram
  participant PT as Patient on phone
  participant WEB as Web App
  participant API as DiagnosAI API
  participant DB as PostgreSQL 16
  participant ENG as Scoring Engine
  participant AI as Claude
  PT->>WEB: open invite link
  WEB->>API: GET /api/portal/{token}/health-story
  API->>DB: hash token, check expiry and revocation, scope to one patient
  API-->>WEB: merged story with source tags and unreachable-history bands, no tier
  PT->>WEB: start intake
  WEB->>API: GET /api/portal/{token}/intake/next
  API-->>WEB: one question with a why we ask note and progress
  PT->>WEB: answer or choose I am not sure
  WEB->>API: POST /api/portal/{token}/intake/answers
  API->>DB: store answer as You told us fact
  API->>ENG: re-score patient with the new answers
  PT->>WEB: open visit prep
  WEB->>API: GET /api/portal/{token}/visit-prep
  API->>API: render templates from engine output
  API->>AI: optional wording pass when enabled and keyed
  AI-->>API: reworded prose, or timeout
  API-->>WEB: template text on any failure - facts, dates and questions unchanged
```
<!-- sdlc:auto:end runtime -->

<!-- sdlc:auto:start deployment-view -->
## Deployment View

| Name | Service | Runtime | Scaling | Environment |
|---|---|---|---|---|
| spa_host | Amazon S3 static website behind CloudFront (SPA origin only) | React 19 production build served as static assets, VITE_API_BASE_URL baked at build time | CDN edge, no scaling decisions needed | dev |
| api_service | Amazon ECS Fargate service behind an Application Load Balancer on its own HTTPS host | FastAPI 0.115 on Uvicorn, Python 3.12 container | 1-2 tasks, 1 vCPU / 2 GB - sized for a few thousand patients and under 20 concurrent users (NFR-004) | dev |
| worker_service | Amazon ECS Fargate service (no public ingress) | Python RQ worker, same container image as the API | 1 task, scale to 2 for a long cohort run | dev |
| database | Amazon RDS for PostgreSQL in a US region | PostgreSQL 16, single-AZ dev instance, encrypted at rest with AWS KMS, automated daily snapshots | db.t4g.medium, vertical only | dev |
| queue | Amazon ECS Fargate task running the redis:7-alpine container, reachable only inside the VPC | Redis 7 | 1 task, no replication (PoC) | dev |
| object_store | Amazon S3 bucket (dataset files and generated referral PDFs) | Private bucket, SSE-KMS encryption, versioning on, access only via pre-signed URLs issued by the API | managed | dev |
| secrets | AWS Secrets Manager | Holds <database-password>, <your-anthropic-api-key> and the S3 credentials, injected into the ECS task definitions - no secret in an image or a repository | managed | dev |
| observability | Amazon CloudWatch Logs and Metrics | Application logs, audit-log shipping, ingest and evaluation timings, fluency-pass failure records | managed, 30-day retention for the PoC | dev |
| anthropic_api | Anthropic (Claude) API | External SaaS endpoint called only for the optional wording pass, with a timeout and template fallback | external | dev |

| Source | Target | Protocol |
|---|---|---|
| spa_host | api_service | HTTPS (cross-origin, Authorization: Bearer opaque session token, CORS restricted to the SPA origin) |
| api_service | database | PostgreSQL over TLS inside the VPC |
| api_service | queue | RESP over the private subnet |
| api_service | object_store | HTTPS (AWS SDK, pre-signed URL issuance) |
| api_service | anthropic_api | HTTPS with timeout and template fallback |
| api_service | secrets | HTTPS (task-definition secret injection) |
| worker_service | queue | RESP over the private subnet |
| worker_service | database | PostgreSQL over TLS inside the VPC |
| worker_service | object_store | HTTPS (AWS SDK) |
| api_service | observability | HTTPS (log and metric publication) |
| worker_service | observability | HTTPS (log and metric publication) |

```mermaid
graph LR
  n_spa_host["spa_host<br/>Amazon S3 static website behind CloudFront (SPA origin only)"]
  n_api_service["api_service<br/>Amazon ECS Fargate service behind an Application Load Balancer on its own HTTPS host"]
  n_worker_service["worker_service<br/>Amazon ECS Fargate service (no public ingress)"]
  n_database["database<br/>Amazon RDS for PostgreSQL in a US region"]
  n_queue["queue<br/>Amazon ECS Fargate task running the redis:7-alpine container, reachable only inside the VPC"]
  n_object_store["object_store<br/>Amazon S3 bucket (dataset files and generated referral PDFs)"]
  n_secrets["secrets<br/>AWS Secrets Manager"]
  n_observability["observability<br/>Amazon CloudWatch Logs and Metrics"]
  n_anthropic_api["anthropic_api<br/>Anthropic (Claude) API"]
  n_spa_host -->|"HTTPS (cross-origin, Authorization: Bearer opaque session token, CORS restricted to the SPA origin)"| n_api_service
  n_api_service -->|"PostgreSQL over TLS inside the VPC"| n_database
  n_api_service -->|"RESP over the private subnet"| n_queue
  n_api_service -->|"HTTPS (AWS SDK, pre-signed URL issuance)"| n_object_store
  n_api_service -->|"HTTPS with timeout and template fallback"| n_anthropic_api
  n_api_service -->|"HTTPS (task-definition secret injection)"| n_secrets
  n_worker_service -->|"RESP over the private subnet"| n_queue
  n_worker_service -->|"PostgreSQL over TLS inside the VPC"| n_database
  n_worker_service -->|"HTTPS (AWS SDK)"| n_object_store
  n_api_service -->|"HTTPS (log and metric publication)"| n_observability
  n_worker_service -->|"HTTPS (log and metric publication)"| n_observability
```
<!-- sdlc:auto:end deployment-view -->

<!-- sdlc:auto:start decisions -->
## Architecture Decisions

| Layer | Choice | ADR |
|---|---|---|
| Frontend | React 19 | [ADR-0001](adr/frontend.md) |
| Backend | FastAPI 0.115 | [ADR-0002](adr/backend.md) |
| Database | PostgreSQL 16 | [ADR-0003](adr/database.md) |
| Cloud | AWS | [ADR-0004](adr/cloud.md) |
| Queue | Redis | [ADR-0005](adr/queue.md) |
| File storage | Amazon S3 | [ADR-0006](adr/file-storage.md) |
| AI provider | Anthropic (Claude) | [ADR-0007](adr/ai-provider.md) |
<!-- sdlc:auto:end decisions -->

<!-- sdlc:auto:start links -->
## Related Documents

- [Data Model](data-model.md)
- [API Specification](api/openapi.yaml)
- [Architecture Decision Records](adr/README.md)
<!-- sdlc:auto:end links -->
