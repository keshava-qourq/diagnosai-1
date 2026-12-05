"""Post-workup patient update (US-032): AC-114, AC-115, AC-116 through the invite link."""

import json
import re
import secrets
from typing import Any
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import ensure_user
from app.main import app

MARCUS = "synth-hero-01"
PRIYA = "synth-hero-02"
HANNAH = "synth-hero-03"
REFUSED = (401, 403, 404, 410)
DISEASES = (
    "axial spondyloarthritis",
    "axspa",
    "ankylosing spondylitis",
    "spondyloarthritis",
    "osteitis condensans",
    "likely has",
    "probably has",
)
RISK_WORDS = ("risk", "score", "tier", "insufficient history")


def _clinician(client: TestClient, db_session: Session) -> dict[str, str]:
    email = f"clinician-{uuid4().hex[:10]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role="clinician")
    response = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert response.status_code == 200, response.text
    tok = response.json()["token"]
    assert tok
    return {"Authorization": f"Bearer {tok}"}


def _issue(client: TestClient, headers: dict[str, str], pid: str) -> dict[str, Any]:
    response = client.post(
        f"/api/patients/{pid}/links",
        headers=headers,
        json={"kind": "invite", "expiresInHours": 720},
    )
    assert response.status_code == 201, response.text
    data = response.json()
    assert data["token"]
    return data


def _outcome(client: TestClient, headers: dict[str, str], pid: str, esr: bool = True) -> Any:
    body: dict[str, Any] = {
        "hlaB27Result": "negative",
        "crpResult": "negative",
        "crpValueMgL": 2,
        "siJointMriResult": "negative",
        "workupDate": "2026-03-12",
    }
    if esr:
        body["esrResult"] = "negative"
    response = client.post(f"/api/patients/{pid}/outcomes", headers=headers, json=body)
    assert response.status_code == 201, response.text
    data = response.json()
    assert data["outcome"] == "negative"
    return data


def _story(tok: str) -> Any:
    return TestClient(app).get(f"/api/portal/{tok}/health-story")


def _ok_story(tok: str) -> str:
    response = _story(tok)
    assert response.status_code == 200, response.text
    return json.dumps(response.json()).lower()


def _assert_calm(text: str, words: tuple[str, ...] = ()) -> None:
    low = text.lower()
    for word in (*DISEASES, *RISK_WORDS, *words):
        assert word not in low, word
    for level in ("high", "moderate", "low"):
        assert re.search(rf"\b{level}\b", low) is None, level
    assert re.search(r"\d+\s*%", low) is None


def _story_has_no_tier(text: str) -> None:
    for word in (*DISEASES, "risk score", "risk tier", "tier", "score"):
        assert word not in text, word
    for level in ("high", "moderate", "low"):
        assert f'"{level}"' not in text


def test_tc452_negative_workup_appears_through_existing_link(
    client: TestClient, db_session: Session
) -> None:
    headers = _clinician(client, db_session)
    link = _issue(client, headers, PRIYA)
    _outcome(client, headers, PRIYA)
    text = _ok_story(link["token"])
    assert "crp" in text
    assert "esr" in text
    assert "hla-b27" in text
    assert "mri" in text
    assert "sacroiliac" in text
    assert "symptom" in text
    assert "care team" in text or "contact" in text
    assert "ruled out" in text or "did not find" in text or "normal" in text


def test_tc454_no_update_without_a_recorded_outcome(
    client: TestClient, db_session: Session
) -> None:
    headers = _clinician(client, db_session)
    link = _issue(client, headers, MARCUS)
    response = _story(link["token"])
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["items"]
    for key, value in body.items():
        if "update" in key.lower() or "workup" in key.lower():
            assert not value, key
    text = json.dumps(body).lower()
    assert "ruled out" not in text
    assert "if your symptoms change" not in text


def test_tc455_revoked_link_does_not_show_the_update(
    client: TestClient, db_session: Session
) -> None:
    headers = _clinician(client, db_session)
    link = _issue(client, headers, PRIYA)
    _outcome(client, headers, PRIYA)
    revoked = client.delete(f"/api/links/{link['linkId']}", headers=headers)
    assert revoked.status_code in (200, 204), revoked.text
    response = _story(link["token"])
    assert response.status_code in REFUSED, response.text
    low = response.text.lower()
    assert "no longer valid" in low
    assert PRIYA not in response.text
    assert "crp" not in low
    assert "items" not in low


def test_tc456_update_has_no_score_tier_or_likely_disease(
    client: TestClient, db_session: Session
) -> None:
    headers = _clinician(client, db_session)
    link = _issue(client, headers, PRIYA)
    data = _outcome(client, headers, PRIYA)
    assert data["patientUpdateText"]
    _assert_calm(data["patientUpdateText"])
    assert "workup negative" in data["reason"].lower()
    text = _ok_story(link["token"])
    assert "crp" in text
    _story_has_no_tier(text)


def test_tc457_look_alike_pattern_is_not_named_in_update(
    client: TestClient, db_session: Session
) -> None:
    headers = _clinician(client, db_session)
    link = _issue(client, headers, HANNAH)
    data = _outcome(client, headers, HANNAH, esr=False)
    assert data["patientUpdateText"]
    _assert_calm(data["patientUpdateText"])
    text = _ok_story(link["token"])
    assert "crp" in text
    _story_has_no_tier(text)
    assert "osteitis condensans ilii" not in text


def test_tc459_update_visible_by_link_and_no_notification_sent(
    client: TestClient, db_session: Session
) -> None:
    headers = _clinician(client, db_session)
    link = _issue(client, headers, PRIYA)
    with (
        patch("smtplib.SMTP") as smtp,
        patch("smtplib.SMTP_SSL") as smtp_ssl,
        patch("urllib.request.urlopen") as urlopen,
    ):
        _outcome(client, headers, PRIYA)
        text = _ok_story(link["token"])
    assert "crp" in text
    assert smtp.call_count == 0
    assert smtp_ssl.call_count == 0
    assert urlopen.call_count == 0
    again = _story(link["token"])
    assert again.status_code == 200, again.text


def test_tc460_outcome_for_patient_without_link_sends_nothing(
    client: TestClient, db_session: Session
) -> None:
    headers = _clinician(client, db_session)
    with (
        patch("smtplib.SMTP") as smtp,
        patch("smtplib.SMTP_SSL") as smtp_ssl,
        patch("urllib.request.urlopen") as urlopen,
    ):
        data = _outcome(client, headers, MARCUS, esr=False)
    assert data["patientUpdateText"]
    assert smtp.call_count == 0
    assert smtp_ssl.call_count == 0
    assert urlopen.call_count == 0
