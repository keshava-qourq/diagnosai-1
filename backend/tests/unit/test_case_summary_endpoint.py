"""AC-082, AC-083, AC-084: the case summary is role-guarded and the same on every open."""

import secrets
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import CLINICIAN_ROLE, DEMO_VIEWER_ROLE, ensure_user


def _headers(client: TestClient, db_session: Session, role: str) -> dict[str, str]:
    email = f"{role}-{uuid4().hex[:12]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role=role)
    r = client.post("/api/auth/login", json={"email": email, "password": pw})
    tok = r.json()["token"]
    return {"Authorization": f"Bearer {tok}"}


def test_ac082_clinician_unknown_patient_is_not_found(
    client: TestClient, db_session: Session
) -> None:
    h = _headers(client, db_session, CLINICIAN_ROLE)
    r = client.get("/api/patients/synth-unknown-99/case-summary", headers=h)
    assert r.status_code == 404


def test_ac084_demo_viewer_is_refused_with_no_data(client: TestClient, db_session: Session) -> None:
    h = _headers(client, db_session, DEMO_VIEWER_ROLE)
    r = client.get("/api/patients/synth-hero-04/case-summary", headers=h)
    assert r.status_code == 403
    assert "evidenceItems" not in r.text


def test_ac083_without_a_session_is_refused(client: TestClient) -> None:
    r = client.get("/api/patients/synth-hero-04/case-summary")
    assert r.status_code == 401
