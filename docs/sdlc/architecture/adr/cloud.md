<!-- sdlc:auto:start adr -->
# ADR-0004: Use AWS for Cloud

Status: Accepted  
Date: 2026-12-03

## Context and Problem Statement

Which Cloud technology does the project use? Decided in architecture v1.

## Considered Options

- AWS
- Google Cloud
- Azure

## Decision Outcome

Chosen option: AWS, because US-region hosting with the signed agreements and audit trail that keep the later SOC 2 / HITRUST conversation open without re-platforming (NFR-014), and a small always-on environment advisors and investors can open on a link: S3 and CloudFront for the SPA, ECS Fargate for the API and worker, RDS for PostgreSQL 16 so nobody babysits a database before a demo, S3 for dataset files and PDFs, Secrets Manager for keys and CloudWatch for the ingest timings and fluency-pass failures.

## Consequences

More moving parts than a single box, and the two-origin layout means CORS and the bearer-token session have to be configured correctly from day one. Single-AZ RDS and a single Redis task are deliberate PoC economies with no high availability - acceptable at this scale, and the first thing to change if this ever carries real data.
<!-- sdlc:auto:end adr -->