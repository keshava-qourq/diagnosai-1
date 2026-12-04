"""Unit tests for the evidence-link completeness metric (AC-049)."""

from datetime import UTC, date, datetime
from uuid import uuid4

from sqlalchemy.orm import Session

from app.models import ClaimLine, Patient
from app.schemas import DetectedSignal, SignalItem
from app.source_service import evidence_link_completeness

_NOW = datetime(2026, 1, 1, tzinfo=UTC)


def _signal(*items: SignalItem) -> DetectedSignal:
    return DetectedSignal(key="k", name="n", category="c", tag="t", items=list(items))


def _claim(db: Session) -> ClaimLine:
    p = Patient(id=str(uuid4()), dataset_patient_id=f"P-{uuid4().hex[:8]}")
    db.add(p)
    db.flush()
    c = ClaimLine(
        id=str(uuid4()),
        patient_id=p.id,
        service_date=date(2024, 2, 2),
        diagnosis_codes=[],
        procedure_codes=[],
        source_file="f",
        loaded_at=_NOW,
    )
    db.add(c)
    db.flush()
    return c


def test_ac049_all_resolvable_is_one_hundred_percent(db_session: Session) -> None:
    c = _claim(db_session)
    item = SignalItem(source_type="claim", source_ref_id=c.id, date="2024-02-02", description="x")
    r = evidence_link_completeness(db_session, [_signal(item)])
    assert (r.total, r.resolvable, r.percentage) == (1, 1, 100.0)
    assert r.meets_target and r.failures == []


def test_ac049_lists_items_that_fail(db_session: Session) -> None:
    c = _claim(db_session)
    good = SignalItem(source_type="claim", source_ref_id=c.id, date="2024-02-02", description="x")
    gone = SignalItem(source_type="claim", source_ref_id="nope", date="2024-02-02", description="x")
    r = evidence_link_completeness(db_session, [_signal(good, gone)])
    assert r.percentage == 50.0
    assert not r.meets_target
    assert [f.source_ref_id for f in r.failures] == ["nope"]


def test_ac049_item_without_date_fails(db_session: Session) -> None:
    c = _claim(db_session)
    item = SignalItem(source_type="claim", source_ref_id=c.id, description="x")
    r = evidence_link_completeness(db_session, [_signal(item)])
    assert r.failures[0].reason == "no date"


def test_ac049_no_evidence_is_vacuously_complete(db_session: Session) -> None:
    r = evidence_link_completeness(db_session, [])
    assert r.percentage == 100.0 and r.meets_target
