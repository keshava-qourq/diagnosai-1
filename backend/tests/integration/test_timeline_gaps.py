"""Timeline gaps, unreachable history, intake-only care and header (US-005): AC-013 to AC-016."""

import json
from datetime import UTC, date, datetime, timedelta
from typing import Any
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import ClaimLine, FhirResource, IntakeAnswer, Patient

NOW = datetime(2026, 1, 1, tzinfo=UTC)


def _patient(db: Session, pid: str, birth: date | None = None) -> Patient:
    p = Patient(id=pid, dataset_patient_id=pid)
    if birth is not None:
        p.birth_date = birth
    db.add(p)
    db.flush()
    return p


def _record(db: Session, p: Patient, day: date) -> None:
    db.add(
        FhirResource(
            id=str(uuid4()),
            patient_id=p.id,
            resource_type="Observation",
            resource_fhir_id=uuid4().hex,
            effective_date=day,
            resource={"code": {"text": "CRP"}},
            source_file="f",
            loaded_at=NOW,
        )
    )
    db.flush()


def _claim(db: Session, p: Patient, day: date, provider: str = "Other clinic") -> None:
    db.add(
        ClaimLine(
            id=str(uuid4()),
            patient_id=p.id,
            service_date=day,
            diagnosis_codes=["M54.5"],
            procedure_codes=["98940"],
            provider=provider,
            source_file="f",
            loaded_at=NOW,
        )
    )
    db.flush()


def _intake(db: Session, p: Patient, answered: datetime, question: str, answer: str) -> None:
    db.add(
        IntakeAnswer(
            id=str(uuid4()),
            patient_id=p.id,
            question_id=question,
            answer=answer,
            answered_at=answered,
        )
    )
    db.flush()


def _get(c: TestClient, pid: str) -> dict[str, Any]:
    r = c.get(f"/api/patients/{pid}/timeline")
    assert r.status_code == 200, r.text
    return r.json()


def _gaps(body: dict[str, Any]) -> list[dict[str, Any]]:
    return [g for g in body["gaps"] if g["kind"] == "gap"]


def _chiro(body: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        i for i in body["items"] if "intake" in i["sources"] and "chiro" in json.dumps(i).lower()
    ]


def test_tc159_luis_time_before_first_record_is_a_not_reachable_band(
    auth_client: TestClient, db_session: Session
) -> None:
    pid = "synth-hero-05"
    p = _patient(db_session, pid, date(1985, 1, 1))
    first = date.today() - timedelta(days=300)
    _record(db_session, p, first)
    _record(db_session, p, date.today() - timedelta(days=100))
    body = _get(auth_client, pid)
    bands = [g for g in body["gaps"] if g["kind"] == "unreachable_history"]
    assert len(bands) == 1, body["gaps"]
    band = bands[0]
    assert band["endDate"] == first.isoformat()
    assert band["startDate"] < band["endDate"]
    assert "history not reachable" in json.dumps(band).lower()
    for item in body["items"]:
        assert not (band["startDate"] <= item["date"][:10] < band["endDate"])


def test_tc161_unknown_patient_is_refused_as_not_found(auth_client: TestClient) -> None:
    r = auth_client.get("/api/patients/synth-unknown-99/timeline")
    assert r.status_code == 404, r.text
    assert "gaps" not in r.text
    assert "items" not in r.text


def test_tc162_fourteen_month_gap_has_start_end_and_duration(
    auth_client: TestClient, db_session: Session
) -> None:
    pid = "synth-gap-01"
    p = _patient(db_session, pid)
    _record(db_session, p, date(2021, 1, 10))
    _record(db_session, p, date(2022, 3, 10))
    gaps = _gaps(_get(auth_client, pid))
    assert len(gaps) == 1, gaps
    assert gaps[0]["startDate"] == "2021-01-10"
    assert gaps[0]["endDate"] == "2022-03-10"
    assert gaps[0]["months"] == 14


