"""Record a post-workup outcome and move the tier by the pack's outcome rule.

The scored tier is never rewritten: each outcome row keeps the tier before and after it, so the
latest row gives the tier now shown and the earlier rows are the history.
"""

from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.condition_pack.schema import OutcomeRule, Pack
from app.models import Patient, User, WorkupOutcome
from app.schemas import OutcomeCreateRequest, OutcomeRead

# No tier, score or result in the text: the patient hears the outcome from the clinician.
PATIENT_UPDATE_TEXT = (
    "Your care team has recorded the results of your follow-up tests. "
    "They will talk through what the results mean for you at your next visit."
)


def normal_tier(tier: str) -> str:
    """A tier word compared without case; the middle tier is always moderate."""
    word = tier.strip().lower()
    return "moderate" if word == "medium" else word


def tier_word(tier: str) -> str:
    word = normal_tier(tier)
    return word[:1].upper() + word[1:]


def missing_results(body: OutcomeCreateRequest) -> list[str]:
    """The names of the required results the request leaves out."""
    required = (
        ("HLA-B27 result", body.hla_b27_result),
        ("CRP result", body.crp_result),
        ("SI-joint MRI result", body.si_joint_mri_result),
    )
    return [name for name, value in required if value is None]


def overall_outcome(results: list[str]) -> str:
    """The one result when all agree; any mix, borderline or equivocal result is equivocal."""
    words = {"equivocal" if r == "borderline" else r for r in results}
    return words.pop() if len(words) == 1 else "equivocal"


def matching_rule(pack: Pack, outcome: str, tier: str) -> OutcomeRule | None:
    for rule in pack.outcome_rules:
        if rule.outcome == outcome and normal_tier(rule.from_tier) == normal_tier(tier):
            return rule
    return None


def record_outcome(
    session: Session,
    patient: Patient,
    user: User,
    body: OutcomeCreateRequest,
    pack: Pack,
    current_tier: str,
) -> OutcomeRead:
    """Store the outcome (all three results must be given) and apply the pack's rule, if any."""
    hla, crp, mri = body.hla_b27_result, body.crp_result, body.si_joint_mri_result
    if hla is None or crp is None or mri is None:
        raise ValueError("a result is missing")
    outcome = overall_outcome([hla, crp, mri])
    rule = matching_rule(pack, outcome, current_tier)
    row = WorkupOutcome(
        id=str(uuid4()),
        patient_id=patient.id,
        outcome=outcome,
        hla_b27_result=hla,
        crp_result=crp,
        crp_value_mg_l=body.crp_value_mg_l,
        si_joint_mri_result=mri,
        esr_result=getattr(body, "esr_result", None),
        workup_date=body.workup_date,
        previous_tier=tier_word(current_tier),
        tier=tier_word(rule.to_tier) if rule else tier_word(current_tier),
        reason=f"workup {outcome}",
        applied_rule=rule.id if rule else None,
        patient_update_text=PATIENT_UPDATE_TEXT,
        recorded_by=user.id,
        recorded_at=datetime.now(UTC),
    )
    session.add(row)
    session.commit()
    return to_read(row, patient.dataset_patient_id, user.email)


def to_read(row: WorkupOutcome, patient_ref: str, author_email: str) -> OutcomeRead:
    return OutcomeRead(
        id=row.id,
        patient_id=patient_ref,
        outcome=row.outcome,  # type: ignore[arg-type]
        hla_b27_result=row.hla_b27_result,  # type: ignore[arg-type]
        crp_result=row.crp_result,  # type: ignore[arg-type]
        crp_value_mg_l=row.crp_value_mg_l,
        si_joint_mri_result=row.si_joint_mri_result,  # type: ignore[arg-type]
        workup_date=row.workup_date,
        tier=row.tier,
        previous_tier=row.previous_tier,
        reason=row.reason,
        applied_rule=row.applied_rule,
        patient_update_text=row.patient_update_text,
        recorded_by=author_email,
        recorded_at=row.recorded_at.isoformat(),
    )


def outcome_history(session: Session, patient: Patient) -> list[WorkupOutcome]:
    """A patient's outcomes, oldest first."""
    return list(
        session.scalars(
            select(WorkupOutcome)
            .where(WorkupOutcome.patient_id == patient.id)
            .order_by(WorkupOutcome.recorded_at)
        )
    )


def latest_outcome(session: Session, patient: Patient) -> WorkupOutcome | None:
    history = outcome_history(session, patient)
    return history[-1] if history else None


def outcome_reason(row: WorkupOutcome) -> str:
    """The one-line reason a worklist row shows for a recorded outcome."""
    text = row.reason[:1].upper() + row.reason[1:]
    if row.applied_rule:
        return f"{text}: tier changed from {row.previous_tier} to {row.tier}."
    return f"{text}: tier unchanged."


def author_email(session: Session, row: WorkupOutcome) -> str:
    user = session.get(User, row.recorded_by)
    return user.email if user else row.recorded_by
