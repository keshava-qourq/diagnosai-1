"""US-038: a session ends on sign-out, inactivity or deactivation."""

import secrets
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.auth import ensure_user

CLINICIAN_ROLE = "clinician"


def _addr(tag: str) -> str:
    return f"{tag}-{uuid4().hex[:10]}@example.com"


def _bearer(tok: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {tok}"}


def _signed_in(client: TestClient, db_session: Session, tag: str) -> tuple[str, str, str]:
    email = _addr(tag)
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role=CLINICIAN_ROLE)
    response = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert response.status_code == 200, response.text
    tok = response.json()["token"]
    assert tok
    return email, pw, tok


def _idle(db_session: Session, email: str, minutes: int) -> None:
    """Move the user's sessions back in time, as if they had been idle `minutes`."""
    db_session.execute(
        text(
            "UPDATE sessions SET last_active_at = last_active_at - make_interval(mins => :m), "
            "created_at = created_at - make_interval(mins => :m) "
            "WHERE user_id = (SELECT id FROM users WHERE email = :e)"
        ),
        {"m": minutes, "e": email},
    )
    db_session.flush()


def test_tc001_signed_out_session_is_refused_afterwards(
    client: TestClient, db_session: Session
) -> None:
    email, _pw, tok = _signed_in(client, db_session, "clinician")

    me = client.get("/api/auth/me", headers=_bearer(tok))
    assert me.status_code == 200
    assert me.json()["email"] == email

    out = client.post("/api/auth/logout", headers=_bearer(tok))
    assert out.status_code == 200

    me_after = client.get("/api/auth/me", headers=_bearer(tok))
    assert me_after.status_code == 401
    assert email not in me_after.text

    worklist = client.get("/api/worklist", headers=_bearer(tok))
    assert worklist.status_code == 401


def test_tc003_signing_out_twice_with_the_same_session_is_refused(
    client: TestClient, db_session: Session
) -> None:
    _email, _pw, tok = _signed_in(client, db_session, "clinician")

    first = client.post("/api/auth/logout", headers=_bearer(tok))
    assert first.status_code == 200

    second = client.post("/api/auth/logout", headers=_bearer(tok))
    assert second.status_code == 401


def test_tc004_idle_session_expires_and_returns_no_patient_data(
    client: TestClient, db_session: Session
) -> None:
    email, _pw, tok = _signed_in(client, db_session, "clinician")
    _idle(db_session, email, 16)

    me = client.get("/api/auth/me", headers=_bearer(tok))
    assert me.status_code == 401
    assert email not in me.text

    worklist = client.get("/api/worklist", headers=_bearer(tok))
    assert worklist.status_code == 401

    timeline = client.get("/api/patients/patient-001/timeline", headers=_bearer(tok))
    assert timeline.status_code == 401


def test_tc006_activity_within_the_period_keeps_the_session_alive(
    client: TestClient, db_session: Session
) -> None:
    email, _pw, tok = _signed_in(client, db_session, "clinician")

    _idle(db_session, email, 10)
    first = client.get("/api/auth/me", headers=_bearer(tok))
    assert first.status_code == 200
    assert first.json()["email"] == email

    _idle(db_session, email, 10)
    second = client.get("/api/auth/me", headers=_bearer(tok))
    assert second.status_code == 200
    assert second.json()["email"] == email


def test_tc007_deactivated_accounts_session_and_sign_in_are_refused(
    client: TestClient, db_session: Session
) -> None:
    email, pw, tok = _signed_in(client, db_session, "nurse.lee")
    assert client.get("/api/auth/me", headers=_bearer(tok)).status_code == 200

    db_session.execute(text("UPDATE users SET is_active = false WHERE email = :e"), {"e": email})
    db_session.flush()

    me = client.get("/api/auth/me", headers=_bearer(tok))
    assert me.status_code == 401
    assert email not in me.text

    worklist = client.get("/api/worklist", headers=_bearer(tok))
    assert worklist.status_code == 401

    login = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert login.status_code in (401, 403)
    assert "token" not in login.json()
