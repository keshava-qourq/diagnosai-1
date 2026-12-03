# API Reference

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start endpoints -->
| Method | Path | Handler | Source | Summary |
|---|---|---|---|---|
| POST | /auth/login | login | `backend/app/auth.py:130` | — |
| GET | /auth/me | me | `backend/app/auth.py:138` | — |
| GET | /health | health | `backend/app/main.py:88` | Liveness probe, and the only route here that is not a stub. |
<!-- sdlc:auto:end endpoints -->

<!-- sdlc:auto:start drift -->
**Designed but missing:**

- DELETE /api/links/{link_id}
- GET /api/auth/me
- GET /api/condition-pack/active
- GET /api/decisions/export
- GET /api/demo/personas
- GET /api/evaluation/runs/{run_id}
- GET /api/ingest/runs
- GET /api/patients/{patient_id}/case-summary
- GET /api/patients/{patient_id}/replay
- GET /api/patients/{patient_id}/timeline
- GET /api/portal/{token}/health-story
- GET /api/portal/{token}/intake/next
- GET /api/portal/{token}/visit-prep
- GET /api/sources/{source_type}/{source_ref_id}
- GET /api/worklist
- POST /api/auth/login
- POST /api/auth/logout
- POST /api/auth/password
- POST /api/condition-pack/reload
- POST /api/evaluation/runs
- POST /api/ingest/bundles
- POST /api/ingest/claims
- POST /api/ingest/model-scores
- POST /api/patients/{patient_id}/decisions
- POST /api/patients/{patient_id}/links
- POST /api/patients/{patient_id}/outcomes
- POST /api/patients/{patient_id}/referral-packet
- POST /api/patients/{patient_id}/score
- POST /api/portal/{token}/intake/answers
- POST /api/portal/{token}/share

**Code only:**

- GET /auth/me
- POST /auth/login
<!-- sdlc:auto:end drift -->

<!-- sdlc:auto:start source -->
Generated from commit `b74b053`
<!-- sdlc:auto:end source -->
