"""AC-117 to AC-119: the referral packet route and its access checks."""

import secrets
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import CLINICIAN_ROLE, DEMO_VIEWER_ROLE, ensure_user


def _headers(client: TestClient, db_session: Session, role: str) -> dict[str, str]:
    email = f"r-{uuid4().hex[:12]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role=role)
    tok = client.post("/api/auth/login", json={"email": email, "password": pw}).json()["token"]
    return {"Authorization": f"Bearer {tok}"}


@pytest.fixture(autouse=True)
def _local_storage(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.delenv("S3_BUCKET", raising=False)
    monkeypatch.setenv("PACKET_STORAGE_DIR", str(tmp_path))


def test_ac117_returns_a_pdf_link(client: TestClient, db_session: Session) -> None:
    h = _headers(client, db_session, CLINICIAN_ROLE)
    r = client.post("/api/patients/synth-hero-01/referral-packet", headers=h)
    assert r.status_code == 201
    body = r.json()
    assert body["packVersion"]
    assert body["generatedAt"]
    pdf = client.get(body["url"])
    assert pdf.status_code == 200
    assert pdf.content.startswith(b"%PDF-")
    assert b"SYNTHETIC PROOF-OF-CONCEPT DATA" in pdf.content


def test_ac117_viewer_is_refused(client: TestClient, db_session: Session) -> None:
    h = _headers(client, db_session, DEMO_VIEWER_ROLE)
    r = client.post("/api/patients/synth-hero-01/referral-packet", headers=h)
    assert r.status_code == 403


def test_ac117_needs_sign_in(client: TestClient) -> None:
    assert client.post("/api/patients/synth-hero-01/referral-packet").status_code == 401


def test_ac117_unknown_patient_is_not_found(client: TestClient, db_session: Session) -> None:
    h = _headers(client, db_session, CLINICIAN_ROLE)
    r = client.post("/api/patients/synth-unknown-99/referral-packet", headers=h)
    assert r.status_code == 404
