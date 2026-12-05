"""Timeline endpoint: records, claims and intake answers merged in one chronological list."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import errors
from app.access import case_user
from app.database import get_db
from app.demo_dataset import ensure_demo_patient
from app.models import IntakeAnswer, User
from app.services import find_patient
from app.timeline_service import build_timeline

router = APIRouter(prefix="/api", tags=["Timeline"])


@router.get(
    "/patients/{patient_id}/timeline",
    responses={
        errors.NOT_SIGNED_IN.status: {"description": errors.NOT_SIGNED_IN.message},
        errors.ROLE_NOT_ALLOWED.status: {"description": errors.ROLE_NOT_ALLOWED.message},
        errors.PATIENT_NOT_FOUND.status: {"description": errors.PATIENT_NOT_FOUND.message},
    },
)
def get_timeline(
    patient_id: str,
    _user: Annotated[User, Depends(case_user)],
    session: Annotated[Session, Depends(get_db)],
    categories: Annotated[list[str] | None, Query()] = None,
) -> dict[str, object]:
    """Merged timeline with source tags, category filter, hidden count and gaps."""
    patient = find_patient(session, patient_id)
    # The demonstration history is put in place for a patient not yet loaded (or loaded
    # without intake answers); a patient whose own intake answers are on file keeps its own.
    has_answers = patient is not None and (
        session.scalars(
            select(IntakeAnswer.id).where(IntakeAnswer.patient_id == patient.id)
        ).first()
        is not None
    )
    if not has_answers:
        ensure_demo_patient(session, patient_id)
        patient = find_patient(session, patient_id)
    if patient is None:
        raise HTTPException(errors.PATIENT_NOT_FOUND.status, errors.PATIENT_NOT_FOUND.message)
    body = build_timeline(session, patient, categories).model_dump(by_alias=True)
    session.commit()  # the findings extracted while merging stay, so their links resolve
    for item in body["items"]:
        first = item["sourceLinks"][0] if item["sourceLinks"] else None
        # The first contributing source, so an item can be opened without reading its links.
        item["sourceType"] = first["sourceType"] if first else None
        item["sourceRefId"] = first["sourceRefId"] if first else None
        # Care reported only in the intake carries the note; every other item is backed.
        item["notInRecordsOrClaims"] = item.get("annotation") is not None
    for gap in body["gaps"]:
        if gap["kind"] == "unreachable_history":
            gap["label"] = "History not reachable"
    return body
