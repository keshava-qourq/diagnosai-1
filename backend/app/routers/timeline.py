"""Timeline endpoint: records, claims and intake answers merged in one chronological list."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app import errors
from app.auth import clinician_user
from app.database import get_db
from app.models import User
from app.schemas import TimelineResponse
from app.services import find_patient
from app.timeline_service import build_timeline

router = APIRouter(prefix="/api", tags=["Timeline"])


@router.get(
    "/patients/{patient_id}/timeline",
    response_model=TimelineResponse,
    responses={
        errors.NOT_SIGNED_IN.status: {"description": errors.NOT_SIGNED_IN.message},
        errors.ROLE_NOT_ALLOWED.status: {"description": errors.ROLE_NOT_ALLOWED.message},
        errors.PATIENT_NOT_FOUND.status: {"description": errors.PATIENT_NOT_FOUND.message},
    },
)
def get_timeline(
    patient_id: str,
    _user: Annotated[User, Depends(clinician_user)],
    session: Annotated[Session, Depends(get_db)],
    categories: Annotated[list[str] | None, Query()] = None,
) -> TimelineResponse:
    """Merged timeline with source tags, category filter, hidden count and gaps."""
    patient = find_patient(session, patient_id)
    if patient is None:
        raise HTTPException(errors.PATIENT_NOT_FOUND.status, errors.PATIENT_NOT_FOUND.message)
    return build_timeline(session, patient, categories)
