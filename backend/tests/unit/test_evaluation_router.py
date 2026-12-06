"""Unit tests for the evaluation endpoints and their role check (AC-124, AC-127, AC-128)."""

import secrets
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import CLINICIAN_ROLE, DEMO_VIEWER_ROLE, ensure_user
from app.main import app


def _as(db: Session, role: str) -> TestClient:
    pw = secrets.token_urlsafe(16)
    email = f"e-{uuid4().hex[:10]}@example.com"
    ensure_user(db, email=email, password=pw, role=role)
    c = TestClient(app)
    tok = c.post("/auth/login", json={"email": email, "password": pw}).json()["token"]
    c.headers["Authorization"] = f"Bearer {tok}"
    return c


def test_ac128_demo_viewer_is_refused_both_endpoints(
    client: TestClient, db_session: Session
) -> None:
    viewer = _as(db_session, DEMO_VIEWER_ROLE)
    assert viewer.post("/api/evaluation/runs", json={"threshold": 0.7}).status_code == 403
    assert viewer.get("/api/evaluation/runs/anything").status_code == 403


def test_ac124_unknown_run_is_not_found(client: TestClient, db_session: Session) -> None:
    c = _as(db_session, CLINICIAN_ROLE)
    assert c.get("/api/evaluation/runs/run-does-not-exist-999").status_code == 404


def test_ac126_threshold_out_of_range_is_rejected(client: TestClient, db_session: Session) -> None:
    c = _as(db_session, CLINICIAN_ROLE)
    assert c.post("/api/evaluation/runs", json={"threshold": 1.5}).status_code == 422
