"""Unit tests for the bundle ingest service: parsing, validation and idempotent storage."""

import json

from sqlalchemy.orm import Session

from app.ingest_service import RESOURCE_TYPES, BundleNotParseable, load_bundle
from app.models import FhirResource, Patient


def _bundle(entries: list[dict]) -> bytes:
    return json.dumps({"resourceType": "Bundle", "type": "collection", "entry": entries}).encode()


def _entry(resource: dict) -> dict:
    return {"resource": resource}


def _patient(patient_id: str = "pt-1") -> dict:
    return {
        "resourceType": "Patient",
        "id": patient_id,
        "name": [{"given": ["Jane"], "family": "Doe"}],
        "birthDate": "1980-05-01",
    }


def _observation(obs_id: str, patient_id: str = "pt-1", status: str = "final") -> dict:
    return {
        "resourceType": "Observation",
        "id": obs_id,
        "status": status,
        "code": {"text": "test"},
        "subject": {"reference": f"Patient/{patient_id}"},
        "effectiveDateTime": "2021-02-03",
    }


def test_ac001_stores_every_used_resource_type_and_counts_per_type(db_session: Session) -> None:
    entries = [
        _entry(_patient()),
        _entry(_observation("obs-1")),
        _entry(
            {
                "resourceType": "Encounter",
                "id": "enc-1",
                "status": "finished",
                "class": {"code": "AMB"},
                "subject": {"reference": "Patient/pt-1"},
            }
        ),
        _entry(
            {
                "resourceType": "Condition",
                "id": "cond-1",
                "code": {"text": "Back pain"},
                "subject": {"reference": "Patient/pt-1"},
            }
        ),
        _entry(
            {
                "resourceType": "MedicationRequest",
                "id": "med-1",
                "status": "active",
                "intent": "order",
                "medicationCodeableConcept": {"text": "NSAID"},
                "subject": {"reference": "Patient/pt-1"},
            }
        ),
        _entry(
            {
                "resourceType": "Procedure",
                "id": "proc-1",
                "status": "completed",
                "subject": {"reference": "Patient/pt-1"},
            }
        ),
        _entry(
            {
                "resourceType": "DiagnosticReport",
                "id": "dr-1",
                "status": "final",
                "code": {"text": "panel"},
                "subject": {"reference": "Patient/pt-1"},
            }
        ),
        _entry(
            {
                "resourceType": "DocumentReference",
                "id": "doc-1",
                "status": "current",
                "content": [{"attachment": {"contentType": "text/plain"}}],
            }
        ),
    ]

    outcome = load_bundle(db_session, raw=_bundle(entries), source_file="bundle-1.json")

    assert set(outcome.counts_by_type) == set(RESOURCE_TYPES)
    assert all(count == 1 for count in outcome.counts_by_type.values())
    assert outcome.skipped == []
    assert outcome.replaced is False

    patient = db_session.get(Patient, outcome.patient_id)
    assert patient is not None
    assert patient.dataset_patient_id == "pt-1"

    stored = db_session.query(FhirResource).filter_by(patient_id=outcome.patient_id).all()
    assert len(stored) == 8


def test_ac001_resources_are_retrievable_against_the_correct_patient(db_session: Session) -> None:
    entries = [_entry(_patient("pt-2")), _entry(_observation("obs-2", "pt-2"))]

    outcome = load_bundle(db_session, raw=_bundle(entries), source_file="bundle-2.json")

    stored = (
        db_session.query(FhirResource)
        .filter_by(patient_id=outcome.patient_id, resource_type="Observation")
        .one()
    )
    assert stored.resource_fhir_id == "obs-2"
    assert stored.resource["subject"]["reference"] == "Patient/pt-2"


