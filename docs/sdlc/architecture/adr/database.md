<!-- sdlc:auto:start adr -->
# ADR-0003: Use PostgreSQL 16 for Database

Status: Accepted  
Date: 2026-12-03

## Context and Problem Statement

Which Database technology does the project use? Decided in architecture v1.

## Considered Options

- PostgreSQL 16
- MongoDB
- SQLite

## Decision Outcome

Chosen option: PostgreSQL 16, because FHIR R4 bundles and claim lines arrive as nested JSON and are stored whole in JSONB, so every evidence item points back at the untouched source item - the 100%-evidence-linked success metric (NFR-013) - while the parts queried hard (codes, dates, tiers, decisions, outcomes) sit in indexed columns so the worklist sorts fast and the point-in-time replay scans a history by date. One database covers both shapes and also carries accounts, sessions, hashed link tokens, pack versions, evaluation runs and the audit log.

## Consequences

JSONB documents are large and must be projected carefully so the worklist query never pulls whole bundles. Deeply nested lookups into resources are slower than the indexed columns, which is why signal-relevant codes are extracted into primary_codes with a GIN index at load time.
<!-- sdlc:auto:end adr -->