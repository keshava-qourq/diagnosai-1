"""Worklist (US-021): GET /api/worklist ordering, hero tiers, filter, search, current tier."""

import secrets
from typing import Any
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import ensure_user

CLINICIAN_ROLE = "clinician"
VIEWER_ROLE = "demo-viewer"
RANK = {"high": 0, "moderate": 1, "insufficient history": 2, "low": 3}


def _sign_in(client: TestClient, db_session: Session, role: str) -> dict[str, str]:
    email = f"{role}-{uuid4().hex[:10]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role=role)
    response = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert response.status_code == 200, response.text
    tok = response.json()["token"]
    assert tok
    return {"Authorization": f"Bearer {tok}"}


def _worklist(client: TestClient, headers: dict[str, str], **params: str) -> dict[str, Any]:
    response = client.get("/api/worklist", headers=headers, params=params)
    assert response.status_code == 200, response.text
    return response.json()


def _tier(row: dict[str, Any]) -> str:
    return str(row["tier"]).strip().lower()


def _by_id(body: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {row["patientId"]: row for row in body["items"]}


def _ids(prefix_from: int, prefix_to: int, prefix: str) -> set[str]:
    return {f"{prefix}{n}" for n in range(prefix_from, prefix_to + 1)}


def test_tc263_worklist_is_ordered_by_status(client: TestClient, db_session: Session) -> None:
    headers = _sign_in(client, db_session, CLINICIAN_ROLE)
    body = _worklist(client, headers)
    cohort = _ids(3001, 3008, "P-")
    rows = [row for row in body["items"] if row["patientId"] in cohort]
    assert {row["patientId"] for row in rows} == cohort
    expected = {
        "P-3001": "high",
        "P-3002": "moderate",
        "P-3003": "insufficient history",
        "P-3004": "low",
        "P-3005": "high",
        "P-3006": "moderate",
        "P-3007": "insufficient history",
        "P-3008": "low",
    }
    for row in rows:
        assert _tier(row) == expected[row["patientId"]], row
    ranks = [RANK[_tier(row)] for row in body["items"]]
    assert ranks == sorted(ranks)
    assert body["orderingRule"]


def test_tc265_worklist_is_refused_without_a_session(client: TestClient) -> None:
    response = client.get("/api/worklist")
    assert response.status_code in (401, 403), response.text
    assert "items" not in response.text
    assert "patientName" not in response.text


def test_tc266_demo_viewer_is_refused_the_worklist(client: TestClient, db_session: Session) -> None:
    headers = _sign_in(client, db_session, VIEWER_ROLE)
    response = client.get("/api/worklist", headers=headers)
    assert response.status_code in (401, 403), response.text
    assert "items" not in response.text
    assert "patientName" not in response.text


def test_tc267_hero_personas_have_expected_statuses(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, CLINICIAN_ROLE)
    rows = _by_id(_worklist(client, headers))
    allowed = {
        "synth-hero-01": {"high"},
        "synth-hero-02": {"moderate", "high"},
        "synth-hero-03": {"moderate", "low"},
        "synth-hero-04": {"moderate", "high"},
        "synth-hero-05": {"insufficient history"},
        "synth-hero-06": {"moderate", "low"},
    }
    for pid, tiers in allowed.items():
        assert pid in rows, pid
        assert _tier(rows[pid]) in tiers, (pid, rows[pid])
    assert _tier(rows["synth-hero-06"]) != "high"


def test_tc269_status_filter_returns_matching_rows_and_count(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, CLINICIAN_ROLE)
    body = _worklist(client, headers, status="High", tier="High")
    cohort = _ids(4001, 4060, "P-")
    assert body["items"]
    assert all(_tier(row) == "high" for row in body["items"])
    assert len([row for row in body["items"] if row["patientId"] in cohort]) == 12
    assert body["matchingCount"] == len(body["items"])
    assert body["matchingCount"] >= 12


def test_tc270_search_by_name_and_identifier(client: TestClient, db_session: Session) -> None:
    headers = _sign_in(client, db_session, CLINICIAN_ROLE)
    body = _worklist(client, headers, search="Lopez", q="Lopez")
    assert {row["patientId"] for row in body["items"]} == {"P-4010", "P-4011"}
    assert all("lopez" in str(row["patientName"]).lower() for row in body["items"])
    assert body["matchingCount"] == 2

    body = _worklist(client, headers, search="P-4010", q="P-4010")
    assert [row["patientId"] for row in body["items"]] == ["P-4010"]
    assert "Maria Lopez" in str(body["items"][0]["patientName"])
    assert body["matchingCount"] == 1


def test_tc271_status_filter_and_search_together(client: TestClient, db_session: Session) -> None:
    headers = _sign_in(client, db_session, CLINICIAN_ROLE)
    body = _worklist(client, headers, status="Moderate", tier="Moderate", search="Lopez", q="Lopez")
    assert [row["patientId"] for row in body["items"]] == ["P-4010"]
    assert _tier(body["items"][0]) == "moderate"
    assert body["matchingCount"] == 1
    assert "P-4011" not in {row["patientId"] for row in body["items"]}


def test_tc272_search_with_no_match_returns_zero(client: TestClient, db_session: Session) -> None:
    headers = _sign_in(client, db_session, CLINICIAN_ROLE)
    body = _worklist(client, headers, search="Zzyzx", q="Zzyzx")
    assert body["items"] == []
    assert body["matchingCount"] == 0


def test_tc275_refreshed_worklist_shows_new_tier_and_date(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, CLINICIAN_ROLE)

    before = _by_id(_worklist(client, headers, search="Quinn", q="Quinn"))
    assert "P-5001" in before
    assert _tier(before["P-5001"]) == "moderate"
    assert "2025-03-01" in str(before["P-5001"]["lastScoredDate"])

    scored = client.post(
        "/api/patients/P-5001/score",
        headers=headers,
        json={"asOf": "2025-03-10", "asOfDate": "2025-03-10"},
    )
    assert scored.status_code in (200, 201), scored.text

    after = _by_id(_worklist(client, headers, search="Quinn", q="Quinn"))
    assert "P-5001" in after
    assert _tier(after["P-5001"]) == "high"
    assert "2025-03-10" in str(after["P-5001"]["lastScoredDate"])

    reed = _by_id(_worklist(client, headers, search="Reed", q="Reed"))
    assert "P-5002" in reed
    assert _tier(reed["P-5002"]) == "low"
    assert "2025-03-01" in str(reed["P-5002"]["lastScoredDate"])
