"""Unit tests for GET /api/worklist."""

import secrets
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import CLINICIAN_ROLE, ensure_user
from app.main import app
from app.models import Patient


def _clinician(db: Session) -> TestClient:
    pw = secrets.token_urlsafe(16)
    email = f"c-{uuid4().hex[:10]}@example.com"
    ensure_user(db, email=email, password=pw, role=CLINICIAN_ROLE)
    c = TestClient(app)
    tok = c.post("/auth/login", json={"email": email, "password": pw}).json()["token"]
    c.headers["Authorization"] = f"Bearer {tok}"
    return c


def _patient(db: Session, ident: str, name: str) -> None:
    db.add(Patient(id=str(uuid4()), dataset_patient_id=ident, display_name=name))
    db.flush()


def test_ac075_worklist_needs_a_session(client: TestClient) -> None:
    assert client.get("/api/worklist").status_code == 401


def test_ac077_search_by_name_and_identifier_gives_count(
    client: TestClient, db_session: Session
) -> None:
    _patient(db_session, "P-ZZ10", "Maria Lopezq")
    _patient(db_session, "P-ZZ11", "Jorge Lopezq")
    c = _clinician(db_session)

    body = c.get("/api/worklist", params={"search": "lopezq"}).json()
    assert body["matchingCount"] == 2
    assert len(body["items"]) == 2
    assert body["orderingRule"]

    body = c.get("/api/worklist", params={"search": "P-ZZ10"}).json()
    assert body["matchingCount"] == 1
    assert body["items"][0]["patientName"] == "Maria Lopezq"

    body = c.get("/api/worklist", params={"search": "Zzyzxq"}).json()
    assert body["matchingCount"] == 0
    assert body["items"] == []


def test_ac077_status_filter(client: TestClient, db_session: Session) -> None:
    _patient(db_session, "P-ZZ20", "Filter Person")
    c = _clinician(db_session)

    body = c.get("/api/worklist", params={"status": "High", "search": "P-ZZ20"}).json()
    assert all(i["tier"] == "High" for i in body["items"])
    assert body["matchingCount"] == len(body["items"])
    assert c.get("/api/worklist", params={"status": "bogus"}).status_code == 422
