"""Access link endpoints: issue an invite or share link for a patient, and revoke it."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import errors
from app.auth import current_user
from app.cohort_dataset import ensure_patient
from app.database import get_db
from app.models import AccessLink, User
from app.schemas import LinkIssueRequest, LinkIssueResponse, LinkRevokeResponse
from app.services import (
    LINK_KINDS,
    MAX_LINK_HOURS,
    find_patient,
    issue_access_link,
    revoke_access_link,
)

router = APIRouter(prefix="/api", tags=["Links"])


@router.post(
    "/patients/{patient_id}/links",
    response_model=LinkIssueResponse,
    status_code=201,
    responses={
        errors.NOT_SIGNED_IN.status: {"description": errors.NOT_SIGNED_IN.message},
        errors.PATIENT_NOT_FOUND.status: {"description": errors.PATIENT_NOT_FOUND.message},
    },
)
def issue_link(
    patient_id: str,
    body: LinkIssueRequest,
    user: Annotated[User, Depends(current_user)],
    session: Annotated[Session, Depends(get_db)],
) -> LinkIssueResponse:
    """Issue a high-entropy invite or share link for one patient; the token is shown once."""
    if body.kind not in LINK_KINDS or not 1 <= body.expires_in_hours <= MAX_LINK_HOURS:
        raise HTTPException(422, "Kind must be invite or share, with an expiry of 1 hour or more.")
    ensure_patient(session, patient_id)
    patient = find_patient(session, patient_id)
    if patient is None:
        raise HTTPException(errors.PATIENT_NOT_FOUND.status, errors.PATIENT_NOT_FOUND.message)
    link, token = issue_access_link(
        session,
        patient=patient,
        kind=body.kind,
        expires_in_hours=body.expires_in_hours,
        user_id=user.id,
    )
    session.commit()
    return LinkIssueResponse(
        link_id=link.id,
        patient_id=patient.id,
        kind=link.kind,
        token=token,
        expires_at=link.expires_at.isoformat(),
    )


@router.delete(
    "/links/{link_id}",
    response_model=LinkRevokeResponse,
    responses={
        errors.NOT_SIGNED_IN.status: {"description": errors.NOT_SIGNED_IN.message},
        errors.LINK_NOT_FOUND.status: {"description": errors.LINK_NOT_FOUND.message},
    },
)
def revoke_link(
    link_id: str,
    user: Annotated[User, Depends(current_user)],
    session: Annotated[Session, Depends(get_db)],
) -> LinkRevokeResponse:
    """Revoke a link so opening it returns no patient data and says it is no longer valid."""
    link = session.get(AccessLink, link_id)
    if link is None:
        raise HTTPException(errors.LINK_NOT_FOUND.status, errors.LINK_NOT_FOUND.message)
    revoke_access_link(session, link)
    session.commit()
    return LinkRevokeResponse(link_id=link.id, revoked=True)
