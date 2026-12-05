"""Record clinician decisions, read their history and export them. Rows are only added."""

from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ClinicianDecision, Patient, User
from app.schemas import (
    DecisionCreateRequest,
    DecisionExportEntry,
    DecisionExportResponse,
    DecisionRead,
)

NEEDS_REASON = ("disagree", "need_more_info")


class ReasonRequired(Exception):
    """A disagree or need-more-info decision came without a reason."""


def record_decision(
    session: Session,
    patient: Patient,
    user: User,
    body: DecisionCreateRequest,
    tier_shown: str,
    pack_version: str,
) -> DecisionRead:
    """Add a decision with the author, time, tier shown and pack version."""
    reason = (body.reason or "").strip() or None
    if body.decision in NEEDS_REASON and reason is None:
        raise ReasonRequired
    row = ClinicianDecision(
        id=str(uuid4()),
        patient_id=patient.id,
        decision=body.decision,
        reason=reason,
        author_id=user.id,
        recorded_at=datetime.now(UTC),
        tier_shown=tier_shown,
        pack_version=pack_version,
    )
    session.add(row)
    session.commit()
    return _read(row, patient.dataset_patient_id, user.email)


def _read(row: ClinicianDecision, patient_ref: str, author_email: str) -> DecisionRead:
    return DecisionRead(
        id=row.id,
        patient_id=patient_ref,
        decision=row.decision,  # type: ignore[arg-type]
        reason=row.reason,
        author_id=row.author_id,
        author_email=author_email,
        recorded_at=row.recorded_at.isoformat(),
        tier_shown=row.tier_shown,
        pack_version=row.pack_version,
    )


def patient_decisions(session: Session, patient: Patient) -> list[DecisionRead]:
    """A patient's decisions, oldest first."""
    rows = session.execute(
        select(ClinicianDecision, User.email)
        .join(User, User.id == ClinicianDecision.author_id)
        .where(ClinicianDecision.patient_id == patient.id)
        .order_by(ClinicianDecision.recorded_at)
    ).all()
    return [_read(row, patient.dataset_patient_id, email) for row, email in rows]


def export_decisions(session: Session) -> DecisionExportResponse:
    """Every decision, oldest first."""
    rows = session.execute(
        select(ClinicianDecision, Patient.dataset_patient_id)
        .join(Patient, Patient.id == ClinicianDecision.patient_id)
        .order_by(ClinicianDecision.recorded_at)
    ).all()
    entries = [
        DecisionExportEntry(
            id=row.id,
            patient_id=ref,
            decision=row.decision,  # type: ignore[arg-type]
            reason=row.reason,
            author_id=row.author_id,
            recorded_at=row.recorded_at.isoformat(),
            tier_shown=row.tier_shown,
            pack_version=row.pack_version,
        )
        for row, ref in rows
    ]
    return DecisionExportResponse(
        exported_at=datetime.now(UTC).isoformat(), count=len(entries), decisions=entries
    )
