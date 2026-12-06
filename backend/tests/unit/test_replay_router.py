"""Unit tests for GET /api/patients/{patient_id}/replay and its role check (AC-120, AC-123)."""

import secrets
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import DEMO_VIEWER_ROLE, ensure_user
from app.demo_dataset import ensure_demo_patient
from app.main import app


def _viewer(db: Session) -> TestClient:
    pw = secrets.token_urlsafe(16)
    email = f"v-{uuid4().hex[:10]}@example.com"
    ensure_user(db, email=email, password=pw, role=DEMO_VIEWER_ROLE)
    c = TestClient(app)
    tok = c.post("/auth/login", json={"email": email, "password": pw}).json()["token"]
    c.headers["Authorization"] = f"Bearer {tok}"
    return c


def test_ac123_demo_viewer_gets_the_replay_not_the_case_summary(
    client: TestClient, db_session: Session
) -> None:
    ensure_demo_patient(db_session, "synth-hero-01")
    c = _viewer(db_session)

    r = c.get("/api/patients/synth-hero-01/replay")
    assert r.status_code == 200, r.text
    assert r.json()["earliestTiers"][1]["date"] == "2021-03-03"
    assert c.get("/api/patients/synth-hero-01/case-summary").status_code == 403


def test_ac120_unknown_patient_is_not_found(client: TestClient, db_session: Session) -> None:
    assert _viewer(db_session).get("/api/patients/synth-hero-99/replay").status_code == 404


def test_ac123_replay_needs_a_session(client: TestClient) -> None:
    assert client.get("/api/patients/synth-hero-01/replay").status_code == 401
