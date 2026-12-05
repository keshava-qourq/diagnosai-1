"""Who may use the demo persona picker: a visitor with no session, or any signed-in user.

The picker only lists the six synthetic personas and issues an invite link for one of them.
A visitor with no session has the link issued under a demo account nobody can sign in to (its
password is random and never kept). A token that is sent must still be a good one.
"""

import secrets
from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app import errors
from app.auth import DEMO_VIEWER_ROLE, current_user, ensure_user, find_user, signed_in_user
from app.database import get_db
from app.models import User

DEMO_ISSUER_EMAIL = "demo-links@example.invalid"
_optional_bearer = HTTPBearer(auto_error=False)


def demo_issuer(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_optional_bearer)],
    session: Annotated[Session, Depends(get_db)],
) -> User:
    """The signed-in user, or the demo link issuer when the visitor has no session."""
    if credentials is not None:
        return current_user(signed_in_user(credentials, session))
    issuer = find_user(session, DEMO_ISSUER_EMAIL)
    if issuer is None:
        pw = secrets.token_urlsafe(32)
        ensure_user(session, email=DEMO_ISSUER_EMAIL, password=pw, role=DEMO_VIEWER_ROLE)
        issuer = find_user(session, DEMO_ISSUER_EMAIL)
    if issuer is None:
        raise HTTPException(errors.NOT_SIGNED_IN.status, errors.NOT_SIGNED_IN.message)
    return issuer
