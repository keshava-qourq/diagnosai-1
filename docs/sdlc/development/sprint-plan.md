# Sprint Plan

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start sprints -->
## Sprint 1: Sprint 1

Signed-in roles, revocable links and synthetic FHIR bundles loading into Postgres

Capacity: 20 points · Committed: 19

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-001 | Story | Load synthetic FHIR R4 bundles for a patient | 5 | backend-agent | — |
| ↳ US-001-T1 | Task | Add patients and fhir_resources schema with JSONB payload and indexed code/date columns | — | backend-agent | — |
| ↳ US-001-T2 | Task | Implement the bundle parser with per-resource validation and skip reporting | — | backend-agent | — |
| ↳ US-001-T3 | Task | Add idempotent re-load keyed on patient and resource identifier | — | backend-agent | — |
| ↳ US-001-T4 | Task | Expose the loader as both a FastAPI endpoint and a CLI command writing an ingest_runs record | — | backend-agent | — |
| US-036 | Story | Sign in to a seeded demo account | 5 | security-agent | — |
| US-037 | Story | See only what my role allows | 3 | security-agent | US-036 |
| US-038 | Story | End my session when I sign out or when it expires | 3 | security-agent | US-036 |
| US-039 | Story | Rely on unguessable, revocable patient and share links | 3 | security-agent | US-036 |

## Sprint 2: Sprint 2

Claims loaded, one merged provenance-tagged timeline, and the condition pack driving the engine from a file

Capacity: 20 points · Committed: 19

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-002 | Story | Load synthetic claims for a patient | 3 | backend-agent | US-001 |
| US-003 | Story | See all records, claims and intake answers in one merged timeline | 5 | backend-agent | US-001, US-002 |
| US-004 | Story | See where each timeline item came from | 3 | backend-agent | US-003 |
| US-007 | Story | Define the axSpA logic in an editable condition pack file | 5 | backend-agent | — |
| US-011 | Story | Combine imported boosted-tree scores with the rules result | 3 | backend-agent | US-001 |

## Sprint 3: Sprint 3

Signal detection across records, claims and intake, imaging phrase extraction, gaps visible, every flag linked to its source

Capacity: 20 points · Committed: 19

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-005 | Story | See gaps and unreachable history on the timeline | 5 | backend-agent | US-003, US-004 |
| US-008 | Story | Detect signal-map signals from records, claims and intake | 8 | backend-agent | US-003, US-007 |
| ↳ US-008-T1 | Task | Implement the code-set matcher driving all coded signals from the pack | — | backend-agent | — |
| ↳ US-008-T2 | Task | Implement the chronic-back-pain-onset and care-seeking pattern detectors | — | backend-agent | — |
| ↳ US-008-T3 | Task | Implement the medication-fill and laboratory result detectors | — | backend-agent | — |
| ↳ US-008-T4 | Task | Implement intake-answer signal detection tagged 'You told us' | — | backend-agent | — |
| US-010 | Story | Extract radiology findings from report text with the quoted sentence | 3 | backend-agent | US-001, US-007 |
| US-014 | Story | Link every flag to the source record behind it | 3 | backend-agent | US-008, US-004 |

## Sprint 4: Sprint 4

ASAS/SPARTAN criteria, Insufficient history as its own tier, point-in-time replay and look-alike counter-evidence

Capacity: 20 points · Committed: 18

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-009 | Story | Evaluate ASAS and SPARTAN referral criteria explicitly | 5 | backend-agent | US-008 |
| US-012 | Story | Show 'Insufficient history' as a distinct tier, never as Low | 3 | backend-agent | US-008, US-005, US-011 |
| US-013 | Story | Score a patient as of any chosen date | 5 | backend-agent | US-008, US-009 |
| US-015 | Story | Apply counter-evidence and look-alike rules so the tool can say 'looks like it, isn't' | 5 | backend-agent | US-008, US-009, US-010 |

## Sprint 5: Sprint 5

Clinician worklist with reason and reachable history, the one-page case summary top card, and the 60-second ingest-to-summary path proven

Capacity: 20 points · Committed: 18

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-006 | Story | Load a patient end to end within the demo performance target | 3 | backend-agent | US-001, US-002, US-024 |
| US-021 | Story | See patients sorted by status in a worklist | 5 | frontend-agent | US-012, US-015, US-037 |
| US-022 | Story | See the one-line reason and how much history is reachable on each row | 3 | backend-agent | US-021 |
| US-023 | Story | Open a case from the worklist or a shared link | 2 | frontend-agent | US-021, US-024, US-037 |
| US-024 | Story | Read the risk tier and the top evidence for it on one page | 5 | frontend-agent | US-012, US-013, US-014, US-011 |

