"""Insufficient history tier (US-012).

Covers POST /api/patients/{id}/score, GET /api/patients/{id}/case-summary,
GET /api/worklist and the evaluation runs.
"""

import re
import secrets
import time
from typing import Any
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import ensure_user

AS_OF = "2025-03-03"
INSUFFICIENT = "insufficient history"
LUIS = "synth-hero-05"
HANNAH = "synth-thin-02"
OMAR = "synth-thin-03"
PRIYA = "synth-low-01"
MARCUS = "synth-mod-01"
LOW_WORD = re.compile(r"\blow\b", re.IGNORECASE)


def _sign_in(client: TestClient, db_session: Session, role: str) -> dict[str, str]:
    email = f"{role}-{uuid4().hex[:10]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role=role)
    response = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert response.status_code == 200, response.text
    tok = response.json()["token"]
    assert tok
    return {"Authorization": f"Bearer {tok}"}


def _load(client: TestClient, headers: dict[str, str], *patients: str) -> None:
    keys = [f"synthetic-bundle-{p.replace('-', '')}.json" for p in patients]
    response = client.post("/api/ingest/bundles", headers=headers, json={"s3Keys": keys})
    assert response.status_code == 200, response.text


def _walk(node: Any) -> list[Any]:
    found: list[Any] = [node]
    if isinstance(node, dict):
        for value in node.values():
            found.extend(_walk(value))
    elif isinstance(node, list):
        for value in node:
            found.extend(_walk(value))
    return found


def _text(node: Any) -> str:
    return " ".join(str(x) for x in _walk(node) if not isinstance(x, (dict, list))).lower()


def _tiers(node: Any) -> list[str]:
    tiers: list[str] = []
    for item in _walk(node):
        if isinstance(item, dict):
            for key, value in item.items():
                if "tier" in key.lower() and isinstance(value, str):
                    tiers.append(value.strip().lower())
    return tiers


def _rows_for(node: Any, patient: str) -> list[dict[str, Any]]:
    """The innermost dicts that name the patient."""
    rows = []
    for item in _walk(node):
        if isinstance(item, dict) and patient in [v for v in item.values() if isinstance(v, str)]:
            rows.append(item)
    return rows


def _score(client: TestClient, headers: dict[str, str], patient: str) -> Any:
    response = client.post(
        f"/api/patients/{patient}/score",
        headers=headers,
        json={"asOf": AS_OF, "asOfDate": AS_OF},
    )
    assert response.status_code in (200, 201), response.text
    return response.json()