def test_ac002_skips_an_unused_resource_type_without_aborting(db_session: Session) -> None:
    entries = [
        _entry(_patient("pt-3")),
        _entry({"resourceType": "Immunization", "id": "imm-1", "status": "completed"}),
        _entry(_observation("obs-3", "pt-3")),
    ]

    outcome = load_bundle(db_session, raw=_bundle(entries), source_file="bundle-3.json")

    assert outcome.counts_by_type == {"Patient": 1, "Observation": 1}
    assert len(outcome.skipped) == 1
    assert outcome.skipped[0].resource_type == "Immunization"
    assert outcome.skipped[0].identifier == "imm-1"
    assert "not one the application uses" in outcome.skipped[0].reason


def test_ac002_rejects_a_structurally_invalid_resource_without_aborting(
    db_session: Session,
) -> None:
    entries = [
        _entry(_patient("pt-4")),
        # Observation.status is required; this one lacks it.
        _entry(
            {
                "resourceType": "Observation",
                "id": "obs-bad",
                "code": {"text": "test"},
                "subject": {"reference": "Patient/pt-4"},
            }
        ),
        _entry(_observation("obs-good", "pt-4")),
    ]

    outcome = load_bundle(db_session, raw=_bundle(entries), source_file="bundle-4.json")

    assert outcome.counts_by_type == {"Patient": 1, "Observation": 1}
    assert len(outcome.skipped) == 1
    assert outcome.skipped[0].identifier == "obs-bad"
    assert "structural validation" in outcome.skipped[0].reason


def test_ac002_rejects_a_file_with_no_valid_patient() -> None:
    import pytest

    entries = [_entry(_observation("obs-only"))]
    with pytest.raises(BundleNotParseable):
        load_bundle(None, raw=_bundle(entries), source_file="no-patient.json")  # type: ignore[arg-type]


def test_ac002_rejects_an_unparseable_file(db_session: Session) -> None:
    import pytest

    with pytest.raises(BundleNotParseable):
        load_bundle(db_session, raw=b"not json", source_file="broken.json")


def test_ac003_reloading_the_same_file_does_not_duplicate_records(db_session: Session) -> None:
    entries = [_entry(_patient("pt-5")), _entry(_observation("obs-5", "pt-5"))]
    raw = _bundle(entries)

    first = load_bundle(db_session, raw=raw, source_file="bundle-5.json")
    second = load_bundle(db_session, raw=raw, source_file="bundle-5.json")

    assert first.replaced is False
    assert second.replaced is True
    assert first.patient_id == second.patient_id

    patients = db_session.query(Patient).filter_by(dataset_patient_id="pt-5").all()
    assert len(patients) == 1

    resources = db_session.query(FhirResource).filter_by(patient_id=first.patient_id).all()
    assert len(resources) == 2


def test_ac003_reloading_reports_already_present_counts(db_session: Session) -> None:
    entries = [_entry(_patient("pt-6")), _entry(_observation("obs-6", "pt-6"))]
    raw = _bundle(entries)

    load_bundle(db_session, raw=raw, source_file="bundle-6.json")
    second = load_bundle(db_session, raw=raw, source_file="bundle-6.json")

    assert second.counts_by_type == {"Patient": 1, "Observation": 1}
    assert second.replaced is True


def _claims(lines: list[dict]) -> bytes:
    return json.dumps({"claims": lines}).encode()


def _claim_line(patient_id: str = "pt-1") -> dict:
    return {
        "patientId": patient_id,
        "claimId": "c-1",
        "serviceDate": "2022-03-04",
        "diagnosisCodes": ["E11.9"],
        "procedureCodes": ["99213"],
        "placeOfService": "office",
        "provider": "NPI-1",
    }


def test_ac004_stores_each_claim_line_linked_to_the_bundle_patient(db_session: Session) -> None:
    from app.ingest_service import load_claims
    from app.models import ClaimLine

    load_bundle(db_session, raw=_bundle([_entry(_patient())]), source_file="b.json")
    outcome = load_claims(db_session, raw=_claims([_claim_line()]), source_file="c.json")

    patient = db_session.query(Patient).filter_by(dataset_patient_id="pt-1").one()
    line = db_session.query(ClaimLine).one()
    assert outcome.lines_stored == 1
    assert line.patient_id == patient.id
    assert str(line.service_date) == "2022-03-04"
    assert line.diagnosis_codes == ["E11.9"]
    assert line.procedure_codes == ["99213"]
    assert line.place_of_service == "office"
    assert line.provider == "NPI-1"


