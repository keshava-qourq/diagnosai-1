"""The scoring date a demonstration patient is shown as scored on, put in place when asked for.

A hero patient whose history is short is shown as scored on a later date, so that the patient is
judged on the history reachable by then. The worklist puts these scorings in place for the whole
cohort; this puts one in place for the patient whose case is being opened, so the summary reads
the same whichever view was opened first.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.cohort_dataset import _SEEDED_SCORINGS, _add_scoring, _find
from app.models import CriteriaResultRow


def ensure_seeded_scoring(session: Session, reference: str) -> None:
    """Record the seeded scoring of this patient when it has none yet; others are left alone."""
    as_of = _SEEDED_SCORINGS.get(reference)
    if as_of is None:
        return
    patient = _find(session, reference)
    if patient is None:
        return
    scored = session.scalars(
        select(CriteriaResultRow.id).where(CriteriaResultRow.patient_id == patient.id)
    ).first()
    if scored is None:
        _add_scoring(session, patient, as_of)
        session.commit()
