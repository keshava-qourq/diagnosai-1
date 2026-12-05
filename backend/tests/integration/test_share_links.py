"""Sharing a case by link and QR code (US-020): AC-071 to AC-074."""

import json
import smtplib
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import ensure_user

MAYA = "synth-hero-04"
CLINICIAN = "dr.patel@example.com"
REFUSED = (401, 403, 404, 410, 422)


def _persona_token(c: TestClient) -> str:
    listing = c.get("/api/demo/personas")
    assert listing.status_code == 200, listing.text
    selected = c.get("/api/demo/personas", params={"persona": MAYA})
    assert selected.status_code == 200, selected.text
    link = selected.json()["inviteLink"]
    tok = link.get("token")
    assert tok, selected.text
    return tok


def _find(data: Any, *keys: str) -> Any:
    if isinstance(data, dict):
        for key in keys:
            if key in data and data[key] is not None:
                return data[key]
        for value in data.values():
            hit = _find(value, *keys)
            if hit is not None:
                return hit
    elif isinstance(data, list):
        for value in data:
            hit = _find(value, *keys)
            if hit is not None:
                return hit
    return None


def _share(c: TestClient, invite: str) -> dict:
    response = c.post(f"/api/portal/{invite}/share")
    assert response.status_code in (200, 201), response.text
    return response.json()


def _share_token(body: dict) -> str:
    tok = _find(body, "token", "shareToken")
    assert tok, body
    return tok


def _share_id(body: dict) -> str:
    link_id = _find(body, "linkId", "id")
    assert link_id, body
    return link_id


@pytest.fixture
def sent(monkeypatch: pytest.MonkeyPatch) -> list[tuple]:
    """Records every attempt to open an SMTP connection or send a mail."""
    calls: list[tuple] = []

    def _record(*args: Any, **kwargs: Any) -> None:
        calls.append((args, kwargs))
        raise RuntimeError("no message may be sent")

    monkeypatch.setattr(smtplib.SMTP, "__init__", _record)
    monkeypatch.setattr(smtplib.SMTP_SSL, "__init__", _record)
    return calls


def test_tc428_patient_shares_case_and_gets_a_link_and_qr_payload(
    client: TestClient,
) -> None:
    invite = _persona_token(client)
    body = _share(client, invite)

    share_tok = _share_token(body)
    assert share_tok != invite
    qr = _find(body, "qr", "qrPayload", "qrCode", "qrData")
    assert qr, body
    url = _find(body, "url", "link", "shareLink", "shareUrl")
    assert url, body
    assert share_tok in str(url)
    assert share_tok in json.dumps(qr)


def test_tc430_share_is_refused_for_an_altered_patient_token(
    client: TestClient,
) -> None:
    invite = _persona_token(client)
    bad = invite[:-1] + ("A" if invite[-1] != "A" else "B")
    response = client.post(f"/api/portal/{bad}/share")
    assert response.status_code in REFUSED, response.text
    assert MAYA not in response.text
    text = response.text.lower()
    assert "qr" not in text
    assert "sharetoken" not in text


def test_tc431_signed_in_clinician_opens_shared_case_and_gets_summary(
    client: TestClient, db_session: Session
) -> None:
    invite = _persona_token(client)
    share_tok = _share_token(_share(client, invite))

    pw = "Clinic#2024"
    login = client.post("/api/auth/login", json={"email": CLINICIAN, "password": pw})
    if login.status_code != 200:
        ensure_user(db_session, email=CLINICIAN, password=pw, role="clinician")
        login = client.post("/api/auth/login", json={"email": CLINICIAN, "password": pw})
    assert login.status_code == 200, login.text
    tok = login.json()["token"]
    assert tok

    summary = client.get(
        f"/api/patients/{MAYA}/case-summary",
        headers={"Authorization": f"Bearer {tok}", "X-Share-Token": share_tok},
        params={"shareToken": share_tok},
    )
    assert summary.status_code == 200, summary.text
    text = json.dumps(summary.json()).lower()
    assert "tier" in text
    assert "synthetic" in text
    assert "evidence" in text
    for other in range(1, 7):
        pid = f"synth-hero-0{other}"
        if pid != MAYA:
            assert pid not in text


def test_tc433_case_summary_is_refused_without_a_signed_in_clinician(
    client: TestClient,
) -> None:
    invite = _persona_token(client)
    share_tok = _share_token(_share(client, invite))

    response = client.get(
        f"/api/patients/{MAYA}/case-summary",
        headers={"X-Share-Token": share_tok},
        params={"shareToken": share_tok},
    )
    assert response.status_code == 401, response.text
    assert "tier" not in response.text
    assert MAYA not in response.text


def test_tc435_revoked_share_link_returns_no_patient_data(
    client: TestClient,
) -> None:
    invite = _persona_token(client)
    body = _share(client, invite)
    share_tok = _share_token(body)

    before = client.get(f"/api/portal/{share_tok}/health-story")
    assert before.status_code == 200, before.text

    revoked = client.delete(f"/api/links/{_share_id(body)}")
    assert revoked.status_code == 200, revoked.text

    after = client.get(f"/api/portal/{share_tok}/health-story")
    assert after.status_code in REFUSED, after.text
    assert "no longer valid" in after.text.lower()
    assert MAYA not in after.text


def test_tc437_revoked_share_link_stays_closed_on_every_patient_view(
    client: TestClient,
) -> None:
    invite = _persona_token(client)
    body = _share(client, invite)
    share_tok = _share_token(body)
    revoked = client.delete(f"/api/links/{_share_id(body)}")
    assert revoked.status_code == 200, revoked.text

    for view in ("health-story", "visit-prep"):
        response = client.get(f"/api/portal/{share_tok}/{view}")
        assert response.status_code in REFUSED, response.text
        assert "no longer valid" in response.text.lower()
        assert MAYA not in response.text


def test_tc438_sharing_by_link_sends_no_email_or_sms(client: TestClient, sent: list[tuple]) -> None:
    invite = _persona_token(client)
    body = _share(client, invite)

    text = json.dumps(body).lower()
    for word in ("sent", "email", "sms", "maya.r@example.com", "555 0104"):
        assert word not in text
    assert _find(body, "qr", "qrPayload", "qrCode", "qrData")
    assert sent == []


def test_tc440_revoking_a_share_sends_no_email_sms_or_push(
    client: TestClient, sent: list[tuple]
) -> None:
    invite = _persona_token(client)
    body = _share(client, invite)
    revoked = client.delete(f"/api/links/{_share_id(body)}")
    assert revoked.status_code == 200, revoked.text

    text = (json.dumps(body) + revoked.text).lower()
    for word in ("email", "sms", "push", "maya.r@example.com", "555 0104"):
        assert word not in text
    assert sent == []
