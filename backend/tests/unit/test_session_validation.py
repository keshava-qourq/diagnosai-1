"""AC-138 and AC-139: idle expiry and deactivated accounts."""

import secrets
from datetime import UTC, datetime, timedelta
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import USER_ROLE, ensure_user, find_user
from app.models import UserSession


def _sign_in(client: TestClient, db_session: Session) -> tuple[str, str, dict[str, str]]:
    email = f"idle-{uuid4().hex[:12]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role=USER_ROLE)
    r = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert r.status_code == 200
    return email, pw, {"Authorization": f"Bearer {r.json()['token']}"}


def test_ac138_an_idle_session_expires(client: TestClient, db_session: Session) -> None:
    email, _, headers = _sign_in(client, db_session)
    user = find_user(db_session, email)
    row = db_session.scalars(select(UserSession).where(UserSession.user_id == user.id)).one()
    row.last_active_at = datetime.now(UTC) - timedelta(hours=2)
    db_session.flush()

    assert client.get("/api/auth/me", headers=headers).status_code == 401


def test_ac138_an_active_session_stays_valid(client: TestClient, db_session: Session) -> None:
    _, _, headers = _sign_in(client, db_session)

    assert client.get("/api/auth/me", headers=headers).status_code == 200


def test_ac139_a_deactivated_account_is_refused_and_cannot_sign_in(
    client: TestClient, db_session: Session
) -> None:
    email, pw, headers = _sign_in(client, db_session)
    find_user(db_session, email).is_active = False
    db_session.flush()

    assert client.get("/api/auth/me", headers=headers).status_code == 401
    again = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert again.status_code == 401
