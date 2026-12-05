"""Source detail endpoint: resolves a source reference to its underlying source."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import errors
from app.access import case_user
from app.database import get_db
from app.models import User
from app.schemas import SourceDetail
from app.source_service import SOURCE_TYPES, resolve_source

router = APIRouter(prefix="/api", tags=["Sources"])

# Other names a caller gives a source type, mapped to the type that resolves them.
_TYPE_ALIASES = {"report": "record"}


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
    _user: Annotated[User, Depends(case_user)],
    session: Annotated[Session, Depends(get_db)],
) -> SourceDetail:
    """Resolve a source reference to its FHIR resource, claim line or intake answer."""
    # A report is a FHIR record (a diagnostic report), so it opens as a record.
    source_type = _TYPE_ALIASES.get(source_type, source_type)
    if source_type not in SOURCE_TYPES:
        raise HTTPException(
            errors.SOURCE_TYPE_NOT_SUPPORTED.status, errors.SOURCE_TYPE_NOT_SUPPORTED.message
        )
    detail = resolve_source(session, source_type, source_ref_id)
    if detail is None:
        raise HTTPException(errors.SOURCE_NOT_FOUND.status, errors.SOURCE_NOT_FOUND.message)
    return detail
