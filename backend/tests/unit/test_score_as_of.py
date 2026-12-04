"""Unit tests for scoring as of a date (AC-044, AC-047)."""

from datetime import date

from sqlalchemy.orm import Session

from app.condition_pack.loader import parse_pack
from app.condition_pack.registry import DEFAULT_PACK_PATH
from app.demo_dataset import ensure_demo_patient
from app.services import find_patient, score_patient


def _setup(db: Session):
    ensure_demo_patient(db, "synth-hero-01")
    patient = find_patient(db, "synth-hero-01")
    pack = parse_pack(DEFAULT_PACK_PATH.read_text(encoding="utf-8"))
    return patient, pack


def _dates(result: dict) -> set[str]:
    return {i.date for s in result["detectedSignals"] for i in s.items if i.date}


def test_ac044_only_data_on_or_before_the_date_is_used(db_session: Session) -> None:
    patient, pack = _setup(db_session)
    result = score_patient(db_session, patient, pack, date(2020, 6, 30))
    assert result["asOfDate"] == "2020-06-30"
    assert _dates(result) <= {"2019-02-12", "2019-11-20"}


def test_ac044_the_as_of_date_itself_counts(db_session: Session) -> None:
    patient, pack = _setup(db_session)
    result = score_patient(db_session, patient, pack, date(2020, 8, 5))
    assert "2020-08-05" in _dates(result)
    assert max(_dates(result)) == "2020-08-05"


def test_ac044_no_evidence_before_the_first_item(db_session: Session) -> None:
    patient, pack = _setup(db_session)
    result = score_patient(db_session, patient, pack, date(2015, 1, 1))
    assert result["detectedSignals"] == []


def test_ac047_scoring_twice_gives_the_same_result(db_session: Session) -> None:
    patient, pack = _setup(db_session)
    first = score_patient(db_session, patient, pack, date(2021, 12, 31))
    score_patient(db_session, patient, pack, date(2020, 6, 30))
    second = score_patient(db_session, patient, pack, date(2021, 12, 31))
    assert first["tier"] == second["tier"]
    assert first["criteriaResults"] == second["criteriaResults"]
    assert first["detectedSignals"] == second["detectedSignals"]
