"""Unit tests for the source detail resolver (AC-009 to AC-011)."""

import secrets
from datetime import UTC, date, datetime
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import CLINICIAN_ROLE, ensure_user
from app.main import app
from app.models import ClaimLine, FhirResource, IntakeAnswer, Patient
from app.source_service import resolve_source

_NOW = datetime(2026, 1, 1, tzinfo=UTC)


def _patient(db: Session) -> Patient:
    p = Patient(id=str(uuid4()), dataset_patient_id=f"P-{uuid4().hex[:8]}")
    db.add(p)
    db.flush()
    return p


def test_ac009_record_resolves_with_text_offsets(db_session: Session) -> None:
    p = _patient(db_session)
    r = FhirResource(
        id=str(uuid4()),
        patient_id=p.id,
        resource_type="DiagnosticReport",
        resource_fhir_id="d1",
        effective_date=date(2024, 1, 2),
        resource={"conclusion": "First one. Second one."},
        source_file="f",
        loaded_at=_NOW,
    )
    db_session.add(r)
    db_session.flush()

    d = resolve_source(db_session, "record", r.id)

    assert d is not None
    assert d.source_tag == "Record"
    assert d.date == "2024-01-02"
    assert d.text is not None
    assert [d.text[o.start : o.end] for o in d.quote_offsets] == ["First one.", "Second one."]


def test_ac010_claim_resolves_with_raw_values(db_session: Session) -> None:
    p = _patient(db_session)
    c = ClaimLine(
        id=str(uuid4()),
        patient_id=p.id,
        service_date=date(2024, 2, 2),
        diagnosis_codes=["M45"],
        procedure_codes=["99213"],
        provider="Clinic",
        source_file="f",
        loaded_at=_NOW,
    )
    db_session.add(c)
    db_session.flush()

    d = resolve_source(db_session, "claim", c.id)

    assert d is not None
    assert d.source_tag == "Insurance claim"
    assert d.raw_values["provider"] == "Clinic"
    assert d.raw_values["diagnosisCodes"] == ["M45"]


def test_ac011_intake_resolves_with_question_and_answer(db_session: Session) -> None:
    p = _patient(db_session)
    a = IntakeAnswer(
        id=str(uuid4()), patient_id=p.id, question_id="night-pain", answer="yes", answered_at=_NOW
    )
    db_session.add(a)
    db_session.flush()

    d = resolve_source(db_session, "intake", a.id)

    assert d is not None
    assert d.source_tag == "You told us"
    assert d.answer == "yes"
    assert d.question is not None and "night" in d.question


def test_ac104_finding_returns_report_text_and_quote_offsets(db_session: Session) -> None:
    from app.models import ImagingFinding

    p = _patient(db_session)
    sentence = "Sclerosis is seen on the iliac side only."
    text = f"Intro. {sentence} End."
    r = FhirResource(
        id=str(uuid4()),
        patient_id=p.id,
        resource_type="DiagnosticReport",
        resource_fhir_id="d2",
        effective_date=date(2023, 6, 9),
        resource={"conclusion": text},
        source_file="f",
        loaded_at=_NOW,
    )
    db_session.add(r)
    db_session.flush()
    start = text.index(sentence)
    f = ImagingFinding(
        id=str(uuid4()),
        patient_id=p.id,
        report_id=r.id,
        phrase="iliac side only",
        sentence=sentence,
        start_offset=start,
        end_offset=start + len(sentence),
        report_date=date(2023, 6, 9),
        modality="MRI",
    )
    db_session.add(f)
    db_session.flush()

    d = resolve_source(db_session, "finding", f.id)

    assert d is not None
    assert d.date == "2023-06-09"
    assert d.text is not None
    o = d.quote_offsets[0]
    assert d.text[o.start : o.end] == sentence


def test_ac009_unknown_reference_is_none(db_session: Session) -> None:
    assert resolve_source(db_session, "record", "nope") is None


def test_ac009_endpoint_errors(client: TestClient, db_session: Session) -> None:
    pw = secrets.token_urlsafe(16)
    email = f"c-{uuid4().hex[:10]}@example.com"
    ensure_user(db_session, email=email, password=pw, role=CLINICIAN_ROLE)
    c = TestClient(app)
    tok = c.post("/auth/login", json={"email": email, "password": pw}).json()["token"]
    c.headers["Authorization"] = f"Bearer {tok}"

    assert c.get("/api/sources/record/nope").status_code == 404
    assert c.get("/api/sources/weird/nope").status_code == 422
    assert client.get("/api/sources/record/nope").status_code == 401
