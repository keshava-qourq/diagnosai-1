"""AC-131 and AC-132: the placeholder gate and the set-password endpoint."""

import secrets
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import PLACEHOLDER_PASSWORD, USER_ROLE, ensure_user, find_user, verify_password


def _placeholder_session(client: TestClient, db_session: Session) -> tuple[str, dict[str, str]]:
    email = f"gate-{uuid4().hex[:12]}@example.com"
    ensure_user(db_session, email=email, password=PLACEHOLDER_PASSWORD, role=USER_ROLE)
    response = client.post(
        "/api/auth/login", json={"email": email, "password": PLACEHOLDER_PASSWORD}
    )
    assert response.status_code == 200
    assert response.json()["passwordChangeRequired"] is True
    return email, {"Authorization": f"Bearer {response.json()['token']}"}


def test_ac131_patient_data_is_blocked_until_a_new_password_is_set(
    client: TestClient, db_session: Session
) -> None:
    email, headers = _placeholder_session(client, db_session)
    runs = "/api/ingest/runs"

    assert client.get(runs, headers=headers).status_code == 403
    assert client.get("/api/auth/me", headers=headers).json()["passwordChangeRequired"] is True

    fresh = secrets.token_urlsafe(16)
    done = client.post(
        "/api/auth/password",
        headers=headers,
        json={"currentPassword": PLACEHOLDER_PASSWORD, "newPassword": fresh},
    )

    assert done.status_code == 200
    assert done.json()["passwordChangeRequired"] is False
    assert client.get(runs, headers=headers).status_code == 200
    assert verify_password(fresh, find_user(db_session, email).password_hash)


def test_ac131_a_wrong_current_password_is_refused(client: TestClient, db_session: Session) -> None:
    _, headers = _placeholder_session(client, db_session)

    response = client.post(
        "/api/auth/password",
        headers=headers,
        json={
            "currentPassword": secrets.token_urlsafe(16),
            "newPassword": secrets.token_urlsafe(16),
        },
    )

    assert response.status_code == 403


def test_ac131_a_weak_new_password_is_not_accepted(client: TestClient, db_session: Session) -> None:
    _, headers = _placeholder_session(client, db_session)

    response = client.post(
        "/api/auth/password",
        headers=headers,
        json={"currentPassword": PLACEHOLDER_PASSWORD, "newPassword": "short"},
    )

    assert response.status_code == 422


def test_ac132_set_password_needs_a_session(client: TestClient) -> None:
    response = client.post("/api/auth/password", json={"currentPassword": "a", "newPassword": "b"})

    assert response.status_code == 401
