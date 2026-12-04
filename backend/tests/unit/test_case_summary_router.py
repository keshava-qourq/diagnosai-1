"""AC-085, AC-088: the case summary route returns the one-page summary and refuses bad calls."""

import secrets
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import CLINICIAN_ROLE, ensure_user


def _headers(client: TestClient, db_session: Session) -> dict[str, str]:
    email = f"c-{uuid4().hex[:12]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role=CLINICIAN_ROLE)
    r = client.post("/api/auth/login", json={"email": email, "password": pw})
    tok = r.json()["token"]
    return {"Authorization": f"Bearer {tok}"}


def test_ac085_summary_has_the_top_card_fields(client: TestClient, db_session: Session) -> None:
    h = _headers(client, db_session)
    r = client.get("/api/patients/synth-hero-01/case-summary", headers=h)
    assert r.status_code == 200
    body = r.json()
    assert body["packVersion"]
    assert len(body["topEvidence"]) <= 5
    assert "evidenceAgainstStatement" in body


def test_ac088_summary_states_a_consideration(client: TestClient, db_session: Session) -> None:
    h = _headers(client, db_session)
    body = client.get("/api/patients/synth-hero-01/case-summary", headers=h).json()
    assert "not a diagnosis" in body["statement"]
    assert body["label"]


def test_ac085_bad_as_of_date_is_refused(client: TestClient, db_session: Session) -> None:
    h = _headers(client, db_session)
    r = client.get("/api/patients/synth-hero-01/case-summary?asOf=nope", headers=h)
    assert r.status_code == 422
