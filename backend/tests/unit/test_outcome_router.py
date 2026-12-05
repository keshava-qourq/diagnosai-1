"""Unit tests for POST /api/patients/{patient_id}/outcomes."""

import secrets
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import CLINICIAN_ROLE, ensure_user
from app.models import Patient


def _clinician(c: TestClient, db: Session) -> TestClient:
    pw = secrets.token_urlsafe(16)
    email = f"o-{uuid4().hex[:10]}@example.com"
    ensure_user(db, email=email, password=pw, role=CLINICIAN_ROLE)
    tok = c.post("/api/auth/login", json={"email": email, "password": pw}).json()["token"]
    c.headers["Authorization"] = f"Bearer {tok}"
    return c


def _patient(db: Session) -> str:
    ident = f"P-{uuid4().hex[:8]}"
    db.add(Patient(id=str(uuid4()), dataset_patient_id=ident))
    db.flush()
    return ident


def test_ac111_needs_a_session(client: TestClient) -> None:
    assert client.post("/api/patients/x/outcomes", json={}).status_code == 401


def test_ac111_unknown_patient_is_not_found(client: TestClient, db_session: Session) -> None:
    c = _clinician(client, db_session)
    body = {"hlaB27Result": "negative", "crpResult": "negative", "siJointMriResult": "negative"}
    assert c.post("/api/patients/P-nobody-here/outcomes", json=body).status_code == 404


def test_ac111_missing_result_is_refused(client: TestClient, db_session: Session) -> None:
    ident = _patient(db_session)
    c = _clinician(client, db_session)
    r = c.post(
        f"/api/patients/{ident}/outcomes",
        json={"hlaB27Result": "negative", "crpResult": "negative"},
    )
    assert r.status_code == 422


def test_ac113_equivocal_outcome_is_stored_without_a_rule(
    client: TestClient, db_session: Session
) -> None:
    ident = _patient(db_session)
    c = _clinician(client, db_session)
    body = {"hlaB27Result": "negative", "crpResult": "borderline", "siJointMriResult": "equivocal"}
    r = c.post(f"/api/patients/{ident}/outcomes", json=body)
    assert r.status_code == 201, r.text
    data = r.json()
    assert data["outcome"] == "equivocal"
    assert data["appliedRule"] is None
    assert data["tier"] == data["previousTier"]
