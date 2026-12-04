"""The worklist: patients ordered by status, each at the tier of its last scoring."""

from datetime import date

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.condition_pack.schema import Pack
from app.criteria_service import stored_scoring
from app.models import CriteriaResultRow, IntakeAnswer, Patient
from app.schemas import WorklistResponse, WorklistRow
from app.services import SYNTHETIC_LABEL, pending_questions, score_patient
from app.timeline_service import build_items, months_between

STATUS_ORDER = ("High", "Moderate", "Insufficient history", "Low")
ORDERING_RULE = "Ordered by status: High, then Moderate, then Insufficient history, then Low."


def status_name(tier: object) -> str:
    """The display status of a tier word; the middle tier is always Moderate."""
    word = str(tier).strip().lower()
    for status in STATUS_ORDER:
        if word == status.lower():
            return status
    return "Moderate" if word == "medium" else str(tier)


def parse_status(value: str | None) -> str | None:
    """The status a filter names, or None for no filter; ValueError when it names none."""
    if value is None or not value.strip():
        return None
    wanted = value.strip().lower()
    for status in STATUS_ORDER:
        if status.lower() == wanted:
            return status
    raise ValueError(value)


def _span(session: Session, patient: Patient, last: str | None) -> str:
    items = build_items(session, patient)
    if not items:
        return "No dated history"
    start = date.fromisoformat(items[0].date)
    end = date.fromisoformat(last) if last else date.fromisoformat(items[-1].date)
    months = months_between(start, end)
    return f"{months} month{'' if months == 1 else 's'}"


def _reason(scored: dict[str, object], status: str) -> str:
    needed = scored.get("whatWeNeed")
    if status == "Insufficient history":
        parts = [str(n) for n in needed] if isinstance(needed, list) else []
        return "Needs: " + "; ".join(parts) if parts else "Reachable history is too short."
    fired = scored.get("rulesFired")
    labels = [str(r["label"]) for r in fired[:3]] if isinstance(fired, list) else []
    if labels:
        return "Signals: " + "; ".join(labels)
    return "No signals found in the records."


def _last_scored(session: Session, patient: Patient) -> str | None:
    row = session.scalars(
        select(CriteriaResultRow).where(CriteriaResultRow.patient_id == patient.id)
    ).first()
    if row is None:
        return None
    return (row.as_of or row.scored_at.date()).isoformat()


def build_row(session: Session, patient: Patient, pack: Pack) -> WorklistRow:
    stored = stored_scoring(session, patient, pack)
    scored = score_patient(session, patient, pack, stored[0] if stored else None)
    status = status_name(scored["tier"])
    last = _last_scored(session, patient)
    answered = set(
        session.scalars(
            select(IntakeAnswer.question_id).where(IntakeAnswer.patient_id == patient.id)
        )
    )
    return WorklistRow(
        patient_id=patient.dataset_patient_id,
        patient_name=patient.display_name,
        tier=status,
        reason=_reason(scored, status),
        history_span=_span(session, patient, last),
        intake_complete=not pending_questions(session, patient, answered),
        last_scored_date=last,
    )


def build_worklist(
    session: Session, pack: Pack | None, status: str | None = None, search: str | None = None
) -> WorklistResponse:
    """Rows ordered by status, filtered by status and by name or identifier search."""
    wanted = parse_status(status)
    query = select(Patient).order_by(Patient.dataset_patient_id)
    needle = (search or "").strip().lower()
    if needle:
        like = f"%{needle}%"
        query = query.where(
            or_(
                Patient.dataset_patient_id.ilike(like),
                Patient.display_name.ilike(like),
            )
        )
    rows: list[WorklistRow] = []
    if pack is not None:
        for patient in session.scalars(query):
            row = build_row(session, patient, pack)
            if wanted is None or row.tier == wanted:
                rows.append(row)
    rank = {s: i for i, s in enumerate(STATUS_ORDER)}
    rows.sort(key=lambda r: rank.get(r.tier, len(rank)))
    return WorklistResponse(
        label=SYNTHETIC_LABEL,
        ordering_rule=ORDERING_RULE,
        items=rows,
        matching_count=len(rows),
    )
