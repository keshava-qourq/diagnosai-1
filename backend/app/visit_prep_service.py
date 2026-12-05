"""Template-generated visit-prep summary: history account, dated patterns, questions to ask.

Built from the patient's evidence items and intake answers. It carries no risk score, tier or
statement that the patient likely has a named disease; questions only ask.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.evidence_service import patient_evidence
from app.intake_service import INTAKE_SET, UNKNOWN_ANSWER
from app.models import IntakeAnswer, Patient
from app.schemas import VisitPrepPattern, VisitPrepQuestion, VisitPrepSummary

BASE_QUESTIONS = (
    "Could this be inflammatory back pain?",
    "Should I be tested for HLA-B27?",
    "Would an MRI of my sacroiliac joints help to explain my symptoms?",
    "Which specialist should I see next, and how soon?",
)


def _answers(session: Session, patient: Patient) -> dict[str, str]:
    rows = session.scalars(select(IntakeAnswer).where(IntakeAnswer.patient_id == patient.id))
    return {r.question_id: r.answer for r in rows}


def build_patterns(session: Session, patient: Patient) -> list[VisitPrepPattern]:
    """One pattern per kind of evidence, with the sorted ISO dates behind it."""
    grouped: dict[str, list[str]] = {}
    for item in patient_evidence(session, patient):
        dates = grouped.setdefault(item.signal_name, [])
        if item.source_date is not None and item.source_date.isoformat() not in dates:
            dates.append(item.source_date.isoformat())
    patterns = []
    for name in sorted(grouped):
        dates = sorted(grouped[name])
        when = f" on {', '.join(dates)}" if dates else ""
        patterns.append(
            VisitPrepPattern(
                title=name,
                description=f"Your records show this: {name.lower()}{when}.",
                dates=dates,
            )
        )
    return patterns


def build_history_account(patterns: list[VisitPrepPattern], answers: dict[str, str]) -> str:
    parts = []
    all_dates = sorted({d for p in patterns for d in p.dates})
    if patterns:
        span = f", from {all_dates[0]} to {all_dates[-1]}" if all_dates else ""
        parts.append(
            f"Your records show {len(patterns)} things worth mentioning to your clinician{span}."
        )
    else:
        parts.append("We found no dated items in your records to point to yet.")
    told = []
    for q in INTAKE_SET:
        a = answers.get(q.question_id)
        if a and a != UNKNOWN_ANSWER:
            told.append(f"{q.text} You said: {a}.")
    if told:
        parts.append("You told us: " + " ".join(told))
    else:
        parts.append("You have not yet shared answers to the symptom questions.")
    return " ".join(parts)


def build_visit_prep(session: Session, patient: Patient, label: str) -> VisitPrepSummary:
    patterns = build_patterns(session, patient)
    if not patterns:
        patterns = [
            VisitPrepPattern(
                title="History still being gathered",
                description="No dated pattern could be found yet; share your own account at the visit.",
                dates=[],
            )
        ]
    return VisitPrepSummary(
        label=label,
        history_account=build_history_account(patterns, _answers(session, patient)),
        patterns=patterns,
        questions=[VisitPrepQuestion(text=t) for t in BASE_QUESTIONS],
    )
