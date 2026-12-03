"""Role boundaries: clinician and demo-viewer (US-037)."""

import secrets
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import ensure_user

CLINICIAN_ROLE = "clinician"
VIEWER_ROLE = "demo-viewer"
PATIENT = "P-0001"
OK = (200, 201, 202)
REFUSED = (401, 403)


def _sign_in(client: TestClient, db_session: Session, role: str) -> tuple[str, dict[str, str]]:
    email = f"{role}-{uuid4().hex[:10]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role=role)
    response = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert response.status_code == 200, response.text
    tok = response.json()["token"]
    assert tok
    return email, {"Authorization": f"Bearer {tok}"}


def _assert_refused(response) -> None:
    assert response.status_code in REFUSED, response.text
    body = response.text
    assert PATIENT not in body
    assert "patientName" not in body
    assert "items" not in body


def test_tc019_clinician_reaches_all_clinician_areas(
    client: TestClient, db_session: Session
) -> None:
    email, headers = _sign_in(client, db_session, CLINICIAN_ROLE)

    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == email
    assert me.json()["role"] == CLINICIAN_ROLE

    worklist = client.get("/api/worklist", headers=headers)
    assert worklist.status_code == 200

    summary = client.get(f"/api/patients/{PATIENT}/case-summary", headers=headers)
    assert summary.status_code == 200

    decision = client.post(
        f"/api/patients/{PATIENT}/decisions", headers=headers, json={"decision": "agree"}
    )
    assert decision.status_code in OK, decision.text

    outcome = client.post(
        f"/api/patients/{PATIENT}/outcomes",
        headers=headers,
        json={"outcome": "negative workup result"},
    )
    assert outcome.status_code in OK, outcome.text

    packet = client.post(f"/api/patients/{PATIENT}/referral-packet", headers=headers)
    assert packet.status_code in OK, packet.text


def test_tc021_clinician_evaluation_view_follows_role_policy(
    client: TestClient, db_session: Session
) -> None:
    email, headers = _sign_in(client, db_session, CLINICIAN_ROLE)

    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == email
    assert me.json()["role"] == CLINICIAN_ROLE

    start = [
        client.post("/api/evaluation/runs", headers=headers, json={"threshold": 0.5})
        for _ in range(2)
    ]
    assert start[0].status_code == start[1].status_code
    assert start[0].status_code not in (401, 403, 404, 500)

    read = [client.get("/api/evaluation/runs/E-0001", headers=headers) for _ in range(2)]
    assert read[0].status_code == read[1].status_code
    assert read[0].status_code not in (401, 403, 500)


def test_tc022_demo_viewer_reaches_the_replay(client: TestClient, db_session: Session) -> None:
    email, headers = _sign_in(client, db_session, VIEWER_ROLE)

    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == email
    assert me.json()["role"] == VIEWER_ROLE

    replay = client.get(f"/api/patients/{PATIENT}/replay", headers=headers)
    assert replay.status_code == 200


def test_tc023_demo_viewer_is_refused_clinician_areas_and_evaluation(
    client: TestClient, db_session: Session
) -> None:
    _, headers = _sign_in(client, db_session, VIEWER_ROLE)

    _assert_refused(client.get("/api/worklist", headers=headers))
    _assert_refused(client.get(f"/api/patients/{PATIENT}/case-summary", headers=headers))
    _assert_refused(
        client.post(
            f"/api/patients/{PATIENT}/decisions", headers=headers, json={"decision": "agree"}
        )
    )
    _assert_refused(client.post("/api/evaluation/runs", headers=headers, json={"threshold": 0.5}))
    _assert_refused(client.get("/api/evaluation/runs/E-0001", headers=headers))


def test_tc026_demo_viewer_direct_requests_for_timeline_and_export_are_refused(
    client: TestClient, db_session: Session
) -> None:
    _, headers = _sign_in(client, db_session, VIEWER_ROLE)

    _assert_refused(client.get(f"/api/patients/{PATIENT}/timeline", headers=headers))
    _assert_refused(client.get("/api/decisions/export", headers=headers))


def test_tc027_demo_viewer_cannot_create_clinical_records(
    client: TestClient, db_session: Session
) -> None:
    _, headers = _sign_in(client, db_session, VIEWER_ROLE)

    _assert_refused(
        client.post(
            f"/api/patients/{PATIENT}/outcomes",
            headers=headers,
            json={"outcome": "negative workup result"},
        )
    )
    packet = client.post(f"/api/patients/{PATIENT}/referral-packet", headers=headers)
    _assert_refused(packet)
    assert "url" not in packet.text.lower()
    assert "link" not in packet.text.lower()
