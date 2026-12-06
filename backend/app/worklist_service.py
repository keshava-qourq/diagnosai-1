"""The worklist: patients ordered by status, each at the tier of its last scoring."""

from datetime import date

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.case_summary_models import DOMAIN_ASSUMPTION
from app.condition_pack.schema import Pack
from app.criteria_service import stored_scoring
from app.models import (
    ClaimLine,
    CriteriaResultRow,
    FhirResource,
    IntakeAnswer,
    ModelScore,
    Patient,
    WorkupOutcome,
)
from app.outcome_service import latest_outcome, outcome_reason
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


def span_label(months: int) -> str:
    """Months under a year, whole years from a year on."""
    if months >= 12:
        years = months // 12
        return f"{years} year{'' if years == 1 else 's'}"
    return f"{months} month{'' if months == 1 else 's'}"


def _span(session: Session, patient: Patient, last: str | None) -> tuple[str, str | None]:
    items = build_items(session, patient)
    if not items:
        return "No dated history", None
    start = date.fromisoformat(items[0].date)
    end = date.fromisoformat(last) if last else date.fromisoformat(items[-1].date)
    return span_label(months_between(start, end)), start.isoformat()


SIGNAL_PRIORITY = ("chronic-back-pain-onset-under-45", "nsaid-response", "uveitis")


def _phrase(signal: object, birth: date | None) -> str:
    key = str(getattr(signal, "key", ""))
    items = list(getattr(signal, "items", []))
    if key == "chronic-back-pain-onset-under-45":
        visits = len(items)
        limit = "45"
        days = [date.fromisoformat(i.date) for i in items if i.date]
        if birth and days and all(d.year - birth.year < 30 for d in days):
            limit = "30"
        return f"{visits} back-pain visit{'' if visits == 1 else 's'} before {limit}"
    if key == "nsaid-response":
        return "repeat NSAID fills"
    if key == "uveitis":
        n = len(items)
        return "one uveitis episode" if n == 1 else f"{n} uveitis episodes"
    return str(getattr(signal, "name", key)).lower()


def _reason(
    scored: dict[str, object], status: str, birth: date | None, span: str, start: str | None
) -> str:
    if status == "Insufficient history":
        since = f" from {start}" if start else ""
        return f"History is too short to score: {span} reachable{since}."
    signals = scored.get("detectedSignals")
    found = list(signals) if isinstance(signals, list) else []
    found.sort(
        key=lambda s: (
            SIGNAL_PRIORITY.index(s.key) if s.key in SIGNAL_PRIORITY else len(SIGNAL_PRIORITY)
        )
    )
    phrases = [_phrase(s, birth) for s in found[:3]]
    if phrases:
        return "Top signals: " + ", ".join(phrases) + "."
    fired = scored.get("rulesFired")
    labels = [str(r["label"]).lower() for r in fired[:3]] if isinstance(fired, list) else []
    if labels:
        return "Top signals: " + ", ".join(labels) + "."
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
    outcome = latest_outcome(session, patient)
    last = _last_scored(session, patient)
    answered = set(
        session.scalars(
            select(IntakeAnswer.question_id).where(IntakeAnswer.patient_id == patient.id)
        )
    )
    span, start = _span(session, patient, last)
    reason = _reason(scored, status, patient.birth_date, span, start)
    if outcome is not None:
        status = status_name(outcome.tier)
        reason = outcome_reason(outcome)
    return WorklistRow(
        patient_id=patient.dataset_patient_id,
        patient_name=patient.display_name,
        tier=status,
        reason=reason,
        history_span=span,
        earliest_reachable_date=start,
        intake_complete=not pending_questions(session, patient, answered),
        last_scored_date=last,
    )


_ROW_CACHE: dict[str, tuple[tuple[object, ...], WorklistRow]] = {}


def _fingerprints(session: Session, pack: Pack) -> dict[str, tuple[object, ...]]:
    """For each patient, a summary of everything its worklist row is built from.

    Six grouped queries cover the whole cohort, so an unchanged patient's row is reused.
    """
    prints: dict[str, list[object]] = {}
    for table, stamp in (
        (FhirResource, FhirResource.loaded_at),
        (ClaimLine, ClaimLine.loaded_at),
        (IntakeAnswer, IntakeAnswer.answered_at),
        (ModelScore, ModelScore.loaded_at),
        (WorkupOutcome, WorkupOutcome.recorded_at),
        (CriteriaResultRow, CriteriaResultRow.scored_at),
    ):
        column = table.patient_id
        for pid, count, latest in session.execute(
            select(column, func.count(), func.max(stamp)).group_by(column)
        ):
            prints.setdefault(pid, []).extend((table.__name__, count, latest))
    return {k: (pack.checksum, *v) for k, v in prints.items()}


def _cached_row(
    session: Session, patient: Patient, pack: Pack, prints: dict[str, tuple[object, ...]]
) -> WorklistRow:
    key = (
        *prints.get(patient.id, (pack.checksum,)),
        patient.display_name,
        patient.birth_date,
    )
    hit = _ROW_CACHE.get(patient.id)
    if hit is not None and hit[0] == key:
        return hit[1]
    row = build_row(session, patient, pack)
    _ROW_CACHE[patient.id] = (key, row)
    return row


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
        prints = _fingerprints(session, pack)
        for patient in session.scalars(query):
            row = _cached_row(session, patient, pack, prints)
            if wanted is None or row.tier == wanted:
                rows.append(row)
    rank = {s: i for i, s in enumerate(STATUS_ORDER)}
    rows.sort(key=lambda r: rank.get(r.tier, len(rank)))
    return WorklistResponse(
        label=SYNTHETIC_LABEL,
        domain_assumption=DOMAIN_ASSUMPTION,
        ordering_rule=ORDERING_RULE,
        items=rows,
        matching_count=len(rows),
    )
