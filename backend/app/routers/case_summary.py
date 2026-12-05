"""The one-page case summary: tier, top evidence, evidence against, criteria and workup."""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app import errors
from app.access import case_user
from app.case_summary_models import CaseSummaryCard
from app.case_summary_service import build_case_summary
from app.cohort_dataset import ensure_patient
from app.condition_pack import registry
from app.database import get_db
from app.decision_service import patient_decisions
from app.models import User
from app.seeded_scoring import ensure_seeded_scoring
from app.services import find_patient

router = APIRouter(prefix="/api", tags=["Case summary"])


@router.get(
    "/patients/{patient_id}/case-summary",
    response_model=CaseSummaryCard,
    responses={
        401: {"description": errors.NOT_SIGNED_IN.message},
        403: {"description": errors.ROLE_NOT_ALLOWED.message},
        404: {"description": errors.PATIENT_NOT_FOUND.message},
        422: {"description": errors.AS_OF_DATE_INVALID.message},
    },
)
def get_case_summary(
    patient_id: str,
    _user: Annotated[User, Depends(case_user)],
    session: Annotated[Session, Depends(get_db)],
    as_of: Annotated[str | None, Query(alias="asOf")] = None,
) -> CaseSummaryCard:
    """A consideration with its reasons; it offers no order, prescription, booking or billing."""
    ensure_patient(session, patient_id)
    ensure_seeded_scoring(session, patient_id)
    patient = find_patient(session, patient_id)
    if patient is None:
        raise HTTPException(errors.PATIENT_NOT_FOUND.status, errors.PATIENT_NOT_FOUND.message)
    when: date | None = None
    if as_of:
        try:
            when = date.fromisoformat(as_of[:10])
        except ValueError:
            raise HTTPException(
                errors.AS_OF_DATE_INVALID.status, errors.AS_OF_DATE_INVALID.message
            ) from None
    pack = registry.current_pack(session)
    if pack is None:
        raise HTTPException(
            errors.NO_ACTIVE_CONDITION_PACK.status, errors.NO_ACTIVE_CONDITION_PACK.message
        )
    card = build_case_summary(session, patient, pack, when)
    card.prior_decisions = patient_decisions(session, patient)
    return card
