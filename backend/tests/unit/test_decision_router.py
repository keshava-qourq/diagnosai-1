"""Unit tests for the decision endpoints."""

import secrets
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import ADMIN_ROLE, CLINICIAN_ROLE, ensure_user
from app.main import app
from app.models import Patient


def _client(db: Session, role: str) -> TestClient:
    pw = secrets.token_urlsafe(16)
    email = f"r-{uuid4().hex[:10]}@example.com"
    ensure_user(db, email=email, password=pw, role=role)
    c = TestClient(app)
    tok = c.post("/auth/login", json={"email": email, "password": pw}).json()["token"]
    c.headers["Authorization"] = f"Bearer {tok}"
    return c


def _patient(db: Session) -> str:
    ident = f"P-{uuid4().hex[:8]}"
    db.add(Patient(id=str(uuid4()), dataset_patient_id=ident))
    db.flush()
    return ident


def test_ac107_needs_a_session(client: TestClient) -> None:
    r = client.post("/api/patients/x/decisions", json={"decision": "agree"})
    assert r.status_code == 401


def test_ac108_blank_reason_is_refused(client: TestClient, db_session: Session) -> None:
    ident = _patient(db_session)
    c = _client(db_session, CLINICIAN_ROLE)
    r = c.post(f"/api/patients/{ident}/decisions", json={"decision": "disagree", "reason": " "})
    assert r.status_code == 422


def test_ac109_decision_shows_on_reopen(client: TestClient, db_session: Session) -> None:
    ident = _patient(db_session)
    c = _client(db_session, CLINICIAN_ROLE)
    r = c.post(f"/api/patients/{ident}/decisions", json={"decision": "agree"})
    assert r.status_code == 201, r.text
    assert r.json()["tierShown"]
    summary = c.get(f"/api/patients/{ident}/case-summary").json()
    assert [d["decision"] for d in summary["priorDecisions"]] == ["agree"]


def test_ac110_export_for_admin_only_not_viewer(client: TestClient, db_session: Session) -> None:
    ident = _patient(db_session)
    c = _client(db_session, CLINICIAN_ROLE)
    c.post(f"/api/patients/{ident}/decisions", json={"decision": "agree"})
    admin = _client(db_session, ADMIN_ROLE)
    body = admin.get("/api/decisions/export").json()
    assert any(d["patientId"] == ident for d in body["decisions"])
    assert client.get("/api/decisions/export").status_code == 401
