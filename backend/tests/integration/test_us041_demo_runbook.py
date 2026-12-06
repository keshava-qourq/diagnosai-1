"""Demo runbook journeys (US-041): the pass test of each of the seven journeys."""

import json
import re
import secrets
from typing import Any

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import ensure_user
from app.main import app

MARCUS = "synth-hero-01"
PRIYA = "synth-hero-02"
HANNAH = "synth-hero-03"
MAYA = "synth-hero-04"
LUIS = "synth-hero-05"
DANA = "synth-hero-06"
LOW_WORD = re.compile(r"\blow\b", re.IGNORECASE)


def _sign_in(client: TestClient, db_session: Session, email: str, role: str) -> dict[str, str]:
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role=role)
    response = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert response.status_code == 200, response.text
    tok = response.json()["token"]
    assert tok
    return {"Authorization": f"Bearer {tok}"}


def _elena(client: TestClient, db_session: Session) -> dict[str, str]:
    return _sign_in(client, db_session, "elena.ward@example.com", "clinician")


def _text(node: Any) -> str:
    return json.dumps(node).lower()


def _walk(node: Any) -> list[Any]:
    found: list[Any] = [node]
    if isinstance(node, dict):
        for value in node.values():
            found.extend(_walk(value))
    elif isinstance(node, list):
        for value in node:
            found.extend(_walk(value))
    return found


def _tiers(node: Any) -> list[str]:
    tiers: list[str] = []
    for item in _walk(node):
        if isinstance(item, dict):
            for key, value in item.items():
                if "tier" in key.lower() and isinstance(value, str):
                    tiers.append(value.strip().lower())
    return tiers


