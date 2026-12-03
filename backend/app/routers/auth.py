"""Account endpoints: sign in, set a new password, read the current account."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app import errors
from app.auth import (
    MIN_PASSWORD_LENGTH,
    _bearer,
    authenticate,
    issue_token,
    revoke_token,
    set_new_password,
    signed_in_user,
    verify_password,
)
from app.database import get_db
from app.models import User
from app.schemas import (
    AccountRead,
    SetPasswordRequest,
    SetPasswordResponse,
    SignInRequest,
    SignInResponse,
    SignOutResponse,
)

router = APIRouter(prefix="/api/auth", tags=["Auth"])


@router.post(
    "/login",
    response_model=SignInResponse,
    responses={errors.ACCESS_REFUSED.status: {"description": errors.ACCESS_REFUSED.message}},
)
def sign_in(body: SignInRequest, session: Annotated[Session, Depends(get_db)]) -> SignInResponse:
    """Sign in to a seeded account; an unknown email and a wrong password are refused alike."""
    user = authenticate(session, body.email, body.password)
    if user is None:
        raise HTTPException(errors.ACCESS_REFUSED.status, errors.ACCESS_REFUSED.message)
    token = issue_token(session, user)
    session.commit()
    return SignInResponse(
        token=token, role=user.role, password_change_required=user.must_change_password
    )


@router.post(
    "/password",
    response_model=SetPasswordResponse,
    responses={
        errors.NOT_SIGNED_IN.status: {"description": errors.NOT_SIGNED_IN.message},
        errors.CURRENT_PASSWORD_INCORRECT.status: {
            "description": errors.CURRENT_PASSWORD_INCORRECT.message
        },
        errors.NEW_PASSWORD_NOT_ACCEPTED.status: {
            "description": errors.NEW_PASSWORD_NOT_ACCEPTED.message
        },
    },
)
def set_password(
    body: SetPasswordRequest,
    user: Annotated[User, Depends(signed_in_user)],
    session: Annotated[Session, Depends(get_db)],
) -> SetPasswordResponse:
    """Set a new password; required while the account holds the placeholder."""
    if not verify_password(body.current_password, user.password_hash):
        raise HTTPException(
            errors.CURRENT_PASSWORD_INCORRECT.status, errors.CURRENT_PASSWORD_INCORRECT.message
        )
    if len(body.new_password) < MIN_PASSWORD_LENGTH or body.new_password == body.current_password:
        raise HTTPException(
            errors.NEW_PASSWORD_NOT_ACCEPTED.status, errors.NEW_PASSWORD_NOT_ACCEPTED.message
        )
    set_new_password(session, user, body.new_password)
    session.commit()
    return SetPasswordResponse(password_change_required=False)


@router.post(
    "/logout",
    response_model=SignOutResponse,
    responses={errors.NOT_SIGNED_IN.status: {"description": errors.NOT_SIGNED_IN.message}},
)
def sign_out(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    _user: Annotated[User, Depends(signed_in_user)],
    session: Annotated[Session, Depends(get_db)],
) -> SignOutResponse:
    """Revoke the current session immediately so any later request with its token is refused."""
    if credentials is not None:
        revoke_token(session, credentials.credentials)
        session.commit()
    return SignOutResponse(signed_out=True)


@router.get(
    "/me",
    response_model=AccountRead,
    responses={errors.NOT_SIGNED_IN.status: {"description": errors.NOT_SIGNED_IN.message}},
)
def current_account(
    user: Annotated[User, Depends(signed_in_user)], session: Annotated[Session, Depends(get_db)]
) -> AccountRead:
    """The current account and role, refreshing session activity."""
    session.commit()
    return AccountRead(
        id=user.id,
        email=user.email,
        role=user.role,
        password_change_required=user.must_change_password,
    )
