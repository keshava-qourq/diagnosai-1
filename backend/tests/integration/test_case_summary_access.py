"""Case summary access (US-023): worklist route, share, demo-viewer refusals."""

import json
import secrets
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import ensure_user

CLINICIAN_ROLE = "clinician"
VIEWER_ROLE = "demo-viewer"
PATIENT = "synth-hero-04"
UNKNOWN = "synth-unknown-99"
REFUSED = (401, 403, 404, 410)


def _sign_in(client: TestClient, db_session: Session, role: str) -> dict[str, str]:
    email = f"{role}-{uuid4().hex[:10]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role=role)
    response = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert response.status_code == 200, response.text
    tok = response.json()["token"]
    assert tok
    return {"Authorization": f"Bearer {tok}"}


def _assert_role_refused(response) -> None:
    assert response.status_code == 403, response.text
    assert PATIENT not in response.text
    assert "items" not in response.text
    assert "tier" not in response.text


def test_tc251_clinician_opens_case_summary_from_worklist(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, CLINICIAN_ROLE)
    worklist = client.get("/api/worklist", headers=headers)
    assert worklist.status_code == 200, worklist.text
    assert PATIENT in [row["patientId"] for row in worklist.json()["items"]]

    summary = client.get(f"/api/patients/{PATIENT}/case-summary", headers=headers)
    assert summary.status_code == 200, summary.text
    text = json.dumps(summary.json()).lower()
    assert "tier" in text
    assert "synthetic" in text


def test_tc253_case_summary_refused_without_session_and_unknown_patient(
    client: TestClient, db_session: Session
) -> None:
    anonymous = client.get(f"/api/patients/{PATIENT}/case-summary")
    assert anonymous.status_code == 401, anonymous.text
    assert PATIENT not in anonymous.text

    headers = _sign_in(client, db_session, CLINICIAN_ROLE)
    unknown = client.get(f"/api/patients/{UNKNOWN}/case-summary", headers=headers)
    assert unknown.status_code == 404, unknown.text
    assert "tier" not in unknown.text


def test_tc254_shared_patient_summary_matches_worklist_route(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, CLINICIAN_ROLE)
    worklist = client.get("/api/worklist", headers=headers, params={"search": "Maya"})
    assert worklist.status_code == 200, worklist.text
    assert PATIENT in [row["patientId"] for row in worklist.json()["items"]]

    first = client.get(f"/api/patients/{PATIENT}/case-summary", headers=headers)
    assert first.status_code == 200, first.text

    link = client.post(
        f"/api/patients/{PATIENT}/links",
        headers=headers,
        json={"kind": "invite", "expiresInHours": 168},
    )
    assert link.status_code == 201, link.text
    assert link.json()["token"]

    second = client.get(f"/api/patients/{PATIENT}/case-summary", headers=headers)
    assert second.status_code == 200, second.text
    assert second.json() == first.json()

    timeline = client.get(f"/api/patients/{PATIENT}/timeline", headers=headers)
    assert timeline.status_code == 200, timeline.text
    body = json.dumps(timeline.json()).lower()
    assert "1988-5" in body
    assert "2024-03-12" in body
    assert "mri" in body
    assert "2024-03-20" in body


def test_tc256_revoked_and_altered_share_tokens_return_no_data(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, CLINICIAN_ROLE)
    issued = client.post(
        f"/api/patients/{PATIENT}/links",
        headers=headers,
        json={"kind": "invite", "expiresInHours": 168},
    )
    assert issued.status_code == 201, issued.text
    tok = issued.json()["token"]
    link_id = issued.json()["linkId"]

    ok = client.get(f"/api/portal/{tok}/health-story")
    assert ok.status_code == 200, ok.text

    revoked = client.delete(f"/api/links/{link_id}", headers=headers)
    assert revoked.status_code == 200, revoked.text

    after = client.get(f"/api/portal/{tok}/health-story")
    assert after.status_code in REFUSED, after.text
    assert "no longer valid" in after.text.lower()
    assert PATIENT not in after.text

    altered = tok[:-1] + ("A" if tok[-1] != "A" else "B")
    bad = client.get(f"/api/portal/{altered}/health-story")
    assert bad.status_code in REFUSED, bad.text
    assert PATIENT not in bad.text


def test_tc259_demo_viewer_refused_case_summary_but_reaches_replay(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, VIEWER_ROLE)
    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200, me.text
    assert me.json()["role"] == VIEWER_ROLE

    summary = client.get(f"/api/patients/{PATIENT}/case-summary", headers=headers)
    _assert_role_refused(summary)

    replay = client.get(f"/api/patients/{PATIENT}/replay", headers=headers)
    assert replay.status_code == 200, replay.text


def test_tc260_demo_viewer_refused_worklist_timeline_and_evaluation(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, VIEWER_ROLE)

    _assert_role_refused(client.get("/api/worklist", headers=headers))
    _assert_role_refused(client.get(f"/api/patients/{PATIENT}/timeline", headers=headers))
    _assert_role_refused(
        client.post("/api/evaluation/runs", headers=headers, json={"threshold": 0.5})
    )
