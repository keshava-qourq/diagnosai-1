"""Unit tests for the timeline merge, filter and gaps."""

from datetime import UTC, date, datetime
from uuid import uuid4

from sqlalchemy.orm import Session

from app.models import ClaimLine, FhirResource, IntakeAnswer, Patient
from app.timeline_service import build_timeline

NOW = datetime(2026, 1, 1, tzinfo=UTC)


def _patient(db: Session) -> Patient:
    p = Patient(id=str(uuid4()), dataset_patient_id=f"P-{uuid4().hex[:8]}")
    db.add(p)
    db.flush()
    return p


def _resource(db, p, rtype, day, raw):
    db.add(
        FhirResource(
            id=str(uuid4()),
            patient_id=p.id,
            resource_type=rtype,
            resource_fhir_id=uuid4().hex,
            effective_date=day,
            resource=raw,
            source_file="f",
            loaded_at=NOW,
        )
    )


def _claim(db, p, day, provider):
    db.add(
        ClaimLine(
            id=str(uuid4()),
            patient_id=p.id,
            service_date=day,
            diagnosis_codes=["M54.5"],
            procedure_codes=[],
            provider=provider,
            source_file="f",
            loaded_at=NOW,
        )
    )


def _encounter(db, p, day, provider="Dr Lee"):
    _resource(
        db,
        p,
        "Encounter",
        day,
        {
            "resourceType": "Encounter",
            "description": "Back pain visit",
            "serviceProvider": {"display": provider},
        },
    )


def test_ac006_all_three_sources_in_chronological_order(db_session: Session) -> None:
    p = _patient(db_session)
    _resource(db_session, p, "Observation", date(2024, 5, 1), {"code": {"text": "CRP"}})
    _claim(db_session, p, date(2024, 1, 1), "Other")
    db_session.add(
        IntakeAnswer(
            id=str(uuid4()),
            patient_id=p.id,
            question_id="night-pain",
            answer="yes",
            answered_at=datetime(2024, 9, 1, tzinfo=UTC),
        )
    )
    db_session.flush()

    result = build_timeline(db_session, p)

    assert [i.sources for i in result.items] == [["claim"], ["record"], ["intake"]]
    assert [i.date for i in result.items] == ["2024-01-01", "2024-05-01", "2024-09-01"]
    assert result.header.sources_present == ["claim", "intake", "record"]
    assert result.header.earliest_reachable_date == "2024-01-01"


def test_ac007_encounter_and_claim_line_are_one_item(db_session: Session) -> None:
    p = _patient(db_session)
    _encounter(db_session, p, date(2024, 3, 3))
    _claim(db_session, p, date(2024, 3, 3), "dr lee")
    db_session.flush()

    result = build_timeline(db_session, p)

    assert len(result.items) == 1
    assert result.items[0].sources == ["record", "claim"]


def test_ac007_different_provider_stays_two_items(db_session: Session) -> None:
    p = _patient(db_session)
    _encounter(db_session, p, date(2024, 3, 3))
    _claim(db_session, p, date(2024, 3, 3), "Dr Kim")
    db_session.flush()

    assert len(build_timeline(db_session, p).items) == 2


def test_ac008_filter_shows_selected_categories_and_hidden_count(db_session: Session) -> None:
    p = _patient(db_session)
    _encounter(db_session, p, date(2024, 3, 3))
    _resource(db_session, p, "Observation", date(2024, 4, 1), {"code": {"text": "CRP"}})
    _resource(db_session, p, "MedicationRequest", date(2024, 5, 1), {"description": "Naproxen"})
    db_session.flush()

    result = build_timeline(db_session, p, ["laboratory"])

    assert [i.category for i in result.items] == ["laboratory"]
    assert result.hidden_count == 2


def test_ac015_intake_only_care_is_annotated_and_header_lists_absent(db_session: Session) -> None:
    p = _patient(db_session)
    db_session.add(
        IntakeAnswer(
            id=str(uuid4()),
            patient_id=p.id,
            question_id="chiropractic",
            answer="cash-pay chiropractic",
            answered_at=datetime(2024, 9, 1, tzinfo=UTC),
        )
    )
    db_session.flush()

    result = build_timeline(db_session, p)

    assert result.items[0].annotation == "Not present in records or claims"
    assert result.header.sources_absent == ["record", "claim"]


def test_ac006_gap_of_twelve_months_and_unreachable_history(db_session: Session) -> None:
    p = _patient(db_session)
    p.birth_date = date(1980, 1, 1)
    _resource(db_session, p, "Observation", date(2020, 1, 1), {"code": {"text": "CRP"}})
    _resource(db_session, p, "Observation", date(2021, 1, 1), {"code": {"text": "CRP"}})
    _resource(db_session, p, "Observation", date(2021, 6, 1), {"code": {"text": "CRP"}})
    db_session.flush()

    result = build_timeline(db_session, p)

    assert [g.kind for g in result.gaps] == ["unreachable_history", "gap"]
    assert result.gaps[1].months == 12
