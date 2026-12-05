"""Decision export (US-030): all decisions, machine-readable, role-gated."""

import secrets
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import ensure_user


def _sign_in(client: TestClient, db_session: Session, role: str) -> dict[str, str]:
    email = f"{role}-{uuid4().hex[:10]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role=role)
    response = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert response.status_code == 200, response.text
    tok = response.json()["token"]
    assert tok
    return {"Authorization": f"Bearer {tok}"}


def test_tc308_engineer_exports_all_decisions_with_details(
    client: TestClient, db_session: Session
) -> None:
    clinician = _sign_in(client, db_session, "clinician")
    seeded = [
        ("synth-hero-01", "agree", "Fits the pattern."),
        ("synth-hero-03", "disagree", "Postpartum pain, not inflammatory."),
        ("synth-hero-05", "need_more_info", "Need older records."),
    ]
    for patient, decision, reason in seeded:
        response = client.post(
            f"/api/patients/{patient}/decisions",
            headers=clinician,
            json={"decision": decision, "reason": reason},
        )
        assert response.status_code == 201, response.text

    engineer = _sign_in(client, db_session, "engineer")
    export = client.get("/api/decisions/export", headers=engineer)
    assert export.status_code == 200, export.text
    assert "json" in export.headers["content-type"]
    body = export.json()
    assert body["count"] == len(body["decisions"])
    for entry in body["decisions"]:
        for field in ("decision", "patientId", "tierShown", "packVersion"):
            assert entry[field]
    found = {(e["patientId"], e["decision"], e["reason"]) for e in body["decisions"]}
    for item in seeded:
        assert item in found


def test_tc309_export_refused_to_demo_viewer_and_anonymous(
    client: TestClient, db_session: Session
) -> None:
    clinician = _sign_in(client, db_session, "clinician")
    recorded = client.post(
        "/api/patients/synth-hero-01/decisions",
        headers=clinician,
        json={"decision": "agree", "reason": "Fits the pattern."},
    )
    assert recorded.status_code == 201, recorded.text

    anonymous = client.get("/api/decisions/export")
    assert anonymous.status_code == 401, anonymous.text
    assert "synth-hero-01" not in anonymous.text
    assert "decisions" not in anonymous.text

    viewer = _sign_in(client, db_session, "demo-viewer")
    refused = client.get("/api/decisions/export", headers=viewer)
    assert refused.status_code == 403, refused.text
    assert "synth-hero-01" not in refused.text
    assert "Fits the pattern." not in refused.text
