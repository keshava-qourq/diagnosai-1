"""Demo persona picker, open to a visitor with no session.

The picker lists the six synthetic hero personas and, with `persona` set, issues an invite link
for it. It replaces the sign-in-only route of app.routers.demo: a patient reaches the portal
through this link without ever having an account.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import errors
from app.cohort_dataset import ensure_patient
from app.database import get_db
from app.demo_access import demo_issuer
from app.models import User
from app.routers.demo import DEMO_LINK_HOURS, HERO_IDS, _hero_name
from app.schemas import DemoPersona, DemoPersonasResponse, LinkIssueResponse
from app.services import SYNTHETIC_LABEL, find_patient, issue_access_link

router = APIRouter(prefix="/api/demo", tags=["Demo"])


@router.get(
    "/personas",
    response_model=DemoPersonasResponse,
    responses={
        errors.DEMO_PERSONA_UNKNOWN.status: {"description": errors.DEMO_PERSONA_UNKNOWN.message},
    },
)
def list_personas(
    user: Annotated[User, Depends(demo_issuer)],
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