def test_ac005_reports_an_unmatched_identifier_and_attaches_it_nowhere(
    db_session: Session,
) -> None:
    from app.ingest_service import load_claims
    from app.models import ClaimLine

    load_bundle(db_session, raw=_bundle([_entry(_patient())]), source_file="b.json")
    outcome = load_claims(
        db_session,
        raw=_claims([_claim_line("ghost"), _claim_line("ghost")]),
        source_file="c.json",
    )

    assert outcome.lines_stored == 0
    assert outcome.unmatched[0].patient_identifier == "ghost"
    assert outcome.unmatched[0].line_count == 2
    assert db_session.query(ClaimLine).count() == 0


def test_ac004_reloading_claims_does_not_duplicate_lines(db_session: Session) -> None:
    from app.ingest_service import load_claims
    from app.models import ClaimLine

    load_bundle(db_session, raw=_bundle([_entry(_patient())]), source_file="b.json")
    for _ in range(2):
        load_claims(db_session, raw=_claims([_claim_line()]), source_file="c.json")

    assert db_session.query(ClaimLine).count() == 1


def test_ac004_rejects_an_unparseable_claims_file(db_session: Session) -> None:
    import pytest

    from app.ingest_service import ClaimsNotParseable, load_claims

    with pytest.raises(ClaimsNotParseable):
        load_claims(db_session, raw=b"nope", source_file="c.json")


def test_ac036_stores_scores_with_model_and_lists_patients_without_one(
    db_session: Session,
) -> None:
    from app.ingest_service import import_model_scores
    from app.models import ModelScore

    entries = [_entry(_patient("pt-1")), _entry(_patient("pt-2"))]
    load_bundle(db_session, raw=_bundle(entries[:1]), source_file="a.json")
    load_bundle(db_session, raw=_bundle(entries[1:]), source_file="b.json")
    raw = json.dumps(
        {
            "modelName": "gbt",
            "modelVersion": "2",
            "scores": {"pt-1": 0.8, "ghost": 0.5},
        }
    ).encode()
    out = import_model_scores(db_session, raw=raw, source_file="s.json")

    assert out.scores_stored == 1
    assert "pt-2" in out.patients_without_score
    assert "pt-1" not in out.patients_without_score
    assert out.unmatched == ["ghost"]
    row = db_session.query(ModelScore).one()
    assert (row.model_name, row.model_version, row.score) == ("gbt", "2", 0.8)


def test_ac036_rejects_a_file_without_model_name_and_version(db_session: Session) -> None:
    import pytest

    from app.ingest_service import ModelScoresNotParseable, import_model_scores

    with pytest.raises(ModelScoresNotParseable):
        import_model_scores(db_session, raw=b'{"scores": {}}', source_file="s.json")


def test_ac039_the_application_has_no_training_function() -> None:
    import app.ingest_service as svc
    import app.services as services

    names = [n for mod in (svc, services) for n in dir(mod)]
    assert not [n for n in names if n.startswith(("fit", "train", "retrain", "update_model"))]


def test_ac017_records_the_ingest_to_summary_time_once(db_session: Session) -> None:
    from datetime import UTC, datetime, timedelta

    from app.ingest_service import record_ingest_to_summary
    from app.models import IngestRun

    db_session.add(
        IngestRun(
            id="run-1",
            kind="bundle",
            source_file="a.json",
            status="succeeded",
            counts_by_type={},
            failures=[],
            elapsed_ms=5,
            patient_id="pt-1",
            started_at=datetime.now(UTC) - timedelta(seconds=2),
        )
    )
    db_session.commit()

    record_ingest_to_summary(db_session, "pt-1")
    first = db_session.get(IngestRun, "run-1").ingest_to_summary_ms
    record_ingest_to_summary(db_session, "pt-1")

    assert first is not None and first >= 2000
    assert db_session.get(IngestRun, "run-1").ingest_to_summary_ms == first
