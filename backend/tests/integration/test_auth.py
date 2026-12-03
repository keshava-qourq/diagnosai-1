"""Sign-in, proved on the test database. Part of the scaffold's test kit.

The `auth_client` fixture (tests/conftest.py) signs in the same way, so a failure here
explains a failure in every test that uses it.
"""

import secrets
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import USER_ROLE, ensure_user
from app.seed import seed


def test_a_signed_in_user_reads_their_profile(auth_client: TestClient) -> None:
    response = auth_client.get("/auth/me")

    assert response.status_code == 200
    assert response.json()["role"] == USER_ROLE


def test_without_a_token_the_profile_is_refused(client: TestClient) -> None:
    assert client.get("/auth/me").status_code == 401


def _email() -> str:
    """A new address per test: the database may already hold users the app seeded."""
    return f"kit-{uuid4().hex[:12]}@example.com"


def test_a_wrong_password_is_refused(client: TestClient, db_session: Session) -> None:
    email = _email()
    ensure_user(db_session, email=email, password=secrets.token_urlsafe(), role=USER_ROLE)

    response = client.post(
        "/auth/login", json={"email": email, "password": secrets.token_urlsafe()}
    )

    assert response.status_code == 401


PLACEHOLDER = "<set-at-first-login>"
CLINICIAN_ROLE = "clinician"


def _addr(tag: str) -> str:
    return f"{tag}-{uuid4().hex[:10]}@example.com"