## Sprint 6: Sprint 6

The full case summary: evidence against, criteria, alternatives, suggested workup, one-click drill-down and decision capture

Capacity: 20 points · Committed: 19

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-025 | Story | See the evidence against and conflicting labels already in the record | 3 | frontend-agent | US-024, US-015 |
| US-026 | Story | See which ASAS/SPARTAN criteria are met and which are missing | 3 | frontend-agent | US-024, US-009 |
| US-027 | Story | See named alternative diagnoses when the pattern fits something else | 2 | frontend-agent | US-025 |
| US-028 | Story | See a suggested workup with the reasoning for each item | 3 | backend-agent | US-026, US-012 |
| US-029 | Story | Drill down from any flag to its source record in one click | 5 | frontend-agent | US-024, US-014, US-010 |
| US-030 | Story | Record my decision on a flagged case | 3 | backend-agent | US-024, US-036 |

## Sprint 7: Sprint 7

Patient mobile web: invite-link entry, the health story and the ten-minute symptom intake, with the fluency pass switchable

Capacity: 20 points · Committed: 19

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-016 | Story | Open the patient side from an invite link | 3 | frontend-agent | US-039 |
| US-017 | Story | Read my health story as one organised timeline | 5 | frontend-agent | US-016, US-005 |
| US-018 | Story | Complete the symptom intake in about ten minutes | 8 | frontend-agent | US-016, US-008 |
| ↳ US-018-T1 | Task | Add the intake question set configuration and intake_answers persistence | — | backend-agent | — |
| ↳ US-018-T2 | Task | Implement the next-question and answer-submission portal endpoints with resume | — | backend-agent | — |
| ↳ US-018-T3 | Task | Build the one-question-per-screen mobile intake flow | — | frontend-agent | — |
| ↳ US-018-T4 | Task | Wire completed answers into the engine as 'You told us' evidence | — | backend-agent | — |
| US-042 | Story | Configure the optional narrative fluency pass | 3 | integration-agent | US-007 |

## Sprint 8: Sprint 8

Visit prep, sharing by link and QR, post-workup outcome with a calm patient update, referral packet PDF and setup documentation

Capacity: 20 points · Committed: 20

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-019 | Story | Get a visit-prep summary with questions to ask | 5 | backend-agent | US-018, US-042 |
| US-020 | Story | Share my case with a clinician by link or QR code | 3 | frontend-agent | US-019, US-039, US-023 |
| US-031 | Story | Record a post-workup outcome and lower the tier | 3 | backend-agent | US-030, US-022 |
| US-032 | Story | Produce a plain, non-alarming patient update after a negative workup | 2 | frontend-agent | US-031, US-017 |
| US-033 | Story | Export a referral packet for the rheumatologist | 5 | backend-agent | US-029, US-028, US-030 |
| US-040 | Story | Follow documentation to load the dataset from scratch | 2 | devops-agent | US-001, US-002, US-011, US-021 |

## Sprint 9: Sprint 9

Odyssey replay, the background cohort evaluation view, the demo runbook and confirmed PoC scale

Capacity: 20 points · Committed: 19

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-034 | Story | Watch the odyssey replay for a persona | 5 | frontend-agent | US-013, US-037, US-029 |
| US-035 | Story | Run the engine across the labelled cohort and see the PRD metrics | 8 | backend-agent | US-013, US-012, US-014, US-037 |
| ↳ US-035-T1 | Task | Add the RQ worker and Redis job wiring for cohort evaluation runs | — | devops-agent | — |
| ↳ US-035-T2 | Task | Implement the cohort metric computation at a given threshold | — | backend-agent | — |
| ↳ US-035-T3 | Task | Implement the confusion matrix with per-cell patient listing | — | backend-agent | — |
| ↳ US-035-T4 | Task | Build the evaluation screen with the threshold control and synthetic-data labelling | — | frontend-agent | — |
| US-041 | Story | Run the demo from a runbook covering the seven journeys | 3 | qa-agent | US-040, US-034, US-032, US-033 |
| US-043 | Story | Meet the proof-of-concept scale and responsiveness targets | 3 | qa-agent | US-021, US-024, US-034, US-006 |

## Unscheduled

_Nothing unscheduled._
<!-- sdlc:auto:end sprints -->
