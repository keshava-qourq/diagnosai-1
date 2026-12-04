"""Unit tests for GET /api/patients/{patient_id}/timeline."""

import secrets
from datetime import UTC, date, datetime
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import CLINICIAN_ROLE, ensure_user
from app.main import app
from app.models import FhirResource, Patient


def _clinician(db: Session) -> TestClient:
    pw = secrets.token_urlsafe(16)
    email = f"c-{uuid4().hex[:10]}@example.com"
    ensure_user(db, email=email, password=pw, role=CLINICIAN_ROLE)
    c = TestClient(app)
    r = c.post("/auth/login", json={"email": email, "password": pw})
    tok = r.json()["token"]
    c.headers["Authorization"] = f"Bearer {tok}"
    return c


def test_ac006_timeline_returns_items_and_header(client: TestClient, db_session: Session) -> None:
    p = Patient(id=str(uuid4()), dataset_patient_id=f"P-{uuid4().hex[:8]}")
    db_session.add(p)
    db_session.flush()
    db_session.add(
        FhirResource(
            id=str(uuid4()),
            patient_id=p.id,
            resource_type="Observation",
            resource_fhir_id="o1",
            effective_date=date(2024, 1, 1),
            resource={"code": {"text": "CRP"}},
            source_file="f",
            loaded_at=datetime(2026, 1, 1, tzinfo=UTC),
        )
    )
    db_session.flush()
    c = _clinician(db_session)

    r = c.get(f"/api/patients/{p.id}/timeline")

    assert r.status_code == 200, r.text
    body = r.json()
    assert body["items"][0]["sources"] == ["record"]
    assert body["header"]["earliestReachableDate"] == "2024-01-01"
    assert body["hiddenCount"] == 0

    r = c.get(f"/api/patients/{p.id}/timeline", params={"categories": "eye"})
    assert r.json()["items"] == []
    assert r.json()["hiddenCount"] == 1


def test_ac006_unknown_patient_is_not_found(client: TestClient, db_session: Session) -> None:
    c = _clinician(db_session)

    assert c.get("/api/patients/nope/timeline").status_code == 404


def test_ac006_timeline_needs_a_session(client: TestClient) -> None:
    assert client.get("/api/patients/x/timeline").status_code == 401
