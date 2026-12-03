"""Sign-in: an email and a password in, an opaque session token out.

Passwords are stored only as salted bcrypt hashes. A session token is random and opaque:
only its SHA-256 digest is stored (table `sessions`), so a stored row cannot be used as a
token. The token comes back as `Authorization: Bearer <token>`, never as a cookie.

A seeded account whose password is still PLACEHOLDER_PASSWORD has `must_change_password`
set; `current_user` (used by every route that returns patient data) refuses it until a new
password is set. `signed_in_user` lets it through, for /me and the set-password route.
"""

import hashlib
import os
import secrets
from datetime import UTC, datetime, timedelta
from typing import Annotated
from uuid import uuid4

import bcrypt
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app import errors
from app.api_model import ApiModel
from app.database import get_db
from app.models import User, UserSession

ADMIN_ROLE = "admin"
USER_ROLE = "user"
CLINICIAN_ROLE = "clinician"
DEMO_VIEWER_ROLE = "demo-viewer"
PLACEHOLDER_PASSWORD = "<set-at-first-login>"  # noqa: S105 - a marker, not a credential
SESSION_LIFETIME = timedelta(hours=12)
DEFAULT_IDLE_MINUTES = 15
MIN_PASSWORD_LENGTH = 8

_bearer = HTTPBearer(auto_error=False)
# Checked when the email is unknown, so both refusals cost the same time.
_DUMMY_HASH = bcrypt.hashpw(b"unused", bcrypt.gensalt()).decode()

router = APIRouter(prefix="/auth", tags=["Auth"])


class LoginRequest(ApiModel):
    email: str
    password: str


class LoginResponse(ApiModel):
    # "token", not "access_token": one word reads the same in camelCase, and it is a name
    # the platform's smoke check looks for.
    token: str


class CurrentUser(ApiModel):
    id: str
    email: str
    role: str


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode(), hashed.encode())
    except ValueError:  # not a bcrypt hash
        return False


def find_user(session: Session, email: str) -> User | None:
    return session.scalars(
        select(User).where(User.email == email).execution_options(populate_existing=True)
    ).first()


def ensure_user(session: Session, *, email: str, password: str, role: str) -> bool:
    """Create the user unless one with this email exists. True when it was created.

    A user created with the placeholder password must set a new one at first sign-in.
    """
    if find_user(session, email) is not None:
        return False
    session.add(
        User(
            id=str(uuid4()),
            email=email,
            password_hash=hash_password(password),
            role=role,
            must_change_password=password == PLACEHOLDER_PASSWORD,
        )
    )
    session.flush()
    return True


def authenticate(session: Session, email: str, password: str) -> User | None:
    """The user for a correct email and password, else None (the same for both faults)."""
    user = find_user(session, email.strip())
    if user is None:
        verify_password(password, _DUMMY_HASH)
        return None
    if not verify_password(password, user.password_hash) or not user.is_active:
        return None
    return user


def inactivity_period() -> timedelta:
    """How long a session may sit idle, from SESSION_IDLE_MINUTES (default 15)."""
    try:
        minutes = int(os.getenv("SESSION_IDLE_MINUTES", str(DEFAULT_IDLE_MINUTES)))
    except ValueError:
        minutes = DEFAULT_IDLE_MINUTES
    return timedelta(minutes=max(minutes, 1))


def _digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def issue_token(session: Session, user: User) -> str:
    """Start a session for the user and return its opaque token."""
    token = secrets.token_urlsafe(32)
    now = datetime.now(UTC)
    session.add(
        UserSession(
            id=str(uuid4()),
            user_id=user.id,
            token_hash=_digest(token),
            created_at=now,
            last_active_at=now,
            expires_at=now + SESSION_LIFETIME,
        )
    )
    session.flush()
    return token


def set_new_password(session: Session, user: User, new_password: str) -> None:
    user.password_hash = hash_password(new_password)
    user.must_change_password = False
    session.flush()


def revoke_token(session: Session, token: str) -> None:
    """End the session of this token at once."""
    session.execute(delete(UserSession).where(UserSession.token_hash == _digest(token)))
    session.flush()


def _refused() -> HTTPException:
    return HTTPException(
        errors.NOT_SIGNED_IN.status,
        errors.NOT_SIGNED_IN.message,
        headers={"WWW-Authenticate": "Bearer"},
    )


def signed_in_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    session: Annotated[Session, Depends(get_db)],
) -> User:
    """The signed-in user, even one that must still set a password. Refreshes activity."""
    if credentials is None:
        raise _refused()
    row = session.scalars(
        select(UserSession)
        .where(UserSession.token_hash == _digest(credentials.credentials))
        .execution_options(populate_existing=True)
    ).first()
    if row is None:
        raise _refused()
    expires = row.expires_at if row.expires_at.tzinfo else row.expires_at.replace(tzinfo=UTC)
    now = datetime.now(UTC)
    if expires <= now:
        raise _refused()
    last_active = (
        row.last_active_at if row.last_active_at.tzinfo else row.last_active_at.replace(tzinfo=UTC)
    )
    if last_active + inactivity_period() <= now:
        raise _refused()
    user = session.get(User, row.user_id, populate_existing=True)
    if user is None or not user.is_active:
        raise _refused()
    row.last_active_at = now
    session.flush()
    return user


def current_user(user: Annotated[User, Depends(signed_in_user)]) -> User:
    """The signed-in user for any route that returns patient data.

    An account still holding the placeholder password is refused until it sets a new one.
    """
    if user.must_change_password:
        raise HTTPException(
            errors.PASSWORD_CHANGE_REQUIRED.status, errors.PASSWORD_CHANGE_REQUIRED.message
        )
    return user


def require_roles(*roles: str):  # noqa: ANN201 - returns a FastAPI dependency
    """A dependency that refuses, before any data is read, a user whose role is not listed."""

    def _guard(user: Annotated[User, Depends(current_user)]) -> User:
        if user.role not in roles:
            raise HTTPException(errors.ROLE_NOT_ALLOWED.status, errors.ROLE_NOT_ALLOWED.message)
        return user

    return _guard


# Clinical views: worklist, case summaries, decision/outcome capture, packet export, evaluation.
clinician_user = require_roles(CLINICIAN_ROLE)
# The odyssey replay: open to the demo viewer and to the clinician.
replay_user = require_roles(DEMO_VIEWER_ROLE, CLINICIAN_ROLE)


@router.post("/login")
def login(body: LoginRequest, session: Annotated[Session, Depends(get_db)]) -> LoginResponse:
    user = authenticate(session, body.email, body.password)
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong email or password.")
    return LoginResponse(token=issue_token(session, user))


@router.get("/me")
def me(user: Annotated[User, Depends(signed_in_user)]) -> CurrentUser:
    return CurrentUser(id=user.id, email=user.email, role=user.role)