def _summary(client: TestClient, headers: dict[str, str], pid: str) -> Any:
    response = client.get(f"/api/patients/{pid}/case-summary", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def _link(client: TestClient, headers: dict[str, str], pid: str) -> str:
    response = client.post(
        f"/api/patients/{pid}/links",
        headers=headers,
        json={"kind": "invite", "expiresInHours": 168},
    )
    assert response.status_code == 201, response.text
    tok = response.json()["token"]
    assert tok
    return tok


def _worklist(client: TestClient, headers: dict[str, str], **params: str) -> list[dict[str, Any]]:
    response = client.get("/api/worklist", headers=headers, params=params)
    assert response.status_code == 200, response.text
    return response.json()["items"]


def test_tc517_personas_exist_and_patient_link_opens(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, "presenter@example.com", "clinician")
    response = client.get("/api/demo/personas", headers=headers)
    assert response.status_code == 200, response.text
    data = response.json()
    if isinstance(data, dict):
        listing = next((v for v in data.values() if isinstance(v, list)), [])
    else:
        listing = data
    assert len(listing) == 6, response.text
    text = _text(listing)
    for name in ("marcus", "priya", "hannah", "maya", "luis", "dana"):
        assert name in text, name
    tok = _link(client, headers, MARCUS)
    story = TestClient(app).get(f"/api/portal/{tok}/health-story")
    assert story.status_code == 200, story.text
    low = story.text.lower()
    assert "synthetic" in low
    assert "tier" not in low
    assert "score" not in low


def test_tc519_marcus_high_at_least_two_years_early(
    client: TestClient, db_session: Session
) -> None:
    headers = _elena(client, db_session)
    replay = client.get(f"/api/patients/{MARCUS}/replay", headers=headers)
    assert replay.status_code == 200, replay.text
    text = _text(replay.json())
    assert "high" in text
    leads: list[float] = []
    for node in _walk(replay.json()):
        if isinstance(node, dict):
            for key, value in node.items():
                k = key.lower()
                if "lead" in k and isinstance(value, (int, float)) and not isinstance(value, bool):
                    if "year" in k:
                        leads.append(float(value))
                    elif "month" in k:
                        leads.append(float(value) / 12)
                    elif "day" in k:
                        leads.append(float(value) / 365)
    assert leads, replay.text
    assert max(leads) >= 2
    summary = _text(_summary(client, headers, MARCUS))
    assert "high" in summary
    assert "hla-b27" in summary
    assert "uveitis" in summary
    assert "nsaid" in summary
    assert "back pain" in summary


def test_tc520_priya_flagged_with_conflicting_labels(
    client: TestClient, db_session: Session
) -> None:
    headers = _elena(client, db_session)
    data = _summary(client, headers, PRIYA)
    tiers = _tiers(data)
    assert any(t in ("moderate", "high") for t in tiers), tiers
    text = _text(data)
    assert "fibromyalgia" in text
    assert "anxiety" in text
    assert "hla-b27" in text
    assert "crp" in text
    assert "do not rule out" in text or "does not rule out" in text or "not rule out" in text


def test_tc521_hannah_not_high_with_counter_evidence(
    client: TestClient, db_session: Session
) -> None:
    headers = _elena(client, db_session)
    data = _summary(client, headers, HANNAH)
    tiers = _tiers(data)
    assert tiers
    assert "high" not in tiers, tiers
    text = _text(data)
    assert "osteitis condensans ilii" in text
    assert "postpartum" in text or "delivery" in text
    assert "erosion" in text
    assert "crp" in text
    assert "standing" in text
    assert "iliac" in text


def test_tc522_maya_flagged_only_after_intake(client: TestClient, db_session: Session) -> None:
    headers = _elena(client, db_session)
    before = _summary(client, headers, MAYA)
    assert not any(t in ("moderate", "high") for t in _tiers(before)), _tiers(before)
    assert "chiropract" not in _text(before)

    tok = _link(client, headers, MAYA)
    portal = TestClient(app)
    nxt = portal.get(f"/api/portal/{tok}/intake/next")
    assert nxt.status_code == 200, nxt.text
    question = nxt.json()["question"]
    assert question is not None
    qtext = (question["questionId"] + " " + question["text"]).lower()
    assert "out of pocket" in qtext or "cash" in qtext or "paid" in qtext or "back care" in qtext

    body: dict[str, Any] = {"questionId": question["questionId"]}
    options = question.get("options") or []
    if options:
        body["answer"] = next((o for o in options if "yes" in o.lower()), options[0])
    else:
        body["answer"] = "Yes, saw a chiropractor for back pain for about 2 years, paid cash"
    saved = portal.post(f"/api/portal/{tok}/intake/answers", json=body)
    assert saved.status_code in (200, 201), saved.text
    assert saved.json()["saved"] is True

    after = _summary(client, headers, MAYA)
    assert any(t in ("moderate", "high") for t in _tiers(after)), _tiers(after)
    text = _text(after)
    assert "chiropract" in text
    assert "patient" in text
    assert "uveitis" in text or "eye" in text or "iritis" in text


def test_tc523_luis_insufficient_history_no_low(client: TestClient, db_session: Session) -> None:
    headers = _elena(client, db_session)
    data = _summary(client, headers, LUIS)
    text = _text(data)
    assert "insufficient history" in text
    assert "what we need" in text
    tiers = _tiers(data)
    assert tiers
    assert all(t == "insufficient history" for t in tiers), tiers

    rows = [
        r for r in _worklist(client, headers, search="Luis", q="Luis") if r.get("patientId") == LUIS
    ]
    assert len(rows) == 1
    row = json.dumps(rows[0])
    assert "insufficient history" in row.lower()
    assert "10" in row
    assert not LOW_WORD.search(row)


def test_tc524_dana_never_high(client: TestClient, db_session: Session) -> None:
    headers = _elena(client, db_session)
    data = _summary(client, headers, DANA)
    tiers = _tiers(data)
    assert tiers
    assert all(t in ("moderate", "low", "insufficient history") for t in tiers), tiers
    text = _text(data)
    assert "fibromyalgia" in text
    assert "nsaid" in text
    assert "widespread" in text

    scored = client.post(
        f"/api/patients/{DANA}/score",
        headers=headers,
        json={"asOf": "2025-03-01", "asOfDate": "2025-03-01"},
    )
    assert scored.status_code in (200, 201), scored.text
    scored_tiers = _tiers(scored.json())
    assert scored_tiers
    assert "high" not in scored_tiers, scored_tiers


def test_tc525_negative_workup_loop(client: TestClient, db_session: Session) -> None:
    headers = _elena(client, db_session)
    assert any(t in ("moderate", "high") for t in _tiers(_summary(client, headers, PRIYA)))

    response = client.post(
        f"/api/patients/{PRIYA}/outcomes",
        headers=headers,
        json={
            "hlaB27Result": "negative",
            "crpResult": "negative",
            "crpValueMgL": 2,
            "siJointMriResult": "negative",
            "workupDate": "2025-05-12",
        },
    )
    assert response.status_code == 201, response.text
    data = response.json()
    assert data["outcome"] == "negative"
    assert "workup negative" in str(data["reason"]).lower()
    assert data["previousTier"]
    assert data["tier"] != data["previousTier"]

    text = _text(_summary(client, headers, PRIYA))
    assert "workup negative" in text
    assert str(data["previousTier"]).lower() in text

    tok = _link(client, headers, PRIYA)
    story = TestClient(app).get(f"/api/portal/{tok}/health-story")
    assert story.status_code == 200, story.text
    low = story.text.lower()
    for word in ("tier", "score", "axial spondyloarthritis", "ankylosing", "spondyloarthritis"):
        assert word not in low, word


def test_tc533_decision_recorded_and_exported(client: TestClient, db_session: Session) -> None:
    headers = _elena(client, db_session)
    reason = "Pattern fits history and labs"
    response = client.post(
        f"/api/patients/{MARCUS}/decisions",
        headers=headers,
        json={"decision": "agree", "reason": reason},
    )
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["decision"] == "agree"
    assert body["reason"] == reason
    assert body["authorEmail"] == "elena.ward@example.com"
    assert body["recordedAt"]
    assert body["tierShown"]
    assert body["packVersion"]

    export = client.get("/api/decisions/export", headers=headers)
    assert export.status_code == 200, export.text
    mine = [d for d in export.json()["decisions"] if d["patientId"] == MARCUS]
    assert mine
    assert mine[-1]["reason"] == reason
    assert mine[-1]["tierShown"] == body["tierShown"]
    assert mine[-1]["packVersion"] == body["packVersion"]


def test_tc534_environment_at_starting_state(client: TestClient, db_session: Session) -> None:
    headers = _elena(client, db_session)
    export = client.get("/api/decisions/export", headers=headers)
    assert export.status_code == 200, export.text
    assert export.json()["decisions"] == []

    text = _text(_summary(client, headers, PRIYA))
    assert "workup negative" not in text
    assert "previoustier" not in text

    rows = {r["patientId"]: r for r in _worklist(client, headers)}
    for pid in (MARCUS, PRIYA, HANNAH, MAYA, LUIS, DANA):
        assert pid in rows, pid
    assert "high" in json.dumps(rows[MARCUS]).lower()
    assert "insufficient history" in json.dumps(rows[LUIS]).lower()
