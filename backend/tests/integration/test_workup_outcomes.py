"""Post-workup outcomes (US-031): POST /api/patients/{id}/outcomes and GET /api/worklist."""

import json
import secrets
from typing import Any
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import ensure_user


def _headers(client: TestClient, db_session: Session, role: str = "clinician") -> dict[str, str]:
    email = f"{role}-{uuid4().hex[:10]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role=role)
    response = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert response.status_code == 200, response.text
    tok = response.json()["token"]
    assert tok
    return {"Authorization": f"Bearer {tok}"}


def _body(hla: str, crp: str, mri: str, value: float, day: str) -> dict[str, Any]:
    return {
        "hlaB27Result": hla,
        "crpResult": crp,
        "crpValueMgL": value,
        "siJointMriResult": mri,
        "workupDate": day,
    }


def _low(value: Any) -> str:
    return json.dumps(value).lower()


def _worklist_row(client: TestClient, headers: dict[str, str], pid: str) -> dict[str, Any]:
    response = client.get("/api/worklist", headers=headers, params={"search": pid, "q": pid})
    assert response.status_code == 200, response.text
    rows = [r for r in response.json()["items"] if r["patientId"] == pid]
    assert len(rows) == 1, response.text
    return rows[0]


def test_tc441_negative_workup_lowers_tier_and_keeps_history(
    client: TestClient, db_session: Session
) -> None:
    headers = _headers(client, db_session)
    pid = "P-3101"
    response = client.post(
        f"/api/patients/{pid}/outcomes",
        headers=headers,
        json=_body("negative", "negative", "negative", 3, "2026-03-12"),
    )
    assert response.status_code == 201, response.text
    data = response.json()
    assert data["outcome"] == "negative"
    assert str(data["tier"]).lower() == "moderate"
    assert str(data["previousTier"]).lower() == "high"
    assert "workup negative" in str(data["reason"]).lower()

    summary = client.get(f"/api/patients/{pid}/case-summary", headers=headers)
    assert summary.status_code == 200, summary.text
    text = _low(summary.json())
    assert "moderate" in text
    assert "workup negative" in text
    assert "high" in text


def test_tc442_demo_viewer_cannot_record_an_outcome(
    client: TestClient, db_session: Session
) -> None:
    headers = _headers(client, db_session, role="demo-viewer")
    response = client.post(
        "/api/patients/P-3102/outcomes",
        headers=headers,
        json=_body("negative", "negative", "negative", 2, "2026-03-05"),
    )
    assert response.status_code == 403, response.text
    assert "P-3102" not in response.text


def test_tc443_outcome_for_unknown_patient_is_refused(
    client: TestClient, db_session: Session
) -> None:
    headers = _headers(client, db_session)
    response = client.post(
        "/api/patients/P-9999/outcomes",
        headers=headers,
        json=_body("negative", "negative", "negative", 3, "2026-03-12"),
    )
    assert response.status_code == 404, response.text


def test_tc444_outcome_with_missing_result_is_refused(
    client: TestClient, db_session: Session
) -> None:
    headers = _headers(client, db_session)
    pid = "P-3110"
    body = _body("negative", "negative", "negative", 3, "2026-03-10")
    del body["siJointMriResult"]
    response = client.post(f"/api/patients/{pid}/outcomes", headers=headers, json=body)
    assert response.status_code in (400, 422), response.text
    low = response.text.lower()
    assert "mri" in low or "sijoint" in low or "si-joint" in low

    summary = client.get(f"/api/patients/{pid}/case-summary", headers=headers)
    assert summary.status_code == 200, summary.text
    text = _low(summary.json())
    assert "high" in text
    assert "workup negative" not in text


def test_tc446_worklist_reflects_recorded_negative_outcome(
    client: TestClient, db_session: Session
) -> None:
    headers = _headers(client, db_session)
    pid = "P-3104"
    before = _worklist_row(client, headers, pid)
    assert str(before["tier"]).strip().lower() == "high"

    response = client.post(
        f"/api/patients/{pid}/outcomes",
        headers=headers,
        json=_body("negative", "negative", "negative", 1, "2026-02-20"),
    )
    assert response.status_code == 201, response.text
    assert str(response.json()["tier"]).lower() == "moderate"

    after = _worklist_row(client, headers, pid)
    assert str(after["tier"]).strip().lower() == "moderate"
    reason = str(after["reason"]).lower()
    assert "workup" in reason and "negative" in reason


def test_tc448_positive_outcome_is_stored_and_rule_named(
    client: TestClient, db_session: Session
) -> None:
    headers = _headers(client, db_session)
    pid = "P-3106"
    response = client.post(
        f"/api/patients/{pid}/outcomes",
        headers=headers,
        json=_body("positive", "positive", "positive", 18, "2026-03-14"),
    )
    assert response.status_code == 201, response.text
    data = response.json()
    assert data["outcome"] == "positive"
    assert str(data["tier"]).lower() == "high"
    assert str(data["previousTier"]).lower() == "moderate"
    assert data["appliedRule"]

    summary = client.get(f"/api/patients/{pid}/case-summary", headers=headers)
    assert summary.status_code == 200, summary.text
    text = _low(summary.json())
    assert "positive" in text
    assert "high" in text
    assert str(data["appliedRule"]).lower() in text


def test_tc449_equivocal_outcome_stored_with_no_tier_change(
    client: TestClient, db_session: Session
) -> None:
    headers = _headers(client, db_session)
    pid = "P-3107"
    response = client.post(
        f"/api/patients/{pid}/outcomes",
        headers=headers,
        json=_body("negative", "borderline", "equivocal", 6, "2026-03-09"),
    )
    assert response.status_code == 201, response.text
    data = response.json()
    assert data["outcome"] == "equivocal"
    assert str(data["tier"]).lower() == "moderate"
    assert str(data["previousTier"]).lower() == "moderate"
    assert not data["appliedRule"]

    summary = client.get(f"/api/patients/{pid}/case-summary", headers=headers)
    assert summary.status_code == 200, summary.text
    text = _low(summary.json())
    assert "equivocal" in text
    assert "moderate" in text
