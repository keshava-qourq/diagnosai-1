"""AC-132 and AC-131: passwords are stored only as salted hashes; the placeholder is flagged."""

import secrets
from uuid import uuid4

from sqlalchemy.orm import Session

from app.auth import PLACEHOLDER_PASSWORD, USER_ROLE, ensure_user, find_user, verify_password


def _email() -> str:
    return f"hash-{uuid4().hex[:12]}@example.com"


def test_ac132_only_a_salted_hash_is_stored(db_session: Session) -> None:
    email = _email()
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role=USER_ROLE)

    stored = find_user(db_session, email).password_hash

    assert pw not in stored
    assert verify_password(pw, stored)


def test_ac132_the_same_password_gives_different_hashes(db_session: Session) -> None:
    pw = secrets.token_urlsafe(16)
    first, second = _email(), _email()
    ensure_user(db_session, email=first, password=pw, role=USER_ROLE)
    ensure_user(db_session, email=second, password=pw, role=USER_ROLE)

    assert find_user(db_session, first).password_hash != find_user(db_session, second).password_hash


def test_ac131_a_placeholder_account_must_change_its_password(db_session: Session) -> None:
    email = _email()
    ensure_user(db_session, email=email, password=PLACEHOLDER_PASSWORD, role=USER_ROLE)

    user = find_user(db_session, email)

    assert user.must_change_password is True
    assert PLACEHOLDER_PASSWORD not in user.password_hash
