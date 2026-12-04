"""Worklist reason, history span and intake completeness (US-022): GET /api/worklist."""

import re
import secrets
from typing import Any
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import ensure_user


def _headers(client: TestClient, db_session: Session) -> dict[str, str]:
    email = f"clinician-{uuid4().hex[:10]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role="clinician")
    response = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert response.status_code == 200, response.text
    tok = response.json()["token"]
    assert tok
    return {"Authorization": f"Bearer {tok}"}


def _rows(client: TestClient, headers: dict[str, str], **params: str) -> dict[str, dict[str, Any]]:
    response = client.get("/api/worklist", headers=headers, params=params)
    assert response.status_code == 200, response.text
    return {row["patientId"]: row for row in response.json()["items"]}


def _tier(row: dict[str, Any]) -> str:
    return str(row["tier"]).strip().lower()


def test_tc229_high_row_has_one_sentence_reason_naming_signals(
    client: TestClient, db_session: Session
) -> None:
    headers = _headers(client, db_session)
    rows = _rows(client, headers)
    assert "synth-high-01" in rows
    row = rows["synth-high-01"]
    assert _tier(row) == "high"
    reason = str(row["reason"]).strip()
    low = reason.lower()
    assert "back" in low and "pain" in low
    assert "nsaid" in low
    assert "uveitis" in low
    assert "30" in low
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", reason) if s.strip()]
    assert len(sentences) == 1, reason
    assert "\n" not in reason


def test_tc231_every_row_states_span_and_intake(client: TestClient, db_session: Session) -> None:
    headers = _headers(client, db_session)
    rows = _rows(client, headers)
    assert "synth-high-01" in rows and "synth-mod-02" in rows

    priya = rows["synth-high-01"]
    assert "2014-03-14" in str(priya["earliestReachableDate"])
    assert "12" in str(priya["historySpan"]) and "year" in str(priya["historySpan"]).lower()
    assert priya["intakeComplete"] is True

    tomas = rows["synth-mod-02"]
    assert "2019-01-05" in str(tomas["earliestReachableDate"])
    assert "7" in str(tomas["historySpan"]) and "year" in str(tomas["historySpan"]).lower()
    assert tomas["intakeComplete"] is False


def test_tc232_low_row_states_span_and_intake(client: TestClient, db_session: Session) -> None:
    headers = _headers(client, db_session)
    rows = _rows(client, headers, status="Low", tier="Low")
    assert "synth-low-01" in rows
    grace = rows["synth-low-01"]
    assert _tier(grace) == "low"
    assert "2012-06-02" in str(grace["earliestReachableDate"])
    assert "14" in str(grace["historySpan"]) and "year" in str(grace["historySpan"]).lower()
    assert grace["intakeComplete"] is True


def test_tc234_luis_row_says_too_short_with_ten_month_span_and_no_low(
    client: TestClient, db_session: Session
) -> None:
    headers = _headers(client, db_session)
    rows = _rows(client, headers)
    assert "synth-hero-05" in rows
    luis = rows["synth-hero-05"]
    assert _tier(luis) == "insufficient history"
    reason = str(luis["reason"]).lower()
    assert "too short" in reason
    assert "score" in reason
    assert "10" in str(luis["historySpan"]) and "month" in str(luis["historySpan"]).lower()
    assert "2025-05-12" in str(luis["earliestReachableDate"])
    assert luis["intakeComplete"] is False
    assert not re.search(r"\blow\b", str(luis).lower())


def test_tc235_luis_not_listed_under_low(client: TestClient, db_session: Session) -> None:
    headers = _headers(client, db_session)
    low_rows = _rows(client, headers, status="Low", tier="Low")
    assert "synth-low-01" in low_rows
    assert "synth-hero-05" not in low_rows

    thin_rows = _rows(client, headers, status="Insufficient history", tier="Insufficient history")
    assert "synth-hero-05" in thin_rows
    assert _tier(thin_rows["synth-hero-05"]) == "insufficient history"
