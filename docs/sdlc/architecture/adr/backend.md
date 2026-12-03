<!-- sdlc:auto:start adr -->
# ADR-0002: Use FastAPI 0.115 for Backend

Status: Accepted  
Date: 2026-12-03

## Context and Problem Statement

Which Backend technology does the project use? Decided in architecture v1.

## Considered Options

- FastAPI 0.115
- Django REST Framework
- Flask

## Decision Outcome

Chosen option: FastAPI 0.115, because The heart of this design is arithmetic and evidence - replaying the condition pack as of every date in a history, importing boosted-tree scores, computing the confusion matrix, per-journey sensitivity and PPV re-weighted to 5% prevalence - and Python is where that is cheapest to write and easiest for a clinical informaticist to read. The same process also runs the deterministic radiology phrase matcher, the template narrative, the optional Claude pass and the server-side referral-packet PDF, and shares its image with the RQ worker.

## Consequences

The scoring engine is synchronous CPU work, so a full-cohort replay would block request workers if run inline - it is pushed to the Redis-backed worker instead (NFR-003). Pydantic validation of the condition pack gives field-level rejection messages but the field-and-line reporting needs the YAML loader to carry source positions.
<!-- sdlc:auto:end adr -->