"""The case summary with a `result` block: the tier and pack version a decision is recorded on."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app import errors
from app.access import case_user
from app.case_summary_models import CaseSummaryCard
from app.database import get_db
from app.models import User
from app.routers.case_summary import get_case_summary

router = APIRouter(prefix="/api", tags=["Case summary"])


class CaseSummaryWithResult(CaseSummaryCard):
    """The summary card plus `result`: the tier shown, the pack version and the as-of date."""

    result: dict[str, object] | None = None


@router.get(
    "/patients/{patient_id}/case-summary",
    response_model=CaseSummaryWithResult,
    responses={
        401: {"description": errors.NOT_SIGNED_IN.message},
        403: {"description": errors.ROLE_NOT_ALLOWED.message},
        404: {"description": errors.PATIENT_NOT_FOUND.message},
        422: {"description": errors.AS_OF_DATE_INVALID.message},
    },
)
def get_case_summary_with_result(
    patient_id: str,
    user: Annotated[User, Depends(case_user)],
    session: Annotated[Session, Depends(get_db)],
    as_of: Annotated[str | None, Query(alias="asOf")] = None,
) -> CaseSummaryWithResult:
    """The same card as the plain summary, with the tier and pack version in `result`."""
    card = get_case_summary(patient_id, user, session, as_of)
    fields = {name: getattr(card, name) for name in CaseSummaryCard.model_fields}
    return CaseSummaryWithResult(
        **fields,
        result={
            "tier": card.tier,
            "packName": card.pack_name,
            "packVersion": card.pack_version,
            "asOfDate": card.as_of_date,
            "score": card.score,
        },
    )
