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

from app.models import AccessLink, Patient

LINK_KINDS = ("invite", "share")
MAX_LINK_HOURS = 24 * 90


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


def open_access_link(session: Session, token: str) -> Patient:
    """The one patient the link was issued for, or LinkNoLongerValid."""
    link = session.scalar(select(AccessLink).where(AccessLink.token_hash == hash_link_token(token)))
    if link is None or link.revoked_at is not None or link.expires_at <= datetime.now(UTC):
        raise LinkNoLongerValid
    patient = session.get(Patient, link.patient_id)
    if patient is None:
        raise LinkNoLongerValid
    return patient


SERVICES = {
    "redis-queue": "REDIS_URL",
}


def configured_services() -> dict[str, bool]:
    """Each service mapped to whether its connection variable is set."""
    return {name: bool(os.getenv(var)) for name, var in SERVICES.items()}
