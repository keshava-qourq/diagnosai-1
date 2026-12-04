"""Worklist endpoint: patients ordered by status, with status filter and search."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import errors
from app.access import case_user
from app.cohort_dataset import ensure_worklist_patients
from app.condition_pack import registry
from app.database import get_db
from app.models import User
from app.schemas import WorklistResponse
from app.worklist_service import build_worklist

router = APIRouter(prefix="/api", tags=["Worklist"])


@router.get(
    "/worklist",
    response_model=WorklistResponse,
    responses={
        errors.NOT_SIGNED_IN.status: {"description": errors.NOT_SIGNED_IN.message},
        errors.ROLE_NOT_ALLOWED.status: {"description": errors.ROLE_NOT_ALLOWED.message},
        errors.WORKLIST_STATUS_INVALID.status: {
            "description": errors.WORKLIST_STATUS_INVALID.message
        },
    },
)
def get_worklist(
    _user: Annotated[User, Depends(case_user)],
    session: Annotated[Session, Depends(get_db)],
    status: str | None = None,
    search: str | None = None,
    q: str | None = None,
) -> WorklistResponse:
    """Patients ordered High, Moderate, Insufficient history, Low, filtered and searched."""
    ensure_worklist_patients(session)
    try:
        return build_worklist(session, registry.current_pack(session), status, search or q)
    except ValueError:
        raise HTTPException(
            422, "Status must be High, Moderate, Insufficient history or Low."
        ) from None
