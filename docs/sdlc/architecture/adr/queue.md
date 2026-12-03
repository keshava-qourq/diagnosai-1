<!-- sdlc:auto:start adr -->
# ADR-0005: Use Redis for Queue

Status: Accepted  
Date: 2026-12-03

## Context and Problem Statement

Which Queue technology does the project use? Decided in architecture v1.

## Considered Options

- Redis
- AWS SQS
- PostgreSQL-backed job table

## Decision Outcome

Chosen option: Redis, because Carries the full-cohort evaluation jobs and full-cohort loads so a minutes-long run never blocks the engineer's screen or the 60-second ingest-to-summary demo (NFR-003). Run as the approved redis:7-alpine container inside the VPC with no public ingress.

## Consequences

A single unreplicated task means a queued job is lost if it restarts - acceptable because an evaluation run is simply restarted from the evaluation_runs row, which holds its threshold and pack version.
<!-- sdlc:auto:end adr -->