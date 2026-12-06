"""Replay (US-013): GET /api/patients/{patient_id}/replay."""

import json
import re
from datetime import date
from typing import Any

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import ensure_user

DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def _replay(c: TestClient, patient: str) -> Any:
    response = c.get(f"/api/patients/{patient}/replay")
    assert response.status_code == 200, response.text
    return response.json()


def _walk(node: Any) -> list[Any]:
    found: list[Any] = [node]
    if isinstance(node, dict):
        for value in node.values():
            found.extend(_walk(value))
    elif isinstance(node, list):
        for value in node:
            found.extend(_walk(value))
    return found


def _tier(data: Any, word: str) -> Any:
    """The smallest object that names the tier, or the value under a key naming it."""
    best: Any = None
    for node in _walk(data):
        if not isinstance(node, dict):
            continue
        for key, value in node.items():
            if word in str(key).lower() and isinstance(value, (dict, list)):
                if best is None or len(json.dumps(value)) < len(json.dumps(best)):
                    best = value
        own = " ".join(str(v) for v in node.values() if not isinstance(v, (dict, list))).lower()
        if re.search(rf"\b{word}\b", own):
            if best is None or len(json.dumps(node)) < len(json.dumps(best)):
                best = node
    return best


def _blob(node: Any) -> str:
    return json.dumps(node)


def test_tc188_replay_returns_earliest_moderate_and_high_with_evidence(
    auth_client: TestClient,
) -> None:
    data = _replay(auth_client, "synth-hero-01")
    moderate = _tier(data, "moderate")
    high = _tier(data, "high")
    assert moderate is not None and high is not None
    assert "2020-09-14" in _blob(moderate)
    assert "2021-03-03" not in _blob(moderate)
    assert "2019-02-12" in _blob(moderate)
    assert "2020-08-05" in _blob(moderate)
    assert "2021-03-03" in _blob(high)
    assert "2020-09-14" in _blob(high)
    assert "2022-01-14" not in _blob(high)


def test_tc189_replay_never_reaches_high(auth_client: TestClient) -> None:
    data = _replay(auth_client, "synth-hero-02")
    moderate = _tier(data, "moderate")
    assert moderate is not None
    assert "2021-10-02" in _blob(moderate)
    high = _tier(data, "high")
    if high is not None:
        assert not DATE.search(_blob(high)), high


def test_tc190_replay_for_unknown_patient_is_refused(auth_client: TestClient) -> None:
    response = auth_client.get("/api/patients/synth-unknown-999/replay")
    assert response.status_code == 404, response.text


def test_tc192_lead_time_is_earliest_tier_date_to_diagnosis(auth_client: TestClient) -> None:
    data = _replay(auth_client, "synth-hero-01")
    text = _blob(data)
    assert "2023-06-10" in text
    assert "2020-09-14" in text
    days = [
        v
        for n in _walk(data)
        if isinstance(n, dict)
        for k, v in n.items()
        if "lead" in str(k).lower() and "day" in str(k).lower()
    ]
    assert 999 in days or "999" in text


def test_tc193_no_lead_time_without_diagnosis_date(auth_client: TestClient) -> None:
    data = _replay(auth_client, "synth-hero-02")
    assert "2021-10-02" in _blob(data)
    for node in _walk(data):
        if isinstance(node, dict):
            for key, value in node.items():
                if "lead" in str(key).lower() and "day" in str(key).lower():
                    assert value is None, (key, value)
    assert not re.search(r"\b\d+\s+days\b", _blob(data).lower())


# --- US-034: demo-viewer replay ---------------------------------------------------

VIEWER_EMAIL = "demo.viewer@example.com"
MARCUS = "synth-hero-01"


def _viewer(client: TestClient, db_session: Session) -> dict[str, str]:
    pw = "Replay-Demo-42!"
    ensure_user(db_session, email=VIEWER_EMAIL, password=pw, role="demo-viewer")
    response = client.post("/api/auth/login", json={"email": VIEWER_EMAIL, "password": pw})
    assert response.status_code == 200, response.text
    tok = response.json()["token"]
    assert tok
    return {"Authorization": f"Bearer {tok}"}


def _viewer_replay(client: TestClient, h: dict[str, str]) -> Any:
    response = client.get(f"/api/patients/{MARCUS}/replay", headers=h)
    assert response.status_code == 200, response.text
    return response.json()


