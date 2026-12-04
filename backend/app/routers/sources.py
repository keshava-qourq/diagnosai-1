"""Source detail endpoint: resolves a source reference to its underlying source."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import errors
from app.auth import clinician_user
from app.database import get_db
from app.models import User
from app.schemas import SourceDetail
from app.source_service import SOURCE_TYPES, resolve_source

router = APIRouter(prefix="/api", tags=["Sources"])


@router.get(
    "/sources/{source_type}/{source_ref_id}",
    response_model=SourceDetail,
    responses={
        errors.NOT_SIGNED_IN.status: {"description": errors.NOT_SIGNED_IN.message},
        errors.ROLE_NOT_ALLOWED.status: {"description": errors.ROLE_NOT_ALLOWED.message},
        errors.SOURCE_NOT_FOUND.status: {"description": errors.SOURCE_NOT_FOUND.message},
        errors.SOURCE_TYPE_NOT_SUPPORTED.status: {
            "description": errors.SOURCE_TYPE_NOT_SUPPORTED.message
        },
    },
)
def get_source(
    source_type: str,
    source_ref_id: str,
    _user: Annotated[User, Depends(clinician_user)],
    session: Annotated[Session, Depends(get_db)],
) -> SourceDetail:
    """Resolve a source reference to its FHIR resource, claim line or intake answer."""
    if source_type not in SOURCE_TYPES:
        raise HTTPException(
            errors.SOURCE_TYPE_NOT_SUPPORTED.status, errors.SOURCE_TYPE_NOT_SUPPORTED.message
        )
    detail = resolve_source(session, source_type, source_ref_id)
    if detail is None:
        raise HTTPException(errors.SOURCE_NOT_FOUND.status, errors.SOURCE_NOT_FOUND.message)
    return detail
