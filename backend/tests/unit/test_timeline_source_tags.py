"""Unit tests for source tags and links on timeline items (AC-009 to AC-012)."""

from datetime import UTC, date, datetime
from uuid import uuid4

from sqlalchemy.orm import Session

from app.models import ClaimLine, FhirResource, IntakeAnswer, Patient
from app.timeline_service import build_items

_NOW = datetime(2026, 1, 1, tzinfo=UTC)


def _patient(db: Session) -> Patient:
    p = Patient(id=str(uuid4()), dataset_patient_id=f"P-{uuid4().hex[:8]}")
    db.add(p)
    db.flush()
    return p


def _resource(db: Session, p: Patient, rtype: str, raw: dict) -> FhirResource:
    r = FhirResource(
        id=str(uuid4()),
        patient_id=p.id,
        resource_type=rtype,
        resource_fhir_id=uuid4().hex[:8],
        effective_date=date(2024, 3, 1),
        resource=raw,
        source_file="f",
        loaded_at=_NOW,
    )
    db.add(r)
    return r


def _claim(db: Session, p: Patient, provider: str) -> ClaimLine:
    c = ClaimLine(
        id=str(uuid4()),
        patient_id=p.id,
        service_date=date(2024, 3, 1),
        diagnosis_codes=["M45"],
        procedure_codes=[],
        provider=provider,
        source_file="f",
        loaded_at=_NOW,
    )
    db.add(c)
    return c


def test_ac009_record_item_is_tagged_record_and_links_to_the_resource(db_session: Session) -> None:
    p = _patient(db_session)
    r = _resource(db_session, p, "Observation", {"code": {"text": "CRP"}})
    db_session.flush()

    (item,) = build_items(db_session, p)

    assert [(link.tag, link.source_type, link.source_ref_id) for link in item.source_links] == [
        ("Record", "record", r.id)
    ]


def test_ac010_claim_only_item_is_tagged_insurance_claim(db_session: Session) -> None:
    p = _patient(db_session)
    c = _claim(db_session, p, "Clinic")
    db_session.flush()

    (item,) = build_items(db_session, p)

    assert [(link.tag, link.source_ref_id) for link in item.source_links] == [
        ("Insurance claim", c.id)
    ]


def test_ac011_intake_item_is_tagged_you_told_us(db_session: Session) -> None:
    p = _patient(db_session)
    a = IntakeAnswer(
        id=str(uuid4()), patient_id=p.id, question_id="night-pain", answer="yes", answered_at=_NOW
    )
    db_session.add(a)
    db_session.flush()

    (item,) = build_items(db_session, p)

    assert [(link.tag, link.source_type, link.source_ref_id) for link in item.source_links] == [
        ("You told us", "intake", a.id)
    ]


def test_ac012_merged_item_shows_both_tags(db_session: Session) -> None:
    p = _patient(db_session)
    r = _resource(db_session, p, "Encounter", {"serviceProvider": {"display": "Clinic"}})
    c = _claim(db_session, p, "Clinic")
    db_session.flush()

    (item,) = build_items(db_session, p)

    assert [(link.tag, link.source_ref_id) for link in item.source_links] == [
        ("Record", r.id),
        ("Insurance claim", c.id),
    ]
