# Deployment Guide

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start how-it-deploys -->
Pushes to `main` run `.github/workflows/deploy.yml`, which builds the API image (if there is a backend) and deploys the SPA to AWS Amplify. Commits touching only `docs/sdlc/**` don't deploy. Deployments can also be started from the platform's Deployment tab.
<!-- sdlc:auto:end how-it-deploys -->

<!-- sdlc:auto:start environments -->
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
<!-- sdlc:auto:end environments -->

<!-- sdlc:auto:start live -->
**Frontend URL:** https://pa1ddfb82df57.d3j61xaup4zgrx.amplifyapp.com

**Backend URL:** https://54-70-20-27.sslip.io/apps/a1ddfb82df57/

**Database:** PostgreSQL · app

**Version:** dee84187da29

**Commit:** `dee8418`

**Finished:** 2026-12-04
<!-- sdlc:auto:end live -->

<!-- sdlc:auto:start topology -->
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
<!-- sdlc:auto:end topology -->
