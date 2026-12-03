<!-- sdlc:auto:start adr -->
# ADR-0006: Use Amazon S3 for File storage

Status: Accepted  
Date: 2026-12-03

## Context and Problem Statement

Which File storage technology does the project use? Decided in architecture v1.

## Considered Options

- Amazon S3
- Local container volume
- PostgreSQL large objects

## Decision Outcome

Chosen option: Amazon S3, because Holds the uploaded synthetic bundles, claims and score files and the server-rendered referral-packet PDFs, so binaries stay out of the database and survive a demo-environment restart. Private bucket with SSE-KMS encryption, reached only through short-lived pre-signed URLs issued by the API after a role check and an audit entry.

## Consequences

Downloads leave the application for the pre-signed URL's lifetime, so URL expiry is kept short and the issuance is audited.
<!-- sdlc:auto:end adr -->