def test_tc164_gap_of_exactly_twelve_months_is_marked(
    auth_client: TestClient, db_session: Session
) -> None:
    pid = "synth-gap-02"
    p = _patient(db_session, pid)
    _record(db_session, p, date(2021, 1, 10))
    _record(db_session, p, date(2022, 1, 10))
    gaps = _gaps(_get(auth_client, pid))
    assert len(gaps) == 1, gaps
    assert gaps[0]["startDate"] == "2021-01-10"
    assert gaps[0]["endDate"] == "2022-01-10"
    assert gaps[0]["months"] == 12


def test_tc165_gap_of_eleven_months_is_not_marked(
    auth_client: TestClient, db_session: Session
) -> None:
    pid = "synth-gap-03"
    p = _patient(db_session, pid)
    _record(db_session, p, date(2021, 1, 10))
    _record(db_session, p, date(2021, 12, 10))
    body = _get(auth_client, pid)
    dates = sorted(i["date"][:10] for i in body["items"])
    assert dates == ["2021-01-10", "2021-12-10"]
    assert _gaps(body) == []


def test_tc166_maya_intake_only_chiropractic_is_you_told_us_and_flagged(
    auth_client: TestClient, db_session: Session
) -> None:
    pid = "synth-hero-04"
    p = _patient(db_session, pid, date(1985, 1, 1))
    _record(db_session, p, date(2023, 1, 10))
    _intake(
        db_session,
        p,
        datetime(2023, 6, 1, tzinfo=UTC),
        "chiropractic-care",
        "Cash-pay chiropractic care",
    )
    found = _chiro(_get(auth_client, pid))
    assert len(found) == 1, found
    item = found[0]
    assert [link["tag"] for link in item["sourceLinks"]] == ["You told us"]
    assert item["notInRecordsOrClaims"] is True


def test_tc168_intake_care_backed_by_a_claim_is_not_flagged(
    auth_client: TestClient, db_session: Session
) -> None:
    pid = "synth-intake-01"
    p = _patient(db_session, pid, date(1985, 1, 1))
    _claim(db_session, p, date(2023, 6, 5), "Chiropractic clinic")
    _intake(
        db_session,
        p,
        datetime(2023, 6, 1, tzinfo=UTC),
        "chiropractic-care",
        "Chiropractic care",
    )
    body = _get(auth_client, pid)
    found = [
        i for i in body["items"] if "chiro" in json.dumps(i).lower() and "claim" in i["sources"]
    ] or _chiro(body)
    assert found, body["items"]
    for item in found:
        assert item["notInRecordsOrClaims"] is False


def test_tc169_header_gives_earliest_date_span_and_all_sources_present(
    auth_client: TestClient, db_session: Session
) -> None:
    pid = "synth-header-01"
    p = _patient(db_session, pid)
    _record(db_session, p, date(2021, 3, 15))
    _claim(db_session, p, date(2021, 4, 1))
    _intake(db_session, p, datetime(2021, 6, 1, tzinfo=UTC), "night-pain", "yes")
    header = _get(auth_client, pid)["header"]
    assert header["earliestReachableDate"] == "2021-03-15"
    assert header["span"]
    assert sorted(header["sourcesPresent"]) == ["claim", "intake", "record"]
    assert header["sourcesAbsent"] == []


def test_tc170_header_marks_intake_absent_without_intake_answers(
    auth_client: TestClient, db_session: Session
) -> None:
    pid = "synth-nointake-01"
    p = _patient(db_session, pid)
    _record(db_session, p, date(2021, 3, 15))
    _claim(db_session, p, date(2021, 4, 1))
    header = _get(auth_client, pid)["header"]
    assert sorted(header["sourcesPresent"]) == ["claim", "record"]
    assert header["sourcesAbsent"] == ["intake"]
    assert header["earliestReachableDate"] == "2021-03-15"
    assert header["span"]


def test_tc171_timeline_is_refused_without_a_session(client: TestClient) -> None:
    r = client.get("/api/patients/synth-hero-04/timeline")
    assert r.status_code in (401, 403)
    for word in ("header", "items", "gaps"):
        assert word not in r.text