def _bearer(tok: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {tok}"}


def _login(client: TestClient, email: str, pw: str):
    return client.post("/api/auth/login", json={"email": email, "password": pw})


def test_tc029_clinician_signs_in_and_role_is_returned(
    client: TestClient, db_session: Session
) -> None:
    email = _addr("clinician1")
    pw = "Clinic-Demo-2024!"
    ensure_user(db_session, email=email, password=pw, role=CLINICIAN_ROLE)

    response = _login(client, email, pw)
    assert response.status_code == 200
    tok = response.json()["token"]
    assert tok
    assert response.json()["passwordChangeRequired"] is False

    me = client.get("/api/auth/me", headers=_bearer(tok))
    assert me.status_code == 200
    assert me.json()["email"] == email
    assert me.json()["role"] == CLINICIAN_ROLE


def test_tc032_unknown_email_and_wrong_password_give_the_same_refusal(
    client: TestClient, db_session: Session
) -> None:
    email = _addr("clinician1")
    ensure_user(db_session, email=email, password="Clinic-Demo-2024!", role=CLINICIAN_ROLE)

    unknown = _login(client, _addr("nobody"), "Clinic-Demo-2024!")
    wrong = _login(client, email, "Wrong-Pass-000!")

    assert unknown.status_code == 401
    assert wrong.status_code == 401
    assert unknown.json() == wrong.json()
    assert unknown.text == wrong.text
    assert "token" not in unknown.json()
    assert "token" not in wrong.json()


def test_tc033_missing_email_or_password_is_refused(
    client: TestClient, db_session: Session
) -> None:
    email = _addr("clinician1")
    ensure_user(db_session, email=email, password="Clinic-Demo-2024!", role=CLINICIAN_ROLE)

    no_password = client.post("/api/auth/login", json={"email": email, "password": ""})
    no_email = client.post("/api/auth/login", json={"email": "", "password": "Clinic-Demo-2024!"})

    for response in (no_password, no_email):
        assert response.status_code in (400, 401, 422)
        body = response.json()
        assert not (isinstance(body, dict) and "token" in body)


def test_tc036_placeholder_account_must_set_password_before_patient_data(
    client: TestClient, db_session: Session
) -> None:
    email = _addr("newclinician")
    fresh = "Fresh-Pass-7391!"
    ensure_user(db_session, email=email, password=PLACEHOLDER, role=CLINICIAN_ROLE)

    response = _login(client, email, PLACEHOLDER)
    assert response.status_code == 200
    assert response.json()["passwordChangeRequired"] is True
    headers = _bearer(response.json()["token"])

    worklist = client.get("/api/worklist", headers=headers)
    assert worklist.status_code in (401, 403)
    summary = client.get("/api/patients/PT-0001/case-summary", headers=headers)
    assert summary.status_code in (401, 403)

    changed = client.post(
        "/api/auth/password",
        headers=headers,
        json={"currentPassword": PLACEHOLDER, "newPassword": fresh},
    )
    assert changed.status_code == 200
    assert changed.json()["passwordChangeRequired"] is False

    worklist = client.get("/api/worklist", headers=headers)
    assert worklist.status_code == 200


def test_tc037_placeholder_stops_working_after_first_change(
    client: TestClient, db_session: Session
) -> None:
    email = _addr("newclinician2")
    fresh = "Fresh-Pass-4820!"
    ensure_user(db_session, email=email, password=PLACEHOLDER, role=CLINICIAN_ROLE)

    first = _login(client, email, PLACEHOLDER)
    assert first.status_code == 200
    assert first.json()["passwordChangeRequired"] is True

    changed = client.post(
        "/api/auth/password",
        headers=_bearer(first.json()["token"]),
        json={"currentPassword": PLACEHOLDER, "newPassword": fresh},
    )
    assert changed.status_code == 200

    assert _login(client, email, PLACEHOLDER).status_code == 401

    again = _login(client, email, fresh)
    assert again.status_code == 200
    assert again.json()["passwordChangeRequired"] is False


def test_tc039_no_password_is_returned_by_sign_in_or_exports(
    client: TestClient, db_session: Session
) -> None:
    email = _addr("clinician1")
    pw = "Clinic-Demo-2024!"
    ensure_user(db_session, email=email, password=pw, role=CLINICIAN_ROLE)

    response = _login(client, email, pw)
    assert response.status_code == 200
    assert pw not in response.text
    assert "hash" not in response.text.lower()
    headers = _bearer(response.json()["token"])

    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert pw not in me.text
    assert "hash" not in me.text.lower()

    export = client.get("/api/decisions/export", headers=headers)
    assert export.status_code == 200
    assert pw not in export.text
    assert PLACEHOLDER not in export.text


def test_tc040_changed_password_is_not_echoed_for_two_accounts(
    client: TestClient, db_session: Session
) -> None:
    shared = "Shared-Pass-1234!"
    for tag in ("newclinician4", "newclinician5"):
        email = _addr(tag)
        ensure_user(db_session, email=email, password=PLACEHOLDER, role=CLINICIAN_ROLE)

        first = _login(client, email, PLACEHOLDER)
        assert first.status_code == 200
        assert first.json()["passwordChangeRequired"] is True

        changed = client.post(
            "/api/auth/password",
            headers=_bearer(first.json()["token"]),
            json={"currentPassword": PLACEHOLDER, "newPassword": shared},
        )
        assert changed.status_code == 200
        assert shared not in changed.text


def test_tc042_a_person_without_a_seeded_account_cannot_get_one(
    client: TestClient,
) -> None:
    email = _addr("newperson")
    pw = "Brand-New-9911!"

    first = _login(client, email, pw)
    assert first.status_code == 401
    assert "token" not in first.json()

    attempt = client.post(
        "/api/auth/password",
        json={"email": email, "currentPassword": pw, "newPassword": pw},
    )
    assert attempt.status_code == 401

    second = _login(client, email, pw)
    assert second.status_code == 401
    assert second.text == first.text


def test_the_seed_makes_its_users_once(db_session: Session) -> None:
    settings = {
        "BOOTSTRAP_ADMIN_EMAIL": _email(),
        "BOOTSTRAP_ADMIN_PASSWORD": secrets.token_urlsafe(),
        "SMOKE_TEST_EMAIL": _email(),
        "SMOKE_TEST_PASSWORD": secrets.token_urlsafe(),
    }

    assert seed(db_session, settings) == 2
    assert seed(db_session, settings) == 0
