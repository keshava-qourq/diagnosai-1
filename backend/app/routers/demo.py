"""Demo endpoints: the persona picker and the invite link of the selected persona."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import errors
from app.auth import current_user
from app.cohort_dataset import SEEDS, ensure_patient
from app.database import get_db
from app.demo_dataset import DEMO
from app.models import User
from app.schemas import DemoPersona, DemoPersonasResponse, LinkIssueResponse
from app.services import SYNTHETIC_LABEL, find_patient, issue_access_link

router = APIRouter(prefix="/api/demo", tags=["Demo"])

HERO_IDS = tuple(f"synth-hero-0{n}" for n in range(1, 7))
DEMO_LINK_HOURS = 24 * 30


def _hero_name(reference: str) -> str:
    source = DEMO.get(reference) or SEEDS.get(reference)
    return source.name if source else reference


@router.get(
    "/personas",
    response_model=DemoPersonasResponse,
    responses={
        errors.NOT_SIGNED_IN.status: {"description": errors.NOT_SIGNED_IN.message},
        errors.DEMO_PERSONA_UNKNOWN.status: {"description": errors.DEMO_PERSONA_UNKNOWN.message},
    },
)
def list_personas(
    user: Annotated[User, Depends(current_user)],
    session: Annotated[Session, Depends(get_db)],
    persona: str | None = None,
) -> DemoPersonasResponse:
    """List the six hero personas; with `persona` set, also issue an invite link for it."""
    if persona is not None and persona not in HERO_IDS:
        raise HTTPException(errors.DEMO_PERSONA_UNKNOWN.status, errors.DEMO_PERSONA_UNKNOWN.message)
    personas = [DemoPersona(patient_id=h, name=_hero_name(h)) for h in HERO_IDS]
    issued = None
    if persona is not None:
        ensure_patient(session, persona)
        patient = find_patient(session, persona)
        if patient is None:
            raise HTTPException(
                errors.DEMO_PERSONA_UNKNOWN.status, errors.DEMO_PERSONA_UNKNOWN.message
            )
        link, token = issue_access_link(
            session,
            patient=patient,
            kind="invite",
            expires_in_hours=DEMO_LINK_HOURS,
            user_id=user.id,
        )
        session.commit()
        issued = LinkIssueResponse(
            link_id=link.id,
            patient_id=patient.id,
            kind=link.kind,
            token=token,
            expires_at=link.expires_at.isoformat(),
        )
    return DemoPersonasResponse(
        label=SYNTHETIC_LABEL,
        personas=personas,
        selected_patient_id=persona,
        invite_link=issued,
    )