def _tiers(data: Any) -> dict[str, Any]:
    return {t["tier"].lower(): t for t in data["earliestTiers"]}


def test_tc474_replay_for_marcus_returns_both_tracks(
    client: TestClient, db_session: Session
) -> None:
    h = _viewer(client, db_session)
    data = _viewer_replay(client, h)
    assert data["patientId"] == MARCUS
    assert data["steps"]
    assert data["simulatedDiagnosisDate"]
    tiers = _tiers(data)
    assert "moderate" in tiers and "high" in tiers
    for t in tiers.values():
        assert t["reached"] is True
        assert DATE.fullmatch(t["date"])
        assert t["evidence"]


def test_tc476_replay_for_unknown_patient_is_refused(
    client: TestClient, db_session: Session
) -> None:
    h = _viewer(client, db_session)
    response = client.get("/api/patients/synth-hero-99/replay", headers=h)
    assert response.status_code == 404, response.text
    assert "earliestTiers" not in response.text
    assert "steps" not in response.text


def test_tc477_replay_states_lead_time_and_linked_facts(
    client: TestClient, db_session: Session
) -> None:
    h = _viewer(client, db_session)
    data = _viewer_replay(client, h)
    assert data["leadTimeStatement"]
    assert data["leadTimeYears"] is not None
    assert data["leadTimeMonths"] is not None
    facts = data["unconnectedFacts"]
    assert len(facts) >= 1
    for fact in facts:
        assert fact["sourceLinks"]
    link = facts[0]["sourceLinks"][0]
    source = client.get(f"/api/sources/{link['sourceType']}/{link['sourceRefId']}", headers=h)
    assert source.status_code == 200, source.text
    assert source.json()


def test_tc479_unknown_source_reference_does_not_resolve(
    client: TestClient, db_session: Session
) -> None:
    h = _viewer(client, db_session)
    response = client.get("/api/sources/claim/NOSUCH-0000", headers=h)
    assert response.status_code == 404, response.text


def test_tc480_first_high_date_is_at_least_two_years_before_diagnosis(
    client: TestClient, db_session: Session
) -> None:
    h = _viewer(client, db_session)
    data = _viewer_replay(client, h)
    high = _tiers(data)["high"]
    assert high["reached"] is True
    high_date = date.fromisoformat(high["date"])
    diagnosis = date.fromisoformat(data["simulatedDiagnosisDate"])
    try:
        limit = high_date.replace(year=high_date.year + 2)
    except ValueError:
        limit = high_date.replace(year=high_date.year + 2, day=28)
    assert limit <= diagnosis
    assert data["leadTimeYears"] >= 2


def test_tc482_replay_gives_same_dates_every_time(client: TestClient, db_session: Session) -> None:
    h = _viewer(client, db_session)
    first = _viewer_replay(client, h)
    second = _viewer_replay(client, h)
    assert _tiers(first)["high"]["date"] == _tiers(second)["high"]["date"]
    assert first["leadTimeDays"] == second["leadTimeDays"]
    assert first["leadTimeYears"] == second["leadTimeYears"]
    assert first["leadTimeMonths"] == second["leadTimeMonths"]
    assert first["leadTimeStatement"] == second["leadTimeStatement"]


def test_tc483_demo_viewer_gets_replay_but_not_case_summary(
    client: TestClient, db_session: Session
) -> None:
    h = _viewer(client, db_session)
    data = _viewer_replay(client, h)
    assert data["patientId"] == MARCUS
    summary = client.get(f"/api/patients/{MARCUS}/case-summary", headers=h)
    assert summary.status_code in (401, 403), summary.text
    assert "patientName" not in summary.text
    assert "items" not in summary.text


def test_tc485_replay_without_signing_in_is_refused(client: TestClient) -> None:
    response = client.get(f"/api/patients/{MARCUS}/replay")
    assert response.status_code in (401, 403), response.text
    assert "earliestTiers" not in response.text


def test_tc486_demo_viewer_is_refused_starting_an_evaluation_run(
    client: TestClient, db_session: Session
) -> None:
    h = _viewer(client, db_session)
    response = client.post("/api/evaluation/runs", headers=h, json={"threshold": 0.70})
    assert response.status_code in (401, 403), response.text