def _summary(client: TestClient, headers: dict[str, str], patient: str) -> Any:
    response = client.get(f"/api/patients/{patient}/case-summary", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def test_tc211_luis_is_insufficient_history_and_shows_no_other_tier(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, "clinician")
    _load(client, headers, LUIS)

    scored = _score(client, headers, LUIS)
    assert scored["tier"].strip().lower() == INSUFFICIENT
    assert scored["tier"].strip().lower() not in ("low", "moderate", "high")

    summary = _summary(client, headers, LUIS)
    tiers = _tiers(summary)
    assert tiers
    assert all(t == INSUFFICIENT for t in tiers), tiers
    assert INSUFFICIENT in _text(summary)
    assert not LOW_WORD.search(_text(summary))


def test_tc213_worklist_shows_thin_patients_as_insufficient_never_low(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, "clinician")
    _load(client, headers, LUIS, HANNAH, OMAR, PRIYA)
    for patient in (LUIS, HANNAH, OMAR, PRIYA):
        _score(client, headers, patient)

    response = client.get("/api/worklist", headers=headers)
    assert response.status_code == 200, response.text
    body = response.json()

    for patient in (LUIS, HANNAH, OMAR):
        rows = _rows_for(body, patient)
        assert rows, patient
        for row in rows:
            text = _text(row)
            assert INSUFFICIENT in text, (patient, row)
            assert not LOW_WORD.search(text), (patient, row)

    priya_rows = _rows_for(body, PRIYA)
    assert priya_rows
    assert any("low" in _tiers(row) for row in priya_rows)


def test_tc214_insufficient_history_summary_lists_what_we_need(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, "clinician")
    _load(client, headers, LUIS)
    _score(client, headers, LUIS)

    summary = _summary(client, headers, LUIS)
    text = _text(summary)
    assert "what we need" in text or any(
        "whatweneed" in str(k).lower().replace("_", "").replace(" ", "")
        for item in _walk(summary)
        if isinstance(item, dict)
        for k in item
    )
    assert "intake" in text
    assert "insurer" in text
    assert "crp" in text or "hla-b27" in text


def test_tc294_insufficient_history_has_what_we_need_and_no_scored_workup(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, "clinician")
    _load(client, headers, LUIS)
    summary = _summary(client, headers, LUIS)

    tiers = _tiers(summary)
    assert tiers
    assert all(t == INSUFFICIENT for t in tiers), tiers

    need = None
    for item in _walk(summary):
        if isinstance(item, dict):
            for key, value in item.items():
                if "whatweneed" in key.lower().replace("_", "").replace(" ", ""):
                    need = value
    assert need, summary
    need_text = _text(need)
    assert "intake" in need_text
    assert "insurer" in need_text
    assert "crp" in need_text or "hla-b27" in need_text

    for item in _walk(summary):
        if isinstance(item, dict):
            for key, value in item.items():
                if key in ("suggestedWorkup", "workup"):
                    assert not any(
                        "reason" in str(k).lower()
                        for sub in _walk(value)
                        if isinstance(sub, dict)
                        for k in sub
                    ), value
    assert not LOW_WORD.search(_text(summary))


def test_tc216_patient_with_enough_history_has_no_what_we_need_list(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, "clinician")
    _load(client, headers, MARCUS)
    _score(client, headers, MARCUS)

    summary = _summary(client, headers, MARCUS)
    tiers = _tiers(summary)
    assert tiers
    assert all(t == "moderate" for t in tiers), tiers
    text = _text(summary)
    assert "what we need" not in text
    for item in _walk(summary):
        if isinstance(item, dict):
            for key, value in item.items():
                if "whatweneed" in key.lower().replace("_", "").replace(" ", ""):
                    assert not value


def test_tc217_evaluation_reports_full_insufficient_history_coverage(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, "clinician")
    _load(client, headers, LUIS, HANNAH, OMAR)

    start = client.post("/api/evaluation/runs", headers=headers, json={"threshold": 0.5})
    assert start.status_code == 202, start.text
    started = start.json()
    run_id = started.get("runId") or started.get("id")
    assert run_id

    result: Any = {}
    for _ in range(60):
        read = client.get(f"/api/evaluation/runs/{run_id}", headers=headers)
        assert read.status_code == 200, read.text
        result = read.json()
        state = str(result.get("status", "")).lower()
        if state in ("complete", "completed", "done", "finished", "succeeded"):
            break
        time.sleep(1)
    else:
        raise AssertionError(f"evaluation run {run_id} did not finish: {result}")

    coverage = [
        value
        for item in _walk(result)
        if isinstance(item, dict)
        for key, value in item.items()
        if "coverage" in key.lower() and "insufficient" in key.lower() or key.lower() == "coverage"
    ]
    assert coverage, result
    assert any(str(c).strip().rstrip("%") in ("100", "100.0", "1", "1.0") for c in coverage), (
        coverage
    )

    for patient in (LUIS, HANNAH, OMAR):
        rows = _rows_for(result, patient)
        for row in rows:
            assert INSUFFICIENT in _text(row), (patient, row)
            assert not LOW_WORD.search(_text(row)), (patient, row)
    assert any(_rows_for(result, p) for p in (LUIS, HANNAH, OMAR)) or INSUFFICIENT in _text(result)


def test_tc219_demo_viewer_cannot_start_an_evaluation_run(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, "demo-viewer")

    response = client.post("/api/evaluation/runs", headers=headers, json={"threshold": 0.5})
    assert response.status_code in (401, 403), response.text
    assert "runId" not in response.text
    assert response.status_code != 202


def test_tc220_low_tier_comes_with_not_a_negative_finding_wording(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, "clinician")
    _load(client, headers, PRIYA)
    _score(client, headers, PRIYA)

    summary = _summary(client, headers, PRIYA)
    assert "low" in _tiers(summary)
    text = _text(summary)
    assert "not a negative finding" in text
    assert "absence of a flag" in text
