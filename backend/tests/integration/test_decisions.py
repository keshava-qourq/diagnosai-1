"""Record decision (US-030): stored fields, reason rules, history kept."""

import json
import secrets
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import ensure_user

CLINICIAN_ROLE = "clinician"
VIEWER_ROLE = "demo-viewer"
ENGINEER_ROLE = "engineer"


def _sign_in(client: TestClient, db_session: Session, role: str) -> dict[str, str]:
    email = f"{role}-{uuid4().hex[:10]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role=role)
    response = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert response.status_code == 200, response.text
    tok = response.json()["token"]
    assert tok
    return {"Authorization": f"Bearer {tok}", "X-Test-Email": email}


def _auth(headers: dict[str, str]) -> dict[str, str]:
    return {"Authorization": headers["Authorization"]}


def _post(client: TestClient, headers: dict[str, str], patient: str, decision: str, reason):
    body: dict = {"decision": decision}
    if reason is not None:
        body["reason"] = reason
    return client.post(f"/api/patients/{patient}/decisions", headers=_auth(headers), json=body)


def _export_for(client: TestClient, headers: dict[str, str], patient: str) -> list[dict]:
    response = client.get("/api/decisions/export", headers=_auth(headers))
    assert response.status_code == 200, response.text
    return [d for d in response.json()["decisions"] if d["patientId"] == patient]


def test_tc296_agree_decision_stored_with_identity_time_tier_and_pack(
    client: TestClient, db_session: Session
) -> None:
    patient = "synth-hero-01"
    reason = "Back pain before 30, repeat NSAID fills and uveitis fit the pattern. Referring to rheumatology."
    headers = _sign_in(client, db_session, CLINICIAN_ROLE)
    email = headers["X-Test-Email"]

    pack = client.get("/api/condition-pack/active", headers=_auth(headers))
    assert pack.status_code == 200, pack.text
    version = pack.json()["version"]

    summary = client.get(f"/api/patients/{patient}/case-summary", headers=_auth(headers))
    assert summary.status_code == 200, summary.text
    result = summary.json()["result"]
    assert result["packVersion"] == version
    tier = result["tier"]

    response = _post(client, headers, patient, "agree", reason)
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["decision"] == "agree"
    assert body["reason"] == reason
    assert body["authorEmail"] == email
    assert body["recordedAt"]
    assert body["tierShown"] == tier
    assert body["packVersion"] == version


def test_tc297_agree_disagree_and_need_more_info_are_each_accepted(
    client: TestClient, db_session: Session
) -> None:
    patient = "synth-hero-02"
    headers = _sign_in(client, db_session, CLINICIAN_ROLE)
    cases = [
        ("agree", "Pattern is consistent with the labs."),
        ("disagree", "Pain is explained by a recent lifting injury."),
        ("need_more_info", "Need the earlier imaging report before deciding."),
    ]
    for decision, reason in cases:
        response = _post(client, headers, patient, decision, reason)
        assert response.status_code == 201, response.text
        assert response.json()["decision"] == decision
        assert response.json()["reason"] == reason


def test_tc299_demo_viewer_cannot_record_a_decision(
    client: TestClient, db_session: Session
) -> None:
    patient = "synth-hero-05"
    headers = _sign_in(client, db_session, VIEWER_ROLE)
    response = _post(client, headers, patient, "agree", "Looks right.")
    assert response.status_code == 403, response.text
    assert patient not in response.text
    assert "tier" not in response.text


def test_tc300_decision_without_signing_in_is_refused(client: TestClient) -> None:
    patient = "synth-hero-05"
    response = client.post(
        f"/api/patients/{patient}/decisions",
        json={"decision": "agree", "reason": "Looks right."},
    )
    assert response.status_code == 401, response.text
    assert patient not in response.text


def test_tc301_disagree_or_need_more_info_without_reason_is_blocked(
    client: TestClient, db_session: Session
) -> None:
    patient = "synth-hero-03"
    clinician = _sign_in(client, db_session, CLINICIAN_ROLE)

    empty = _post(client, clinician, patient, "disagree", "")
    assert empty.status_code in (400, 422), empty.text
    assert "reason" in empty.text.lower()

    blank = _post(client, clinician, patient, "need_more_info", "   ")
    assert blank.status_code in (400, 422), blank.text
    assert "reason" in blank.text.lower()

    engineer = _sign_in(client, db_session, ENGINEER_ROLE)
    assert _export_for(client, engineer, patient) == []


def test_tc302_agree_can_be_saved_without_a_reason(client: TestClient, db_session: Session) -> None:
    patient = "synth-hero-04"
    headers = _sign_in(client, db_session, CLINICIAN_ROLE)
    response = _post(client, headers, patient, "agree", "")
    assert response.status_code == 201, response.text
    assert response.json()["decision"] == "agree"
    assert not response.json().get("reason")


def test_tc305_new_decision_added_without_overwriting_earlier_ones(
    client: TestClient, db_session: Session
) -> None:
    patient = "synth-hero-01"
    first_reason = "Waiting for the MRI report."
    second_reason = "MRI report received and supports the pattern."
    clinician = _sign_in(client, db_session, CLINICIAN_ROLE)
    email = clinician["X-Test-Email"]

    first = _post(client, clinician, patient, "need_more_info", first_reason)
    assert first.status_code == 201, first.text

    reopened = client.get(f"/api/patients/{patient}/case-summary", headers=_auth(clinician))
    assert reopened.status_code == 200, reopened.text
    text = json.dumps(reopened.json())
    assert first_reason in text
    assert "need_more_info" in text
    assert email in text

    second = _post(client, clinician, patient, "agree", second_reason)
    assert second.status_code == 201, second.text

    after = client.get(f"/api/patients/{patient}/case-summary", headers=_auth(clinician))
    assert after.status_code == 200, after.text
    text = json.dumps(after.json())
    assert first_reason in text
    assert second_reason in text
    assert "need_more_info" in text
    assert email in text

    engineer = _sign_in(client, db_session, ENGINEER_ROLE)
    entries = _export_for(client, engineer, patient)
    assert [(e["decision"], e["reason"]) for e in entries] == [
        ("need_more_info", first_reason),
        ("agree", second_reason),
    ]


def _decision_values(node) -> list:
    found: list = []
    if isinstance(node, dict):
        for key, value in node.items():
            if "decision" in key.lower() and value:
                found.append(value)
            found.extend(_decision_values(value))
    elif isinstance(node, list):
        for value in node:
            found.extend(_decision_values(value))
    return found


def test_tc306_case_with_no_earlier_decision_shows_no_prior_decision(
    client: TestClient, db_session: Session
) -> None:
    patient = "synth-hero-06"
    headers = _sign_in(client, db_session, CLINICIAN_ROLE)
    summary = client.get(f"/api/patients/{patient}/case-summary", headers=_auth(headers))
    assert summary.status_code == 200, summary.text
    assert _decision_values(summary.json()) == []
