"""The backing services this application is configured to reach.

Each entry maps a service to the environment variable that addresses it. The value
comes from docker-compose.yml through .env.example, so the health check reports
what the running deployment can actually reach.
"""

import hashlib
import os
import secrets
from datetime import UTC, datetime, timedelta
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AccessLink, FhirResource, Patient

LINK_KINDS = ("invite", "share")
MAX_LINK_HOURS = 24 * 90
SHARE_LINK_HOURS = 24 * 7


class LinkNoLongerValid(Exception):
    """The link is unknown, altered, revoked or expired."""


def hash_link_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def issue_access_link(
    session: Session, *, patient: Patient, kind: str, expires_in_hours: int, user_id: str
) -> tuple[AccessLink, str]:
    """Make a link with a random token; only the token's digest is stored."""
    token = secrets.token_urlsafe(32)
    now = datetime.now(UTC)
    link = AccessLink(
        id=str(uuid4()),
        patient_id=patient.id,
        kind=kind,
        token_hash=hash_link_token(token),
        created_by=user_id,
        created_at=now,
        expires_at=now + timedelta(hours=expires_in_hours),
    )
    session.add(link)
    session.flush()
    return link, token


def revoke_access_link(session: Session, link: AccessLink) -> None:
    if link.revoked_at is None:
        link.revoked_at = datetime.now(UTC)
        session.flush()


def find_valid_link(session: Session, token: str) -> AccessLink:
    """The link for this exact token if it is not revoked or expired, else LinkNoLongerValid."""
    # populate_existing: the expiry or revocation may have been changed behind the session.
    link = session.scalar(
        select(AccessLink)
        .where(AccessLink.token_hash == hash_link_token(token))
        .execution_options(populate_existing=True)
    )
    if link is None or link.revoked_at is not None or link.expires_at <= datetime.now(UTC):
        raise LinkNoLongerValid
    return link


def open_access_link(session: Session, token: str) -> Patient:
    """The one patient the link was issued for, or LinkNoLongerValid."""
    link = find_valid_link(session, token)
    patient = session.get(Patient, link.patient_id)
    if patient is None:
        raise LinkNoLongerValid
    return patient


def find_patient(session: Session, reference: str) -> Patient | None:
    """A patient by its row id or by the dataset patient identifier (for example P-1001)."""
    patient = session.get(Patient, reference)
    if patient is None:
        patient = session.scalars(
            select(Patient).where(Patient.dataset_patient_id == reference)
        ).first()
    return patient


SYNTHETIC_LABEL = "Synthetic demonstration data: no real patient information is shown."

INTAKE_QUESTIONS = (
    {
        "questionId": "morning-stiffness",
        "text": "Is your back stiff for more than 30 minutes in the morning?",
    },
    {
        "questionId": "night-pain",
        "text": "Does back pain wake you in the second half of the night?",
    },
    {
        "questionId": "family-history",
        "text": "Does anyone in your family have spondyloarthritis or psoriasis?",
    },
)


def describe_resource(raw: dict) -> str:
    """A short human-readable line for a stored FHIR resource."""
    for field_name in ("code", "medicationCodeableConcept"):
        concept = raw.get(field_name)
        if isinstance(concept, dict) and concept.get("text"):
            return str(concept["text"])
    if raw.get("description"):
        return str(raw["description"])
    return str(raw.get("resourceType", "Resource"))


def patient_items(session: Session, patient: Patient) -> list[dict[str, str | None]]:
    """The patient's stored clinical items (not the Patient resource), oldest first."""
    rows = session.scalars(
        select(FhirResource).where(
            FhirResource.patient_id == patient.id, FhirResource.resource_type != "Patient"
        )
    ).all()
    ordered = sorted(rows, key=lambda r: (r.effective_date is None, r.effective_date, r.id))
    return [
        {
            "resourceType": r.resource_type,
            "date": r.effective_date.isoformat() if r.effective_date else None,
            "summary": describe_resource(r.resource),
        }
        for r in ordered
    ]


SERVICES = {
    "redis-queue": "REDIS_URL",
}


def configured_services() -> dict[str, bool]:
    """Each service mapped to whether its connection variable is set."""
    return {name: bool(os.getenv(var)) for name, var in SERVICES.items()}
