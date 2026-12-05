"""Clinician decisions: record one on a flagged case, and export them all."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import decision_service, errors
from app.auth import ADMIN_ROLE, CLINICIAN_ROLE, USER_ROLE, clinician_user, require_roles
from app.case_summary_service import build_case_summary
from app.cohort_dataset import ensure_patient
from app.condition_pack import registry
from app.database import get_db
from app.models import User
from app.schemas import DecisionCreateRequest, DecisionExportResponse, DecisionRead
from app.services import find_patient

router = APIRouter(prefix="/api", tags=["Decisions"])

ENGINEER_ROLE = "engineer"

# The feedback export is for the engineer who tunes the engine, besides the existing roles.
export_user = require_roles(ADMIN_ROLE, CLINICIAN_ROLE, USER_ROLE, ENGINEER_ROLE)


@router.post(
    "/patients/{patient_id}/decisions",
    response_model=DecisionRead,
    status_code=201,
    responses={
        401: {"description": errors.NOT_SIGNED_IN.message},
        403: {"description": errors.ROLE_NOT_ALLOWED.message},
        404: {"description": errors.PATIENT_NOT_FOUND.message},
        422: {"description": errors.DECISION_REASON_REQUIRED.message},
    },
)
def record_decision(
    patient_id: str,
    body: DecisionCreateRequest,
    user: Annotated[User, Depends(clinician_user)],
    session: Annotated[Session, Depends(get_db)],
) -> DecisionRead:
    """Stores a new decision; earlier decisions are never changed."""
    ensure_patient(session, patient_id)
    patient = find_patient(session, patient_id)
    if patient is None:
        raise HTTPException(errors.PATIENT_NOT_FOUND.status, errors.PATIENT_NOT_FOUND.message)
    reason = (body.reason or "").strip()
    if body.decision in decision_service.NEEDS_REASON and not reason:
        raise HTTPException(
            errors.DECISION_REASON_REQUIRED.status, errors.DECISION_REASON_REQUIRED.message
        )
    pack = registry.current_pack(session)
    if pack is None:
        raise HTTPException(
            errors.NO_ACTIVE_CONDITION_PACK.status, errors.NO_ACTIVE_CONDITION_PACK.message
        )
    tier = build_case_summary(session, patient, pack, None).tier
    return decision_service.record_decision(session, patient, user, body, tier, pack.version)


@router.get(
    "/decisions/export",
    response_model=DecisionExportResponse,
    responses={
        401: {"description": errors.NOT_SIGNED_IN.message},
        403: {"description": errors.ROLE_NOT_ALLOWED.message},
    },
)
def export_decisions(
    _user: Annotated[User, Depends(export_user)],
    session: Annotated[Session, Depends(get_db)],
) -> DecisionExportResponse:
    """All recorded decisions as a machine-readable file for engine tuning."""
    return decision_service.export_decisions(session)
