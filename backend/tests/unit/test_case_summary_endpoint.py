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


def _summary(client: TestClient, db_session: Session, patient: str) -> dict:
    h = _headers(client, db_session, CLINICIAN_ROLE)
    r = client.get(f"/api/patients/{patient}/case-summary", headers=h)
    assert r.status_code == 200
    return r.json()


def test_ac096_hannah_names_osteitis_condensans_ilii(
    client: TestClient, db_session: Session
) -> None:
    body = _summary(client, db_session, "synth-hero-03")
    alt = next(a for a in body["alternatives"] if a["id"] == "osteitis_condensans_ilii")
    assert alt["name"] == "pattern consistent with osteitis condensans ilii"
    assert alt["supportingItems"]
    assert "rheumatology review" in alt["suggestedNextStep"].lower()
    assert "no treatment change" in alt["suggestedNextStep"].lower()


def test_ac097_dana_names_fibromyalgia_and_is_not_high(
    client: TestClient, db_session: Session
) -> None:
    body = _summary(client, db_session, "synth-hero-06")
    alt = next(a for a in body["alternatives"] if a["id"] == "fibromyalgia_pattern")
    assert "fibromyalgia" in alt["name"]
    assert alt["supportingItems"]
    assert body["tier"] != "High"


def test_ac098_alternatives_are_patterns_not_diagnoses(
    client: TestClient, db_session: Session
) -> None:
    body = _summary(client, db_session, "synth-hero-03")
    configured = {"osteitis_condensans_ilii", "fibromyalgia_pattern", "mechanical_back_pain"}
    for alt in body["alternatives"]:
        assert alt["id"] in configured
        assert "pattern to consider" in alt["statement"]
        assert "not a diagnosis" in alt["statement"]


def test_ac101_summary_exposes_no_order_or_billing_action(
    client: TestClient, db_session: Session
) -> None:
    h = _headers(client, db_session, CLINICIAN_ROLE)
    r = client.get("/api/patients/synth-hero-01/case-summary", headers=h)
    assert r.status_code == 200
    body = r.json()
    assert body["workupItems"]
    assert all(i["reason"] for i in body["workupItems"])
    keys = " ".join(body).lower() + " ".join(k for i in body["workupItems"] for k in i).lower()
    for word in ("orderurl", "prescribe", "schedule", "billing", "checkout"):
        assert word not in keys


def test_ac102_insufficient_history_has_what_we_need_not_workup(
    client: TestClient, db_session: Session
) -> None:
    h = _headers(client, db_session, CLINICIAN_ROLE)
    r = client.get("/api/patients/synth-hero-05/case-summary", headers=h)
    body = r.json()
    assert body["tier"] == "Insufficient history"
    assert body["whatWeNeed"]
    assert body["workupItems"] == []
    assert body["workup"] == []
