"""Link-reached portal: the health story, intake questions, visit preparation and sharing.

Every route opens the link first; an unknown, altered, revoked or expired token gets the
same refusal and no patient data.
"""

from datetime import UTC, datetime
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import errors
from app.api_model import ApiModel
from app.database import get_db
from app.models import AccessLink, IntakeAnswer, Patient
from app.schemas import PortalHealthStory
from app.services import (
    INTAKE_QUESTIONS,
    SHARE_LINK_HOURS,
    SYNTHETIC_LABEL,
    LinkNoLongerValid,
    find_valid_link,
    issue_access_link,
    patient_items,
    pending_questions,
)
from app.timeline_service import build_portal_story

router = APIRouter(prefix="/api/portal", tags=["Portal"])


class IntakeAnswerRequest(ApiModel):
    question_id: str
    answer: str


def _open(session: Session, token: str) -> tuple[AccessLink, Patient]:
    try:
        link = find_valid_link(session, token)
    except LinkNoLongerValid:
        raise HTTPException(
            errors.LINK_NO_LONGER_VALID.status, errors.LINK_NO_LONGER_VALID.message
        ) from None
    patient = session.get(Patient, link.patient_id)
    if patient is None:
        raise HTTPException(errors.LINK_NO_LONGER_VALID.status, errors.LINK_NO_LONGER_VALID.message)
    return link, patient


def _answers(session: Session, patient: Patient) -> dict[str, str]:
    rows = session.scalars(
        select(IntakeAnswer)
        .where(IntakeAnswer.patient_id == patient.id)
        .order_by(IntakeAnswer.answered_at)
    ).all()
    return {r.question_id: r.answer for r in rows}


@router.get(
    "/{token}/health-story",
    response_model=PortalHealthStory,
    responses={
        errors.LINK_NO_LONGER_VALID.status: {"description": errors.LINK_NO_LONGER_VALID.message},
    },
)
def health_story(token: str, session: Annotated[Session, Depends(get_db)]) -> PortalHealthStory:
    _, patient = _open(session, token)
    story = build_portal_story(session, patient)
    session.commit()  # imaging findings extracted while merging stay
    return story


@router.get("/{token}/intake/next")
def next_question(token: str, session: Annotated[Session, Depends(get_db)]) -> dict[str, object]:
    _, patient = _open(session, token)
    answered = _answers(session, patient)
    pending = pending_questions(session, patient, set(answered))
    return {
        "label": SYNTHETIC_LABEL,
        "question": pending[0] if pending else None,
        "done": not pending,
    }


@router.post("/{token}/intake/answers")
def save_answer(
    token: str, body: IntakeAnswerRequest, session: Annotated[Session, Depends(get_db)]
) -> dict[str, object]:
    _, patient = _open(session, token)
    if body.question_id not in {q["questionId"] for q in INTAKE_QUESTIONS}:
        raise HTTPException(422, "Unknown question.")
    answer = body.answer.strip()
    if not answer or len(answer) > 500:
        raise HTTPException(422, "An answer of 1 to 500 characters is required.")
    session.add(
        IntakeAnswer(
            id=str(uuid4()),
            patient_id=patient.id,
            question_id=body.question_id,
            answer=answer,
            answered_at=datetime.now(UTC),
        )
    )
    session.commit()
    return {"label": SYNTHETIC_LABEL, "saved": True}


@router.get("/{token}/visit-prep")
def visit_prep(token: str, session: Annotated[Session, Depends(get_db)]) -> dict[str, object]:
    _, patient = _open(session, token)
    return {
        "label": SYNTHETIC_LABEL,
        "answers": _answers(session, patient),
        "items": patient_items(session, patient),
    }


@router.post("/{token}/share")
def share(token: str, session: Annotated[Session, Depends(get_db)]) -> dict[str, str]:
    link, patient = _open(session, token)
    shared, new_token = issue_access_link(
        session,
        patient=patient,
        kind="share",
        expires_in_hours=SHARE_LINK_HOURS,
        user_id=link.created_by,
    )
    session.commit()
    return {
        "label": SYNTHETIC_LABEL,
        "token": new_token,
        "expiresAt": shared.expires_at.isoformat(),
    }
