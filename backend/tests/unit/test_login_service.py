"""AC-129 and AC-130: sign in, refusal that gives nothing away, current account."""

import secrets
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import USER_ROLE, ensure_user


def _account(db_session: Session) -> tuple[str, str]:
    email = f"login-{uuid4().hex[:12]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role=USER_ROLE)
    return email, pw


def test_ac129_login_returns_token_and_role(client: TestClient, db_session: Session) -> None:
    email, pw = _account(db_session)

    response = client.post("/api/auth/login", json={"email": email, "password": pw})

    assert response.status_code == 200
    body = response.json()
    assert body["role"] == USER_ROLE
    assert body["passwordChangeRequired"] is False
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {body['token']}"})
    assert me.status_code == 200
    assert me.json()["email"] == email
    assert me.json()["role"] == USER_ROLE


def test_ac130_unknown_email_and_wrong_password_are_refused_alike(
    client: TestClient, db_session: Session
) -> None:
    email, _ = _account(db_session)
    other = secrets.token_urlsafe(16)

    wrong = client.post("/api/auth/login", json={"email": email, "password": other})
    unknown = client.post(
        "/api/auth/login", json={"email": f"x-{uuid4().hex[:8]}@example.com", "password": other}
    )

    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json()


def test_ac129_me_without_a_token_is_refused(client: TestClient) -> None:
    assert client.get("/api/auth/me").status_code == 401
    bad = client.get("/api/auth/me", headers={"Authorization": "Bearer nope"})
    assert bad.status_code == 401
