"""Post-workup outcomes: record one and lower or adjust the tier by the pack's outcome rule."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import errors, outcome_service
from app.auth import clinician_user
from app.case_summary_service import build_case_summary
from app.cohort_dataset import ensure_patient
from app.condition_pack import registry
from app.database import get_db
from app.models import User
from app.outcome_models import OutcomeCreate
from app.schemas import OutcomeRead
from app.seeded_scoring import ensure_seeded_scoring
from app.services import find_patient

router = APIRouter(prefix="/api", tags=["Outcomes"])


@router.post(
    "/patients/{patient_id}/outcomes",
    response_model=OutcomeRead,
    status_code=201,
    responses={
        401: {"description": errors.NOT_SIGNED_IN.message},
        403: {"description": errors.ROLE_NOT_ALLOWED.message},
        404: {"description": errors.PATIENT_NOT_FOUND.message},
        422: {"description": errors.OUTCOME_RESULT_MISSING.message},
    },
)
def record_outcome(
    patient_id: str,
    body: OutcomeCreate,
    user: Annotated[User, Depends(clinician_user)],
    session: Annotated[Session, Depends(get_db)],
) -> OutcomeRead:
    """Stores the outcome, applies the pack's outcome rule and keeps the previous tier."""
    ensure_patient(session, patient_id)
    ensure_seeded_scoring(session, patient_id)
    patient = find_patient(session, patient_id)
    if patient is None:
        raise HTTPException(errors.PATIENT_NOT_FOUND.status, errors.PATIENT_NOT_FOUND.message)
    missing = outcome_service.missing_results(body)
    if missing:
        raise HTTPException(
            errors.OUTCOME_RESULT_MISSING.status,
            f"{errors.OUTCOME_RESULT_MISSING.message} Missing: {', '.join(missing)}.",
        )
    pack = registry.current_pack(session)
    if pack is None:
        raise HTTPException(
            errors.NO_ACTIVE_CONDITION_PACK.status, errors.NO_ACTIVE_CONDITION_PACK.message
        )
    tier = build_case_summary(session, patient, pack, None).tier
    return outcome_service.record_outcome(session, patient, user, body, pack, tier)
