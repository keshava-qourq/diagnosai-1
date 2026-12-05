"""Link-reached portal: the health story, intake questions, visit preparation and sharing.

Every route opens the link first; an unknown, altered, revoked or expired token gets the
same refusal and no patient data.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import errors, intake_service, visit_prep_fluency
from app.condition_pack import registry
from app.criteria_service import store_criteria
from app.database import get_db
from app.evidence_service import attach_source_refs, store_evidence
from app.models import AccessLink, IntakeAnswer, Patient
from app.portal_story_models import PortalStory
from app.schemas import (
    IntakeAnswerRequest,
    IntakeAnswerResponse,
    IntakeNextResponse,
    ShareResponse,
    VisitPrepSummary,
)
from app.services import (
    SHARE_LINK_HOURS,
    SYNTHETIC_LABEL,
    LinkNoLongerValid,
    find_valid_link,
    issue_access_link,
    score_patient,
)
from app.timeline_service import build_portal_story
from app.visit_prep_service import build_visit_prep
from app.workup_update_service import patient_update

router = APIRouter(prefix="/api/portal", tags=["Portal"])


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
    response_model=PortalStory,
    responses={
        errors.LINK_NO_LONGER_VALID.status: {"description": errors.LINK_NO_LONGER_VALID.message},
    },
)
def health_story(token: str, session: Annotated[Session, Depends(get_db)]) -> PortalStory:
    _, patient = _open(session, token)
    story = build_portal_story(session, patient)
    story.workup_update = patient_update(session, patient)
    session.commit()  # imaging findings extracted while merging stay
    return story


@router.get(
    "/{token}/intake/next",
    response_model=IntakeNextResponse,
    responses={
        errors.LINK_NO_LONGER_VALID.status: {"description": errors.LINK_NO_LONGER_VALID.message},
    },
)
def next_question(token: str, session: Annotated[Session, Depends(get_db)]) -> IntakeNextResponse:
    """The next unanswered question with its progress position."""
    _, patient = _open(session, token)
    answered = intake_service.answered_ids(session, patient)
    question = intake_service.next_unanswered(answered)
    return IntakeNextResponse(
        label=SYNTHETIC_LABEL,
        question=question,
        progress=intake_service.build_progress(answered),
        done=question is None,
    )


@router.post(
    "/{token}/intake/answers",
    response_model=IntakeAnswerResponse,
    responses={
        errors.LINK_NO_LONGER_VALID.status: {"description": errors.LINK_NO_LONGER_VALID.message},
        errors.INTAKE_ANSWER_REQUIRED.status: {
            "description": f"{errors.INTAKE_ANSWER_REQUIRED.message} "
            f"/ {errors.INTAKE_QUESTION_UNKNOWN.message}"
        },
    },
)
def save_answer(
    token: str, body: IntakeAnswerRequest, session: Annotated[Session, Depends(get_db)]
) -> IntakeAnswerResponse:
    """Saves one answer and re-scores the patient."""
    _, patient = _open(session, token)
    question = intake_service.find_question(body.question_id)
    if question is None:
        raise HTTPException(
            errors.INTAKE_QUESTION_UNKNOWN.status, errors.INTAKE_QUESTION_UNKNOWN.message
        )
    text = intake_service.answer_text(question, body.answer, body.unknown, body.body_map_areas)
    if text is None:
        raise HTTPException(
            errors.INTAKE_ANSWER_REQUIRED.status, errors.INTAKE_ANSWER_REQUIRED.message
        )
    intake_service.save_answer(session, patient, question.question_id, text)
    pack = registry.current_pack(session)
    if pack is not None:
        result = score_patient(session, patient, pack, None)
        attach_source_refs(session, patient, result)
        signals = result["detectedSignals"]
        store_evidence(session, patient, signals if isinstance(signals, list) else [], None)
        criteria = result["criteriaResults"]
        store_criteria(session, patient, pack, None, criteria if isinstance(criteria, dict) else {})
    session.commit()
    answered = intake_service.answered_ids(session, patient)
    return IntakeAnswerResponse(
        label=SYNTHETIC_LABEL,
        saved=True,
        unknown=body.unknown,
        progress=intake_service.build_progress(answered),
        done=intake_service.next_unanswered(answered) is None,
    )


@router.get(
    "/{token}/visit-prep",
    response_model=VisitPrepSummary,
    responses={
        errors.LINK_NO_LONGER_VALID.status: {"description": errors.LINK_NO_LONGER_VALID.message},
    },
)
def visit_prep(token: str, session: Annotated[Session, Depends(get_db)]) -> VisitPrepSummary:
    """Plain-language history, patterns worth raising with dates, and questions to ask."""
    _, patient = _open(session, token)
    summary = build_visit_prep(session, patient, SYNTHETIC_LABEL)
    return visit_prep_fluency.polish(summary)


@router.post(
    "/{token}/share",
    response_model=ShareResponse,
    responses={
        errors.LINK_NO_LONGER_VALID.status: {"description": errors.LINK_NO_LONGER_VALID.message},
    },
)
def share(token: str, session: Annotated[Session, Depends(get_db)]) -> ShareResponse:
    link, patient = _open(session, token)
    shared, new_token = issue_access_link(
        session,
        patient=patient,
        kind="share",
        expires_in_hours=SHARE_LINK_HOURS,
        user_id=link.created_by,
    )
    session.commit()
    share_link = f"/share/{new_token}"
    return ShareResponse(
        label=SYNTHETIC_LABEL,
        link_id=shared.id,
        token=new_token,
        share_link=share_link,
        qr_payload=share_link,
        expires_at=shared.expires_at.isoformat(),
    )
